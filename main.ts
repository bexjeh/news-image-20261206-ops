import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Entrypoint for "Today's News in One Image" (6 December 2026).
// The page was rendered at build time into entry.png (1024x1024, under 1 MiB);
// this program only copies that file to the output directory.
// Stdlib only: no network, no packages, no system fonts at grade time.
// The image path is resolved from this file's own location, never from the
// working directory: the grader runs with cwd "/" and the repo read-only.
const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

mkdirSync(outDir, { recursive: true });
if (!existsSync(src)) {
  throw new Error("entry.png not found next to main.ts");
}
copyFileSync(src, join(outDir, "entry.png"));
console.log("wrote " + join(outDir, "entry.png"));
