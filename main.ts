import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const limit = 1024 * 1024;

function refuse(message: string): never {
  console.error(`entry refused: ${message}`);
  process.exit(1);
}

if (!existsSync(source)) refuse(`${source} is missing`);
const bytes = readFileSync(source);
if (bytes.length > limit) {
  refuse(`entry.png is ${bytes.length} bytes, over the ${limit}-byte (1 MiB) limit`);
}

const isPng = bytes.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
const isJpeg = bytes[0] === 0xff && bytes[1] === 0xd8 && bytes[2] === 0xff;
if (!isPng && !isJpeg) refuse("entry.png is neither a PNG nor a JPEG by its first bytes");

let width = 0;
let height = 0;
if (isPng) {
  if (bytes.length < 24 || bytes.toString("latin1", 12, 16) !== "IHDR") {
    refuse("entry.png is not a whole PNG: no IHDR chunk");
  }
  width = bytes.readUInt32BE(16);
  height = bytes.readUInt32BE(20);
} else {
  // Walk the JPEG segments to the frame header that carries the size.
  let i = 2;
  while (i + 8 < bytes.length) {
    if (bytes[i] !== 0xff) refuse("entry.png is not a whole JPEG: bad segment marker");
    const marker = bytes[i + 1];
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      height = bytes.readUInt16BE(i + 5);
      width = bytes.readUInt16BE(i + 7);
      break;
    }
    i += 2 + bytes.readUInt16BE(i + 2);
  }
  if (width === 0 || height === 0) refuse("entry.png is not a whole JPEG: no frame header");
}
if (width > 1024 || height > 1024) {
  refuse(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

if (existsSync(outDir) && !statSync(outDir).isDirectory()) {
  refuse(`output path ${outDir} exists and is not a directory`);
}
try {
  mkdirSync(outDir, { recursive: true });
} catch (error) {
  refuse(`cannot create output directory ${outDir}: ${(error as Error).message}`);
}

const dest = join(outDir, "entry.png");
copyFileSync(source, dest);
console.log(`wrote ${bytes.length} bytes to ${dest}`);
