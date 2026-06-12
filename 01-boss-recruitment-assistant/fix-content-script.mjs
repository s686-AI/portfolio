// Post-build script: bundle content script into a single IIFE to bypass CSP
import { build } from "esbuild";
import { readFileSync, writeFileSync, readdirSync } from "fs";
import { join } from "path";

const distDir = "build";

// Find the content script entry in the manifest
const manifest = JSON.parse(readFileSync(join(distDir, "manifest.json"), "utf-8"));
const loaderFile = manifest.content_scripts[0].js[0]; // e.g. "assets/content.ts-loader-xxx.js"

// Read the loader to find the actual content script filename
const loaderCode = readFileSync(join(distDir, loaderFile), "utf-8");
const match = loaderCode.match(/chrome\.runtime\.getURL\("(.+?)"\)/);
if (!match) {
  console.error("Could not find content script reference in loader");
  process.exit(1);
}
const contentScriptPath = match[1]; // e.g. "assets/content.ts-xxx.js"

// Find the content script entry file
const contentEntry = join(distDir, contentScriptPath);
console.log(`Bundling content script: ${contentScriptPath}`);

// Use esbuild to bundle into a single IIFE
const bundledFile = join(distDir, "assets", "content-bundle.js");
await build({
  entryPoints: [contentEntry],
  bundle: true,
  format: "iife",
  outfile: bundledFile,
  target: "chrome90",
  minify: false, // keep readable for debugging
});

// Update manifest to point to the bundled file (no loader needed)
manifest.content_scripts[0].js = ["assets/content-bundle.js"];

// Remove the content script chunks from web_accessible_resources
// (keep only non-content-script resources if needed)
if (manifest.web_accessible_resources) {
  manifest.web_accessible_resources = manifest.web_accessible_resources.map((r) => ({
    ...r,
    resources: r.resources.filter(
      (f) => !f.includes("content.ts-") && !f.includes("constants-") && !f.includes("utils-")
    ),
  })).filter((r) => r.resources.length > 0);
}

writeFileSync(join(distDir, "manifest.json"), JSON.stringify(manifest, null, 2));
console.log("✓ Content script bundled and manifest updated");
