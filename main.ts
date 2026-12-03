// NI03 v3 — "Thursday 3 December 2026: the world in one day".
// Entrypoint for the make.fun competition news-image-20261203.
//
// The deliverable is a pre-rendered 1024x1024 PNG (entry.png), drawn
// offline by render_ni03v3.py (Pillow, deterministic, no network).
// This entrypoint only validates that file and copies it into the
// output directory the runner provides.
//
// Usage: node main.ts            (MAKEFUN_OUTPUT_DIR set by the runner)
//        node main.ts ./out      (explicit output directory)
import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1_048_576; // competition limit: image <= 1 MiB
const EXPECTED_W = 1024;
const EXPECTED_H = 1024;

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const src = join(here, "entry.png");
  const outDir = process.argv[2] ?? process.env.MAKEFUN_OUTPUT_DIR;
  if (!outDir) {
    fail("no output directory: pass one as argv[2] or set MAKEFUN_OUTPUT_DIR");
  }

  let bytes: Buffer;
  try {
    bytes = readFileSync(src);
  } catch {
    fail(`cannot read ${src}`);
  }
  if (bytes.length > MAX_BYTES) {
    fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
  }
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("entry.png does not start with the PNG signature");
  }
  // IHDR chunk: width at offset 16, height at offset 20 (big-endian u32).
  if (bytes.length < 24 || bytes.toString("ascii", 12, 16) !== "IHDR") {
    fail("entry.png has no IHDR chunk where expected");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== EXPECTED_W || height !== EXPECTED_H) {
    fail(`entry.png is ${width}x${height}, expected ${EXPECTED_W}x${EXPECTED_H}`);
  }

  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  copyFileSync(src, dest);

  const copied = statSync(dest);
  const srcHash = createHash("sha256").update(bytes).digest("hex");
  const dstHash = createHash("sha256").update(readFileSync(dest)).digest("hex");
  if (srcHash !== dstHash) {
    fail(`copied file differs from source (${dstHash} != ${srcHash})`);
  }
  const sha256 = dstHash;
  console.log(`entry.png ${width}x${height} ${copied.size} bytes sha256 ${sha256}`);
  console.log(`copied to ${dest}`);
}

main();
