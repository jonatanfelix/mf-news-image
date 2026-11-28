// Renders app/poster.html to app/../entry.png with headless Chrome, then checks the PNG.
import { spawnSync } from "node:child_process";
import { readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const chrome = process.env.CHROME_PATH ?? "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const out = join(root, "entry.png");
const html = join(here, "poster.html");

const r = spawnSync(chrome, [
  "--headless=new",
  "--disable-gpu",
  "--hide-scrollbars",
  "--force-device-scale-factor=1",
  "--window-size=1024,1024",
  `--user-data-dir=${join(here, ".chrome-profile")}`,
  `--screenshot=${out}`,
  `file:///${html.replace(/\\/g, "/")}`,
], { stdio: "ignore" });

if (r.error) { console.error(r.error.message); process.exit(1); }
if (r.status !== 0) { console.error(`chrome exited ${r.status}`); process.exit(1); }

const png = readFileSync(out);
const sig = png.subarray(0, 8).toString("hex");
if (sig !== "89504e470d0a1a0a") { console.error("not a PNG"); process.exit(1); }
const width = png.readUInt32BE(16);
const height = png.readUInt32BE(20);
const bytes = statSync(out).size;
console.log(JSON.stringify({ out, width, height, bytes }));
if (width !== 1024 || height !== 1024) process.exit(1);
if (bytes > 1048576) { console.error("over 1 MiB"); process.exit(1); }
