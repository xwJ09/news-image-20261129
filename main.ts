// news-image-20261129 (morning v1): copy the entry image to the output dir.
// Runs with no network; the image is drawn by draw_image.py and shipped
// in this repository. Deterministic: the same bytes on every run.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log("wrote", join(outDir, "entry.png"));
