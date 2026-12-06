// Find exact natural spawns in the pinned game, not injected monsters.
import { regionalSurfaceSpawns } from "../../src/actors/RegionalMonster.ts";
import { centerSurfaceSpawns } from "../../src/actors/centerSpawns.ts";
import { SeedCollision } from "../../src/world/collision.ts";
import { clearPath } from "../../src/engine/movement/TapNavigator.ts";
import { CHUNK_TILES } from "../../src/world/terrain.ts";
import { CREATURE_CATALOG } from "../../src/actors/CreatureCatalog.ts";
import { mkdirSync, writeFileSync } from "node:fs";
const seed=842136, world=new SeedCollision(seed);
const batches={
  north:{kinds:["ice-giant","ice-dragon","frost-spirit"],box:[-1000,1000,-8500,-3550]},
  center:{kinds:["gray-wolf","wild-boar","walking-mushroom"],box:[-1100,1100,-1100,1100]},
  east:{kinds:["coral-crab"],box:[3550,11500,-960,960]},
};
const batch=batches[process.argv[2]];
if(!batch)throw Error("Unknown batch");
const pending=new Set(batch.kinds), found=[];
const [xmin,xmax,ymin,ymax]=batch.box.map(x=>Math.floor(x/CHUNK_TILES));
for(let cy=ymin;cy<=ymax&&pending.size;cy++)for(let cx=xmin;cx<=xmax&&pending.size;cx++){
  const mobs=process.argv[2]==="center"?centerSurfaceSpawns(cx,cy,seed):regionalSurfaceSpawns(cx,cy,seed);
  for(const mob of mobs){
    if(!pending.has(mob.kind))continue;
    for(const [dx,dy] of [[160,0],[-160,0],[0,160],[0,-160]]){
      const hero={x:mob.x+dx,y:mob.y+dy};
      if(!world.canMove(hero.x,hero.y)||!clearPath(hero,mob,world))continue;
      const def=CREATURE_CATALOG[mob.kind];
      found.push({seed,kind:mob.kind,id:mob.id,name:def.name,maxHp:def.maxHp,hero,spawn:{x:mob.x,y:mob.y}});
      pending.delete(mob.kind);break;
    }
  }
}
mkdirSync("out/monster-qa",{recursive:true});
writeFileSync("out/monster-qa/spawns.json",JSON.stringify(found,null,2)+"\n");
console.log("CH_QA_SPAWNS "+JSON.stringify({found,pending:[...pending]}));
if(pending.size)process.exitCode=1;
