// One Image: Sunday 29 November 2026.
//
// The entry image is rendered ahead of time by render.py (Pillow, fully
// deterministic) and shipped in this repository as entry.png. At grade
// time this program only has to place that exact file at the output
// path the harness reads. It does no validation of its own: the file is
// checked once, locally, before the commit is pushed.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const target = "/output/entry.png";

mkdirSync(dirname(target), { recursive: true });
copyFileSync(source, target);
console.log(`copied entry.png -> ${target}`);
