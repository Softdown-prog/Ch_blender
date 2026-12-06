import { expect,test } from "@playwright/test";
import { readFileSync,writeFileSync } from "node:fs";
import { createQaKnight100 } from "../../src/qa/QaKnight100.ts";
import { NEW_PLAYER_STATE } from "./support/returning-player.ts";

type Encounter={seed:number;kind:string;id:string;name:string;maxHp:number;hero:{x:number;y:number}};
const encounters=JSON.parse(readFileSync("out/monster-qa/spawns.json","utf8")) as Encounter[];
test.use({storageState:NEW_PLAYER_STATE});
for(const e of encounters)test("QA regional natural: "+e.kind,async({page},info)=>{
  test.setTimeout(90000);
  const knight=createQaKnight100(e.seed);
  knight.inventory.equipWeapon("astral",100);
  const errors:string[]=[];
  page.on("pageerror",err=>errors.push(err.message));
  await page.addInitScript(({save,kind})=>{
    if(!localStorage.getItem("terrania-origins-v1"))
      localStorage.setItem("terrania-origins-v1",JSON.stringify(save));
    localStorage.setItem("terrania-preferences-v1",JSON.stringify({zoom:1,cameraMotion:false}));
    const frames=new Set<string>();
    Object.defineProperty(window,"__chQaFrames",{value:frames});
    const draw=CanvasRenderingContext2D.prototype.drawImage;
    CanvasRenderingContext2D.prototype.drawImage=function(...args:any[]){
      const img=args[0];
      if(img instanceof HTMLImageElement&&img.src.endsWith("/creatures/"+kind+".png")&&args.length===9)
        frames.add(args[1]+":"+args[2]);
      return Reflect.apply(draw,this,args);
    };
  },{save:{...knight.snapshot(),...e.hero},kind:e.kind});
  const time=new Date("2026-01-01T00:00:00Z");
  await page.clock.install({time});
  await page.clock.pauseAt(new Date(time.getTime()+1000));
  await page.goto("/jogar/?modo=solo");
  const canvas=page.locator("canvas#game"),toggle=page.locator("#battleToggle");
  const activate=(el:typeof canvas)=>info.project.name==="android"?el.tap():el.click();
  await expect.poll(async()=>{await page.clock.runFor(32);return canvas.count();},{intervals:[50]}).toBe(1);
  if(await toggle.getAttribute("aria-expanded")!=="true")await activate(toggle);
  const row=page.locator(`.battle-entry[data-creature-id="${e.id}"]`);
  await expect.poll(async()=>{await page.clock.runFor(80);return row.getAttribute("aria-label",{timeout:1000}).catch(()=>null);},
    {intervals:[50],timeout:15000}).toContain("Selecionar "+e.name+", vida "+e.maxHp+" de "+e.maxHp);
  const readSave=()=>page.evaluate(()=>JSON.parse(localStorage.getItem("terrania-origins-v1")!));
  const initial=await readSave();
  expect(initial.defeated).not.toContain(e.id);
  await expect.poll(async()=>{
    await page.clock.runFor(80);
    return page.evaluate(()=>Array.from((window as any).__chQaFrames).length);
  },{intervals:[50],timeout:15000}).toBeGreaterThan(0);
  await page.screenshot({path:info.outputPath("before.png")});
  await activate(row);
  await page.clock.runFor(100);
  // A weak creature can die on the first swing, so allow its verified defeat
  // instead of requiring a transient HUD label after the hit.
  const selected=await page.locator("#classicTarget").textContent();
  const immediatelyDefeated=(await readSave()).defeated?.includes(e.id);
  expect(selected?.includes(e.name)||immediatelyDefeated).toBe(true);
  await expect.poll(async()=>{
    await page.clock.runFor(240);
    return (await readSave()).defeated?.includes(e.id);
  },{timeout:50000,intervals:[50],message:"derrota do ID natural "+e.id}).toBe(true);
  await expect.poll(async()=>{await page.clock.runFor(32);return row.count();},{intervals:[50]}).toBe(0);
  const save=await readSave();
  expect(save.hp).toBeGreaterThan(0);
  expect(errors).toEqual([]);
  const frames=await page.evaluate(()=>Array.from((window as any).__chQaFrames));
  const report={kind:e.kind,profile:info.project.name,targetId:e.id,initialHp:e.maxHp,defeated:true,heroHp:save.hp,
    spriteFrames:frames,errors};
  await page.screenshot({path:info.outputPath("after.png")});
  writeFileSync(info.outputPath("report.json"),JSON.stringify(report,null,2)+"\n");
  console.log("CH_MONSTER_QA "+JSON.stringify(report));
});
