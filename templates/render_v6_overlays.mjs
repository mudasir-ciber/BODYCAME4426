#!/usr/bin/env node
/**
 * Universal GPU Chrome CDP VP9-Alpha Overlay Renderer (Dates + True-3D Manila Folders)
 * Usage: node templates/render_v6_overlays.mjs <manifest.json>
 *
 * manifest.json schema:
 * {
 *   "out_dir": "path/to/overlays",
 *   "dates": [{ "id": "date_en", "kicker": "...", "date": "JUNE 20, 2025", "location": "OHIO • 7:04 PM", "frames": 75 }],
 *   "cards": [{ "id": "en_01_profile", "kind": "profile"|"evidence", ... "frames": 144 }]
 * }
 */
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const MANILA_HTML = path.join(__dirname, "v6_3d_manila_folder.html");
const DATE_HTML = path.join(__dirname, "v6_date_reveal.html");

const manifestPath = process.argv[2];
if (!manifestPath || !fs.existsSync(manifestPath)) {
  console.error("Usage: node templates/render_v6_overlays.mjs <manifest.json>");
  process.exit(1);
}
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
const OUT_DIR = path.resolve(manifest.out_dir);
fs.mkdirSync(OUT_DIR, { recursive: true });

function findChrome() {
  const candidates = process.platform === "win32"
    ? [
        "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
        "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
        "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
      ]
    : process.platform === "darwin"
      ? [
          "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
      : ["/usr/bin/google-chrome", "/usr/bin/chromium-browser", "/usr/bin/chromium"];
  return candidates.find(p => fs.existsSync(p));
}

const CHROME = findChrome();
if (!CHROME) throw new Error("Chrome or Edge executable not found. Please install Google Chrome.");

const PORT = 9250 + Math.floor(Math.random() * 200);
const USER_DIR = path.join(os.tmpdir(), "cdp_v6_bodycam_" + process.pid);
fs.mkdirSync(USER_DIR, { recursive: true });

const glFlags = process.platform === "win32"
  ? ["--use-gl=angle", "--use-angle=d3d11", "--enable-gpu-rasterization", "--enable-zero-copy", "--ignore-gpu-blocklist"]
  : ["--enable-gpu-rasterization", "--ignore-gpu-blocklist"];

const chrome = spawn(CHROME, [
  "--headless=new",
  `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${USER_DIR}`,
  "--window-size=1920,1080",
  "--force-device-scale-factor=1",
  "--hide-scrollbars",
  ...glFlags,
  "--no-first-run", "--no-default-browser-check",
  "about:blank"
], { stdio: "ignore" });

async function waitWsUrl() {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await res.json();
      const pg = list.find(x => x.type === "page" && x.webSocketDebuggerUrl);
      if (pg) return pg.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error("Chrome CDP timeout");
}

function connectCDP(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    let nextId = 1;
    const pending = new Map();
    ws.addEventListener("open", () => {
      resolve({
        send(method, params = {}) {
          const id = nextId++;
          return new Promise((res, rej) => {
            pending.set(id, { res, rej });
            ws.send(JSON.stringify({ id, method, params }));
          });
        },
        close() { ws.close(); }
      });
    });
    ws.addEventListener("message", ev => {
      const m = JSON.parse(ev.data.toString());
      if (m.id && pending.has(m.id)) {
        const { res, rej } = pending.get(m.id);
        pending.delete(m.id);
        if (m.error) rej(new Error(m.error.message));
        else res(m.result);
      }
    });
    ws.addEventListener("error", reject);
  });
}

async function renderPipe(cdp, outWebm, totalFrames, fps = 30) {
  if (fs.existsSync(outWebm) && fs.statSync(outWebm).size > 120000) {
    console.log(`SKIP (cached): ${path.basename(outWebm)}`);
    return;
  }
  const t0 = Date.now();
  const ff = spawn("ffmpeg", [
    "-y", "-v", "error",
    "-f", "image2pipe", "-vcodec", "png", "-r", String(fps), "-i", "-",
    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "19", "-b:v", "0",
    "-deadline", "realtime", "-cpu-used", "6", "-auto-alt-ref", "0",
    "-r", String(fps), outWebm
  ], { stdio: ["pipe", "ignore", "inherit"] });

  for (let f = 0; f < totalFrames; f++) {
    const t = f / fps;
    await cdp.send("Runtime.evaluate", { expression: `window.__renderAt(${t.toFixed(4)}, ${f}, ${totalFrames})` });
    const shot = await cdp.send("Page.captureScreenshot", { format: "png", optimizeForSpeed: true, fromSurface: true });
    const buf = Buffer.from(shot.data, "base64");
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
  }
  ff.stdin.end();
  await new Promise((res, rej) => ff.on("close", code => code === 0 ? res() : rej(new Error("ffmpeg exit " + code))));
  const kb = Math.round(fs.statSync(outWebm).size / 1024);
  console.log(`RENDERED ${path.basename(outWebm)}: ${totalFrames}f (${kb} KB) in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
}

function toFileUrl(p) {
  const abs = path.resolve(p).replace(/\\/g, "/");
  return abs.startsWith("/") ? `file://${abs}` : `file:///${abs}`;
}

(async () => {
  const wsUrl = await waitWsUrl();
  const cdp = await connectCDP(wsUrl);
  await cdp.send("Page.enable");
  await cdp.send("Runtime.enable");
  await cdp.send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cdp.send("Emulation.setDefaultBackgroundColorOverride", { color: { r: 0, g: 0, b: 0, a: 0 } });

  const dates = manifest.dates || [];
  if (dates.length > 0) {
    await cdp.send("Page.navigate", { url: toFileUrl(DATE_HTML) });
    await new Promise(r => setTimeout(r, 800));
    for (const d of dates) {
      await cdp.send("Runtime.evaluate", { expression: `window.__loadDate(${JSON.stringify(d)})` });
      await new Promise(r => setTimeout(r, 100));
      await renderPipe(cdp, path.join(OUT_DIR, `${d.id}.webm`), d.frames || 75, 30);
    }
  }

  const cards = manifest.cards || [];
  if (cards.length > 0) {
    await cdp.send("Page.navigate", { url: toFileUrl(MANILA_HTML) });
    await new Promise(r => setTimeout(r, 900));
    for (const c of cards) {
      await cdp.send("Runtime.evaluate", { expression: `window.__loadCard(${JSON.stringify(c)})` });
      await new Promise(r => setTimeout(r, 140));
      await renderPipe(cdp, path.join(OUT_DIR, `${c.id}.webm`), c.frames || 144, 30);
    }
  }

  cdp.close();
  chrome.kill();
  try { fs.rmSync(USER_DIR, { recursive: true, force: true }); } catch {}
  console.log("ALL_OVERLAYS_DONE");
})().catch(e => {
  console.error(e);
  chrome.kill();
  process.exit(1);
});
