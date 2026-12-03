// main.ts — entrypoint for the NI03 v3 front-page entry.
//
// The finished page is entry.png, rendered next to this file by
// draw_ni03_v3.py (1024x1024, palette PNG, deterministic: the same script
// run twice produces the same bytes). This program proves the file on disk
// is exactly that render, then hands a copy to the harness.
//
// Paths are resolved from this file's own URL, never from the working
// directory, because the grader runs `node main.ts` from an arbitrary cwd.
// The output directory comes from MAKEFUN_OUTPUT_DIR and defaults to
// /output.

import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// What draw_ni03_v3.py produced on the final run (verified twice).
const EXPECTED = {
  sha256: "79aa8d2d18da93f24034be24d45ced9b66308440ba862dd96632605019657d80",
  bytes: 78091,
  width: 1024,
  height: 1024,
  // IHDR colour type 3 = palette image (the render quantises to 256 colours).
  colourType: 3,
};

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const ONE_MIB = 1024 * 1024;

function die(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function sha256Hex(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) {
    die(`entry.png is missing next to main.ts (looked at ${source})`);
  }
  const image = readFileSync(source);

  if (image.length < 33 || !image.subarray(0, 8).equals(PNG_SIGNATURE)) {
    die("entry.png does not start with the PNG signature");
  }
  if (image.subarray(12, 16).toString("ascii") !== "IHDR") {
    die("entry.png has no IHDR chunk at offset 12");
  }
  const width = image.readUInt32BE(16);
  const height = image.readUInt32BE(20);
  if (width !== EXPECTED.width || height !== EXPECTED.height) {
    die(`entry.png is ${width}x${height}, expected ${EXPECTED.width}x${EXPECTED.height}`);
  }
  if (image[24] !== 8) {
    die(`entry.png bit depth is ${image[24]}, expected 8`);
  }
  if (image[25] !== EXPECTED.colourType) {
    die(`entry.png colour type is ${image[25]}, expected ${EXPECTED.colourType} (palette)`);
  }
  // A truncated PNG would fail the hash below, but check the trailer too so
  // a structural problem is reported as one instead of a hash mismatch.
  // The last 12 bytes are length(4) + "IEND"(4) + CRC(4); the type sits at len-8.
  if (image.subarray(image.length - 8, image.length - 4).toString("ascii") !== "IEND") {
    die("entry.png has no IEND trailer — the file looks truncated");
  }
  if (image.length > ONE_MIB) {
    die(`entry.png is ${image.length} bytes, over the 1 MiB limit`);
  }

  const digest = sha256Hex(image);
  if (digest !== EXPECTED.sha256 || image.length !== EXPECTED.bytes) {
    die(
      `entry.png is not the built page: got sha256 ${digest} ` +
        `(${image.length} bytes), expected ${EXPECTED.sha256} (${EXPECTED.bytes} bytes)`,
    );
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  copyFileSync(source, target);

  const copied = readFileSync(target);
  if (sha256Hex(copied) !== EXPECTED.sha256 || statSync(target).size !== EXPECTED.bytes) {
    die("the copied entry.png does not match the source after copying");
  }
  console.log(
    `copied entry.png (${width}x${height}, ${copied.length} bytes, ` +
      `sha256 ${EXPECTED.sha256}) to ${target}`,
  );
}

main();
