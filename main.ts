// main.ts — copy entry.png into MAKEFUN_OUTPUT_DIR and self-check it.
//
// Usage:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Exit code 0 and "OK" on success; non-zero with a clear error otherwise.

import { copyFileSync, existsSync, readFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message) {
  console.error("ERROR: " + message);
  process.exit(1);
}

function pngDimensions(buf) {
  // PNG header: 8-byte magic, then IHDR chunk (length 4, type "IHDR" 4,
  // width 4 big-endian, height 4 big-endian).
  if (buf.length < 29) return null;
  if (buf.toString("ascii", 12, 16) !== "IHDR") return null;
  return {
    width: buf.readUInt32BE(16),
    height: buf.readUInt32BE(20),
  };
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) {
  fail("MAKEFUN_OUTPUT_DIR is not set");
}

if (!existsSync(source)) {
  fail("entry.png not found next to main.ts: " + source);
}

mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(source, dest);

if (!existsSync(dest)) {
  fail("copy failed, output file missing: " + dest);
}

const bytes = readFileSync(dest);
if (bytes.length < PNG_MAGIC.length || !bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("output file does not start with PNG magic bytes: " + dest);
}

const dims = pngDimensions(bytes);
if (!dims) {
  fail("output file has no readable PNG IHDR chunk: " + dest);
}
if (dims.width !== 1024 || dims.height !== 1024) {
  fail(
    `output image is ${dims.width}x${dims.height}, expected exactly 1024x1024: ` +
      dest,
  );
}

console.log(`OK: entry.png copied to ${dest} (${dims.width}x${dims.height}, ${bytes.length} bytes)`);
