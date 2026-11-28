// "The Friday Globe" — a dense newspaper front page summing up the
// world news of Friday 27 November 2026 in one 1024x1024 image.
//
// The image is drawn by render.py (Pillow, serif newspaper type) and
// shipped beside this file as entry.png. This program's only job is to
// place that image at the grader's output path, world-readable.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//   # -> out/entry.png (0644)

import { chmodSync, copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const out = join(outDir, "entry.png");
mkdirSync(dirname(out), { recursive: true });
copyFileSync(new URL("./entry.png", import.meta.url), out);
chmodSync(out, 0o644);
console.log(`wrote ${out}`);
