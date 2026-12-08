// Find a headless Chrome and launch it with puppeteer-core.
// Order: $CHROME_PATH, then chrome-headless-shell or Chrome for Testing in the puppeteer cache
// (~/.cache/puppeteer, where HyperFrames and `npx @puppeteer/browsers install` put them), then a
// system Chrome. Install one with:
//   npx @puppeteer/browsers@3.3.1 install chrome-headless-shell@152.0.7977.54 --path ~/.cache/puppeteer
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import puppeteer from "puppeteer-core";

function cacheCandidates() {
  const roots = [process.env.PUPPETEER_CACHE_DIR, path.join(os.homedir(), ".cache", "puppeteer")].filter(Boolean);
  const out = [];
  for (const root of roots) {
    for (const kind of ["chrome-headless-shell", "chrome"]) {
      const dir = path.join(root, kind);
      if (!fs.existsSync(dir)) continue;
      for (const ver of fs.readdirSync(dir).sort().reverse()) {
        const base = path.join(dir, ver);
        for (const sub of fs.readdirSync(base)) {
          const d = path.join(base, sub);
          out.push(
            path.join(d, "chrome-headless-shell"),
            path.join(d, "chrome-headless-shell.exe"),
            path.join(d, "Google Chrome for Testing.app", "Contents", "MacOS", "Google Chrome for Testing"),
            path.join(d, "chrome"),
            path.join(d, "chrome.exe"),
          );
        }
      }
    }
  }
  return out;
}

export function findChrome() {
  const sys = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ];
  const list = [process.env.CHROME_PATH, ...cacheCandidates(), ...sys].filter(Boolean);
  const hit = list.find((p) => fs.existsSync(p));
  if (!hit) {
    throw new Error(
      "No headless Chrome found. Set CHROME_PATH, or run: npx @puppeteer/browsers@3.3.1 install chrome-headless-shell@152.0.7977.54 --path ~/.cache/puppeteer",
    );
  }
  return hit;
}

export async function launch(extraArgs = []) {
  return puppeteer.launch({
    executablePath: findChrome(),
    headless: true,
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--hide-scrollbars", "--autoplay-policy=no-user-gesture-required", ...extraArgs],
  });
}
