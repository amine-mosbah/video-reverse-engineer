// node render_music.mjs <production_dir>
// Renders the production's coded score offline in headless Chrome:
//   templates/score-kit.js + <production>/music/arrangement.js, with the film's cues from cues.json
//   -> <production>/film/assets/music.wav (48 kHz, 16 bit, stereo, exactly the film's duration)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { launch } from "./browser.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const prod = path.resolve(process.argv[2] || ".");
const cues = JSON.parse(fs.readFileSync(path.join(prod, "cues.json"), "utf8")).cues;
const cfg = JSON.parse(fs.readFileSync(path.join(prod, "production.json"), "utf8"));
const kit = fs.readFileSync(path.join(HERE, "..", "templates", "score-kit.js"), "utf8");
const arr = fs.readFileSync(path.join(prod, "music", "arrangement.js"), "utf8");
const opts = { seed: cfg.music?.seed ?? 1, sfx: cfg.music?.sfx_level ?? 1, master: cfg.music?.master ?? 0.5, fade: cfg.music?.fade ?? 0.6 };

const b = await launch();
const p = await b.newPage();
let failed = false;
p.on("pageerror", (e) => { console.error("PAGE ERROR", e.message); failed = true; });
p.on("console", (m) => console.log("[score]", m.text()));
await p.setContent("<!doctype html><title>score</title>");
await p.addScriptTag({ content: kit + "\n" + arr });
const wav = await p.evaluate(async (C, o) => await window.renderMusic(C, o), cues, opts);
await b.close();
if (failed || !wav) process.exit(1);
const out = path.join(prod, "film", "assets", "music.wav");
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, Buffer.from(wav, "base64"));
console.log(`music.wav written (${cues.duration}s) -> ${path.relative(process.cwd(), out)}`);
