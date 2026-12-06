// Run inside the pinned disposable Terrania checkout. Uses real game renderer and images.
import { build } from "esbuild";
import { chromium, devices } from "@playwright/test";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";

const candidate=resolve(process.argv[2] ?? "");
const out=resolve(process.argv[3] ?? "out/v2-performance");
mkdirSync(out,{recursive:true});
const bundle=await build({stdin:{contents:`
  import {renderRegionalCreature} from "./src/render/regionalCreatures.ts";
  import {CREATURE_CATALOG} from "./src/actors/CreatureCatalog.ts";
  import {CREATURE_SPRITES} from "./src/render/creatures/shared/creatureSprites.ts";
  import {loadSpriteSheet} from "./src/render/sprites/spriteSheet.ts";
  globalThis.CH={renderRegionalCreature,CREATURE_CATALOG,CREATURE_SPRITES,loadSpriteSheet};
`,resolveDir:process.cwd(),loader:"ts"},bundle:true,format:"iife",write:false,logLevel:"error"});
const browser=await chromium.launch();
const results=[];
try {
  for(const profile of ["desktop","android"]) {
    for(const variant of ["published","candidate"]) {
      const context=await browser.newContext(profile==="desktop"?devices["Desktop Chrome"]:devices["Pixel 5"]);
      try {
        const page=await context.newPage();
        const errors=[];
        page.on("pageerror",e=>errors.push(e.message));
        const served=new Set();
        await page.route("http://t.local/**",async route=>{
          const path=new URL(route.request().url()).pathname;
          if(/^\/creatures\/[a-z0-9-]+\.png$/.test(path)){
            const file=variant==="candidate"&&path==="/creatures/coral-crab.png"?candidate:resolve("public"+path);
            served.add(path);
            return route.fulfill({body:readFileSync(file),contentType:"image/png"});
          }
          return route.fulfill({body:'<meta name="viewport" content="width=device-width, initial-scale=1"><canvas id="c"></canvas>',contentType:"text/html"});
        });
        await page.goto("http://t.local/");
        await page.addScriptTag({content:bundle.outputFiles[0].text});
        const report=await page.evaluate(async ()=>{
          const K=globalThis.CH, specs=Object.entries(K.CREATURE_SPRITES);
          const started=performance.now();
          for(const [,s] of specs) K.loadSpriteSheet(s.sheet);
          const images=await Promise.all(specs.map(async ([kind,s])=>{
            const deadline=performance.now()+20000;
            let img;
            while(!(img=K.loadSpriteSheet(s.sheet))){
              if(performance.now()>deadline)throw Error("Image load timeout: "+kind);
              await new Promise(r=>setTimeout(r,20));
            }
            await img.decode();
            if(img.width!==8*s.cell||img.height!==4*s.cell)throw Error("Wrong dimensions: "+kind);
            return {kind,width:img.width,height:img.height};
          }));
          const loadDecodeMs=performance.now()-started;
          const canvas=document.getElementById("c"),w=innerWidth,h=innerHeight;
          canvas.width=w;canvas.height=h;
          const ctx=canvas.getContext("2d");
          const stats=values=>{
            const v=[...values].sort((a,b)=>a-b);
            return {mean:v.reduce((a,b)=>a+b,0)/v.length,p95:v[Math.ceil(v.length*.95)-1],max:v.at(-1)};
          };
          const draw=(count,frame)=>{
            ctx.clearRect(0,0,w,h);
            for(let i=0;i<count;i++){
              const kind=specs[i%specs.length][0],col=i%8,row=Math.floor(i/8);
              K.renderRegionalCreature(ctx,{kind,id:"bench-"+i,hp:K.CREATURE_CATALOG[kind].maxHp,
                moving:1,motionPhase:frame*.2+i,vertical:0,facing:i%2?1:-1},(col+.5)*w/8,
                (row+1)*h/(Math.ceil(count/8)+1),frame/60);
            }
          };
          const workloads=[];
          for(const count of [28,56]){
            for(let n=0;n<10;n++)draw(count,n);
            const cpu=[],intervals=[];
            let prev=await new Promise(requestAnimationFrame);
            for(let n=0;n<60;n++){
              const t=await new Promise(requestAnimationFrame);
              intervals.push(t-prev);prev=t;
              const begin=performance.now();draw(count,n);cpu.push(performance.now()-begin);
            }
            workloads.push({count,drawSubmissionMs:stats(cpu),rafIntervalMs:stats(intervals)});
          }
          return {imageCount:images.length,decodedRGBABytes:images.reduce((n,x)=>n+4*x.width*x.height,0),
            loadDecodeMs,viewport:{width:w,height:h,devicePixelRatio},workloads};
        });
        if(errors.length||served.size!==report.imageCount)throw Error(JSON.stringify({errors,served:served.size,report}));
        await page.screenshot({path:resolve(out,profile+"-"+variant+".png")});
        results.push({profile,variant,...report});
      } finally {await context.close();}
    }
  }
} finally {await browser.close();}
const result={contract:"CH_TERRANIA_BROWSER_SPRITE_BENCH_V1",scope:"hosted Chromium renderer microbenchmark; not real device FPS or gameplay RSS",results};
writeFileSync(resolve(out,"performance.json"),JSON.stringify(result,null,2)+"\n");
console.log("CH_V2_BROWSER_PERF "+JSON.stringify(result));
