// News-image 20261204 — entrypoint.
//
// The finished picture already exists in this repository as entry.png.
// All this program does is place a copy of it where the grader looks
// for the entry: <output-dir>/entry.png.

import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// The kit hands us the destination through MAKEFUN_OUTPUT_DIR. When the
// variable is not set, fall back to the container's /output directory.
const destinationDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

// entry.png sits next to this file at the repository root, so work it out
// from this file's own location rather than trusting the working directory.
const here = dirname(fileURLToPath(import.meta.url));
const picturePath = join(here, "entry.png");

mkdirSync(destinationDir, { recursive: true });
copyFileSync(picturePath, join(destinationDir, "entry.png"));
