import { copyFile, mkdir, stat } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(scriptDir, "entry.png");
const outputDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outputDir) {
  throw new Error("MAKEFUN_OUTPUT_DIR is not set or is empty");
}

let sourceInfo;
try {
  sourceInfo = await stat(sourcePath);
} catch {
  throw new Error(`entry.png not found next to main.ts: ${sourcePath}`);
}
if (!sourceInfo.isFile()) {
  throw new Error(`entry.png is not a file: ${sourcePath}`);
}
await mkdir(outputDir, { recursive: true });
const targetPath = join(outputDir, "entry.png");
await copyFile(sourcePath, targetPath);

const copiedInfo = await stat(targetPath);
if (copiedInfo.size !== sourceInfo.size) {
  throw new Error(`copied size mismatch: expected ${sourceInfo.size} bytes, got ${copiedInfo.size} bytes`);
}

console.log(`Copied entry.png (${sourceInfo.size} bytes) to ${targetPath}`);
