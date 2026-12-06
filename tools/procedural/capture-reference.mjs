// Capture the real terrain painter, not an approximation. Run from trusted game checkout.
import { createServer } from "vite";
import { chromium } from "@playwright/test";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { resolve, join } from "node:path";
const output = resolve(process.argv[2]);
const observations = JSON.parse(await readFile(join(output, "observations.json"), "utf8"));
const revision = execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim();
if (observations.source.revision !== revision) throw Error("reference revision mismatch");
await mkdir(join(output, "reference"), { recursive: true });
const server = await createServer({ configFile: false, root: process.cwd(), server: { host: "127.0.0.1", port: 5198, strictPort: true }, optimizeDeps: { noDiscovery: true, include: [] } });
let browser;
try {
  await server.listen();
  browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  const url = "http://127.0.0.1:5198/__ch_reference.html";
  await page.route(url, route => route.fulfill({ contentType: "text/html", body: "<!doctype html><html><body></body></html>" }));
  await page.goto(url);
  const manifest = { contract: "CH_PROCEDURAL_REFERENCE_V1", revision, seed: observations.seed, painter: "src/render/terrain.ts:generateChunkCanvas", chunks: [] };
  for (const {cx, cy} of observations.chunks) {
    const encoded = await page.evaluate(async ({cx,cy,seed}) => {
      const { generateChunkCanvas } = await import("/src/render/terrain.ts");
      const canvas = generateChunkCanvas(cx,cy,seed);
      if (canvas.width !== 512 || canvas.height !== 512) throw Error("unexpected painter dimensions");
      return canvas.toDataURL("image/png").split(",")[1];
    }, {cx,cy,seed:observations.seed});
    const bytes = Buffer.from(encoded, "base64");
    const file = "reference/" + cx + "_" + cy + ".png";
    await writeFile(join(output,file), bytes);
    manifest.chunks.push({cx,cy,file,sha256:createHash("sha256").update(bytes).digest("hex")});
  }
  if (errors.length) throw Error(errors.join("; "));
  await writeFile(join(output,"reference.json"),JSON.stringify(manifest,null,2)+"\n");
  console.log("CH_SOURCE_REFERENCE "+JSON.stringify({chunks:manifest.chunks.length,revision}));
} finally {
  if (browser) await browser.close();
  await server.close();
}
