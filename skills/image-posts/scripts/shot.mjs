// Render HTML image posts to PNG in headless Chrome (WebGL through SwiftShader, so 3D works anywhere).
//
//   node shot.mjs <post.json>                                   every shot in a post file, in order
//   node shot.mjs <page.html> <out.png> --brand <brand.json> [--w 1080] [--h 1350] [--scale 1]
//                 [--transparent] [--hash "a=1&b=2"] [--strict]
//
// A post file lists the shots (later shots can use earlier ones as images):
//   { "brand": "../../brands/acme/brand.json",
//     "shots": [ { "page": "screen.html", "out": "out/screen.png", "w": 780, "h": 1688 },
//                { "page": "/_kit/phone.html", "out": "out/phone.png", "w": 1000, "h": 1400,
//                  "transparent": true, "hash": "img=/out/screen.png&ry=-20" },
//                { "page": "post.html", "out": "out/post.png" } ] }
//
// Pages are served from a fake origin (http://post.local/), so fetch() and module paths work:
//   /<path>            the post's own folder (where post.json or the page lives)
//   /_brand/brand.css  generated from brand.json: @font-face, colour tokens (--paper, --ink, --accent, ...),
//                      --font-display / --font-body, and .logo.<variant> classes for every logo in the brand
//   /_brand/<file>     files in the brand folder (logos, fonts)
//   /_kit/<file>       this skill's templates/ (base.css, phone.html, ...)
//   /_lib/three.min.js, /_lib/RoomEnvironment.js, /_lib/SVGLoader.js   three.js r147 from node_modules
// The brand is also on the page as window.__BRAND__. A page that needs time (3D, images) sets
// window.__wait = true and later window.__ready = true; the shot waits for that and for fonts.
//
// After each shot the visible copy is checked against brand.json "rules": banned characters and
// phrases, emoji, text smaller than min_secondary_px, text running outside the frame. Problems are
// printed; with --strict (or "strict": true in post.json) they fail the run (exit 2).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { launch } from "./browser.mjs";

const SKILL = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const NM = path.join(SKILL, "node_modules");
const LIB = {
  "three.min.js": "three/build/three.min.js",
  "RoomEnvironment.js": "three/examples/js/environments/RoomEnvironment.js",
  "SVGLoader.js": "three/examples/js/loaders/SVGLoader.js",
};
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".ttf": "font/ttf", ".otf": "font/otf", ".woff2": "font/woff2", ".json": "application/json", ".webp": "image/webp" };

function args(argv) {
  const pos = [], o = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith("--")) {
      const k = a.slice(2);
      if (["transparent", "strict"].includes(k)) o[k] = true;
      else o[k] = argv[++i];
    } else pos.push(a);
  }
  return { pos, o };
}

function brandCss(brand) {
  const css = [], seen = new Set();
  for (const role of ["display", "body"]) {
    const f = brand.fonts[role];
    if (seen.has(f.file)) continue;
    seen.add(f.file);
    css.push(`@font-face { font-family: "${f.family}"; src: url("/_brand/${f.file}"); font-weight: ${f.weight || "100 900"}; }`);
  }
  const tokens = Object.entries(brand.colors).map(([k, v]) => `--${k.replace(/_/g, "-")}: ${v};`).join(" ");
  const fam = (r) => `"${brand.fonts[r].family}", system-ui, sans-serif`;
  css.push(`:root { ${tokens} --font-display: ${fam("display")}; --font-body: ${fam("body")}; }`);
  css.push(`.logo { background: center / contain no-repeat; }`);
  for (const [k, v] of Object.entries(brand.logo || {})) css.push(`.logo.${k.replace(/_/g, "-")} { background-image: url("/_brand/${v}"); }`);
  return css.join("\n");
}

function resolver(root, brandDir, brand) {
  return (pathname) => {
    const p = decodeURIComponent(pathname);
    if (p === "/_brand/brand.css") return { body: brandCss(brand), type: "text/css" };
    let file;
    if (p.startsWith("/_brand/")) file = path.join(brandDir, p.slice(8));
    else if (p.startsWith("/_kit/")) file = path.join(SKILL, "templates", p.slice(6));
    else if (p.startsWith("/_lib/")) file = LIB[p.slice(6)] && path.join(NM, LIB[p.slice(6)]);
    else file = path.join(root, p);
    if (!file || !fs.existsSync(file) || fs.statSync(file).isDirectory()) return null;
    return { body: fs.readFileSync(file), type: TYPES[path.extname(file).toLowerCase()] || "application/octet-stream" };
  };
}

async function lint(page, rules, W, H) {
  return page.evaluate((rules, W, H) => {
    const out = [];
    const text = document.body.innerText || "";
    for (const c of rules.banned_chars || []) if (text.includes(c)) out.push(`banned character "${c}"`);
    for (const ph of rules.banned_phrases || []) if (text.toLowerCase().includes(ph.toLowerCase())) out.push(`banned phrase "${ph}"`);
    if (rules.no_emoji && /\p{Extended_Pictographic}/u.test(text)) out.push("emoji in copy");
    const min = rules.min_secondary_px || 0;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    const seen = new Set();
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const t = n.textContent.trim();
      const el = n.parentElement;
      if (!t || !el || seen.has(el)) continue;
      seen.add(el);
      const cs = getComputedStyle(el);
      if (cs.visibility === "hidden" || cs.display === "none" || +cs.opacity === 0) continue;
      const r = document.createRange(); r.selectNodeContents(n);
      const b = r.getBoundingClientRect();
      if (!b.width || !b.height) continue;
      const fs = parseFloat(cs.fontSize);
      if (min && fs < min) out.push(`text at ${fs}px (below ${min}px): "${t.slice(0, 40)}"`);
      if (b.left < -1 || b.top < -1 || b.right > W + 1 || b.bottom > H + 1) out.push(`text outside the frame: "${t.slice(0, 40)}"`);
      if (el.scrollWidth > el.clientWidth + 1 && /hidden|clip/.test(cs.overflow + cs.overflowX)) out.push(`text clipped by its box: "${t.slice(0, 40)}"`);
    }
    return out;
  }, rules, W, H);
}

async function shoot(browser, shot, ctx) {
  const W = +(shot.w || ctx.w || 1080), H = +(shot.h || ctx.h || 1350);
  const page = await browser.newPage();
  await page.setRequestInterception(true);
  page.on("request", (r) => {
    const u = new URL(r.url());
    if (u.hostname !== "post.local") return r.abort(); // nothing leaves the machine
    const hit = ctx.resolve(u.pathname);
    if (!hit) { console.log("  [404]", u.pathname); return r.respond({ status: 404, body: "" }); }
    r.respond({ status: 200, contentType: hit.type, body: hit.body, headers: { "Access-Control-Allow-Origin": "*" } });
  });
  page.on("console", (m) => { if (!/GL Driver|GPU stall|swiftshader/i.test(m.text())) console.log("  [page]", m.text()); });
  page.on("pageerror", (e) => { console.log("  [error]", e.message); ctx.errors++; });
  await page.evaluateOnNewDocument((b) => { window.__BRAND__ = b; }, ctx.pub);
  await page.setViewport({ width: W, height: H, deviceScaleFactor: +(shot.scale || 1) });
  const rel = shot.page.startsWith("/") ? shot.page : "/" + path.relative(ctx.root, path.resolve(ctx.base, shot.page)).split(path.sep).join("/");
  await page.goto("http://post.local" + rel + (shot.hash ? "#" + shot.hash : ""), { waitUntil: "networkidle0" });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForFunction(() => !window.__wait || window.__ready === true, { timeout: 60000 });
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const out = path.resolve(ctx.base, shot.out);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await page.screenshot({ path: out, omitBackground: !!shot.transparent });
  const issues = shot.lint === false ? [] : await lint(page, ctx.rules, W, H);
  await page.close();
  console.log(`wrote ${path.relative(process.cwd(), out)} (${W}x${H})`);
  for (const i of issues) console.log("  [copy]", i);
  return issues.length;
}

const { pos, o } = args(process.argv.slice(2));
if (!pos.length) {
  console.log("usage: node shot.mjs <post.json> | <page.html> <out.png> --brand <brand.json> [--w --h --scale --transparent --hash --strict]");
  process.exit(1);
}
let spec, base;
if (pos[0].endsWith(".json")) {
  base = path.dirname(path.resolve(pos[0]));
  spec = JSON.parse(fs.readFileSync(pos[0], "utf8"));
} else {
  if (!o.brand || pos.length < 2) { console.error("a page needs an output path and --brand"); process.exit(1); }
  base = process.cwd();
  spec = { brand: path.resolve(o.brand), shots: [{ page: pos[0], out: pos[1], w: o.w, h: o.h, scale: o.scale, transparent: o.transparent, hash: o.hash }] };
}
const brandPath = path.resolve(base, spec.brand);
const brand = JSON.parse(fs.readFileSync(brandPath, "utf8"));
const root = base;
const pub = Object.fromEntries(["name", "url", "tagline", "end_line", "colors", "logo", "logo3d"].map((k) => [k, brand[k]]));
const ctx = { base, root, pub, rules: brand.rules || {}, w: brand.format?.width, h: brand.format?.height, errors: 0,
  resolve: resolver(root, path.dirname(brandPath), brand) };

if (!fs.existsSync(path.join(NM, "three"))) { console.error(`missing node_modules: run \`npm ci\` in ${SKILL}`); process.exit(1); }
const browser = await launch();
let problems = 0;
try {
  for (const shot of spec.shots) problems += await shoot(browser, shot, ctx);
} finally {
  await browser.close();
}
if (ctx.errors) { console.error(`${ctx.errors} page error(s)`); process.exit(1); }
if (problems && (o.strict || spec.strict)) { console.error(`${problems} copy problem(s)`); process.exit(2); }
