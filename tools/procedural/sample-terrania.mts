// Run against a trusted, clean Terrania checkout with Node 24.
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";
import { execFileSync } from "node:child_process";

const [rootArg, seedArg, ...coordinates] = process.argv.slice(2);
if (!rootArg || !/^-?\d+$/.test(seedArg ?? "") || coordinates.length < 1 || coordinates.length > 16) {
  throw Error("usage: node sample-terrania.mts GAME_ROOT SEED CX,CY [...]");
}
const seed = Number(seedArg);
if (!Number.isInteger(seed) || seed < -(2**31) || seed >= 2**31) throw Error("invalid seed");
const root = resolve(rootArg);
const git = (...args: string[]) => execFileSync("git", ["-C", root, ...args], {encoding:"utf8"}).trim();
if (git("status", "--porcelain", "--untracked-files=all")) throw Error("trusted game checkout must be clean");
const revision = git("rev-parse", "HEAD");
const terrain = await import(pathToFileURL(join(root, "src/world/terrain.ts")).href);
const map = await import(pathToFileURL(join(root, "src/world/mapSize.ts")).href);
if (terrain.CHUNK_TILES !== 16 || map.MAP_EDGE_TILES !== 15625) throw Error("unsupported map contract");
const seen = new Set<string>();
const chunks = coordinates.map(raw => {
  if (!/^-?\d+,-?\d+$/.test(raw)) throw Error("invalid chunk coordinate");
  const [cx,cy] = raw.split(",").map(Number);
  if (![cx,cy].every(Number.isSafeInteger) || [cx,cy].some(v => Math.abs(v*16)>15625 || Math.abs(v*16+15)>15625)) throw Error("chunk outside map");
  const key = cx+","+cy;
  if (seen.has(key)) throw Error("duplicate chunk");
  seen.add(key);
  const tiles = [];
  for (let y=0;y<16;y++) for(let x=0;x<16;x++) {
    const tile = terrain.getTile(cx*16+x,cy*16+y,seed);
    tiles.push({ground:tile.ground,biome:tile.biome,tree:tile.tree,rock:tile.rock,glacier:tile.glacier===true,decoration:tile.decoration});
  }
  return {cx,cy,tiles};
});
if (git("rev-parse","HEAD") !== revision || git("status","--porcelain","--untracked-files=all")) throw Error("checkout changed during sampling");
process.stdout.write(JSON.stringify({contract:"CH_PROCEDURAL_TILES_V1",source:{adapter:"terrania-getTile-v1",revision},seed,chunks})+"\n");
