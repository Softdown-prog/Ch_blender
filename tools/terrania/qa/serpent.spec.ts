import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createQaKnight100 } from "../../src/qa/QaKnight100.ts";
import { NEW_PLAYER_STATE } from "./support/returning-player.ts";

test.use({storageState:NEW_PLAYER_STATE});
test("QA V2: Cavaleiro persegue e derrota a Serpente natural com sprite real",async ({page},info)=>{
  const {hero}=JSON.parse(readFileSync("out/serpent-qa/spawn.json","utf8"));
  const knight=createQaKnight100(842136);
  knight.inventory.equipWeapon("astral",100);
  const errors:string[]=[];
  page.on("pageerror",e=>errors.push(e.message));
  await page.addInitScript(save=>{
    if(!localStorage.getItem("terrania-origins-v1"))
      localStorage.setItem("terrania-origins-v1",JSON.stringify(save));
    localStorage.setItem("terrania-preferences-v1",JSON.stringify({zoom:1,cameraMotion:false}));
    // Observe real Canvas drawImage calls without altering the pixels or game state.
    const frames=new Set<string>();
    Object.defineProperty(window,"__chSerpentFrames",{value:frames});
    const draw=CanvasRenderingContext2D.prototype.drawImage;
    CanvasRenderingContext2D.prototype.drawImage=function(...args:any[]){
      const img=args[0];
      if(img instanceof HTMLImageElement&&img.src.endsWith("/creatures/storm-serpent.png")&&args.length===9)
        frames.add(args[1]+":"+args[2]);
      return Reflect.apply(draw,this,args);
    };
  },{...knight.snapshot(),x:hero.x,y:hero.y});
  const time=new Date("2026-01-01T00:00:00Z");
  await page.clock.install({time});
  await page.clock.pauseAt(new Date(time.getTime()+1000));
  await page.goto("/jogar/?modo=solo");
  const canvas=page.locator("canvas#game"),toggle=page.locator("#battleToggle");
  const activate=(el:typeof canvas)=>info.project.name==="android"?el.tap():el.click();
  await expect.poll(async()=>{await page.clock.runFor(32);return canvas.count();},{intervals:[50]}).toBe(1);
  if(await toggle.getAttribute("aria-expanded")!=="true")await activate(toggle);
  const rows=page.locator('.battle-entry[aria-label^="Selecionar Serpente Abissal da Tempestade,"]');
  await expect.poll(async()=>{await page.clock.runFor(80);return rows.count();},{intervals:[50]}).toBeGreaterThan(0);
  const id=await rows.first().getAttribute("data-creature-id");
  expect(id).toMatch(/^regional:842136:/);
  const row=page.locator(`.battle-entry[data-creature-id="${id}"]`);
  const readSave=()=>page.evaluate(()=>JSON.parse(localStorage.getItem("terrania-origins-v1")!));
  expect((await readSave()).defeated).not.toContain(id);
  const before=await row.getAttribute("aria-label");
  expect(before).toContain("290 de 290");
  await expect.poll(async()=>{
    await page.clock.runFor(80);
    return page.evaluate(()=>Array.from((window as any).__chSerpentFrames).length);
  },{intervals:[50]}).toBeGreaterThan(0);
  await page.screenshot({path:info.outputPath("serpent-before.png")});
  await activate(row);
  await page.clock.runFor(100);
  await expect(page.locator("#classicTarget")).toContainText("Serpente Abissal da Tempestade");
  await expect.poll(async()=>{
    await page.clock.runFor(240);
    return (await readSave()).defeated?.includes(id);
  },{timeout:30000,intervals:[50],message:"derrota da mesma serpente natural selecionada"}).toBe(true);
  const save=await readSave();
  const frames=await page.evaluate(()=>Array.from((window as any).__chSerpentFrames));
  await page.screenshot({path:info.outputPath("serpent-after.png")});
  // kills counts only slimes; regional defeats are recorded by their exact ID.
  expect(save.defeated).toContain(id);
  await expect.poll(async()=>{await page.clock.runFor(32);return row.count();},{intervals:[50]}).toBe(0);
  expect(errors).toEqual([]);
  console.log("CH_SERPENT_QA "+JSON.stringify({profile:info.project.name,targetId:id,initialLabel:before,
    defeated:true,slimeKills:save.kills,heroHp:save.hp,spriteFrames:frames,errors}));
});
