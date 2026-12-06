"""Compare new hero sprites against original and pre-rendered terrain at candidate game scale."""
import argparse
import json
import math
from pathlib import Path

from visual_audit import checked_image, digest, bounds_ok

HERO_REVISION = "946a1319afb3ff0b8d12fcebf8a6e9fb2a178521"
HEROES = ("knight", "mage", "druid")
CHUNKS = ((0,0),(100,100),(0,485))
TILE_PX = 32


def choose_positions(tiles):
    chosen = []
    for tx, ty in ((4,8),(8,8),(12,8)):
        options = [(x,y) for y in range(3,13) for x in range(3,13)
                   if tiles[y*16+x]["ground"] != "water"
                   and not any(tiles[y*16+x][k] for k in ("tree","rock","glacier"))
                   and all((x-a)**2+(y-b)**2 >= 9 for a,b in chosen)]
        if not options:
            raise ValueError("no separated walkable hero placement")
        chosen.append(min(options, key=lambda p: ((p[0]-tx)**2+(p[1]-ty)**2,p[1],p[0])))
    return chosen


def hero_frame(root, hero):
    from PIL import Image
    meta_path = root/"scripts/sprites3d/heroes/metadata"/f"{hero}_locomotion.meta.json"
    recipe_path = root/"scripts/sprites3d/heroes/recipes"/f"{hero}.recipe.json"
    meta = json.loads(meta_path.read_text())
    recipe = json.loads(recipe_path.read_text())
    info = meta["trueColor"]
    if meta["heroId"] != hero or meta["action"] != "locomotion" or meta["validationTrueColor"]["status"] != "pass":
        raise ValueError("unexpected hero metadata")
    if recipe["studio"]["views"][0] != "south_front" or recipe["actions"]["locomotion"]["frames"][0] != "idle_rest":
        raise ValueError("unexpected direction or frame")
    if (info["cell"],info["columns"],info["rows"]) != (160,8,4) or meta["pxPerUnit"] != 2:
        raise ValueError("unsupported hero scale/layout")
    path = root/"public/hero-sprites/sheets"/f"{hero}_locomotion.png"
    if path.name != info["file"] or digest(path) != info["sha256"] or path.stat().st_size != info["bytes"]:
        raise ValueError("hero sheet provenance mismatch")
    with Image.open(path) as sheet:
        if sheet.size != (1280,640) or sheet.mode != "RGBA" or sheet.format != "PNG":
            raise ValueError("hero sheet format")
        frame = sheet.crop((0,0,160,160)).resize((80,80),Image.Resampling.LANCZOS)
    bounds = frame.getchannel("A").point(lambda a: 255 if a>=128 else 0).getbbox()
    if not bounds:
        raise ValueError("empty hero frame")
    pivot = [round(meta["pivot"][k]/2) for k in ("footX","footY")]
    return frame,pivot,{"heroId":hero,"sheetSha256":info["sha256"],"metadataSha256":digest(meta_path),
                        "recipeSha256":digest(recipe_path),"candidatePivotPx":pivot,
                        "visibleBoundsPx":list(bounds),"visibleHeightPx":bounds[3]-bounds[1]}


def luma(rgb):
    return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]


def compose(background, heroes, positions):
    canvas=background.convert("RGBA")
    diagnostics=[]
    for (frame,pivot,record),(tx,ty) in zip(heroes,positions,strict=True):
        x,y=(tx*TILE_PX+TILE_PX//2,ty*TILE_PX+TILE_PX//2)
        left,top=x-pivot[0],y-pivot[1]
        if left<0 or top<0 or left+frame.width>512 or top+frame.height>512:
            raise ValueError("hero clipped")
        # Compare opaque silhouette boundary pixels with the corresponding underlying ground.
        alpha=frame.getchannel("A")
        contrasts=[]
        for py in range(1,frame.height-1):
            for px in range(1,frame.width-1):
                if alpha.getpixel((px,py))>=200 and min(alpha.getpixel((px+dx,py+dy)) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))<128:
                    contrasts.append(abs(luma(frame.getpixel((px,py)))-luma(background.getpixel((left+px,top+py)))))
        if not contrasts:
            raise ValueError("hero has no measurable contour")
        diagnostics.append({"heroId":record["heroId"],"tile":[tx,ty],"pivotPx":[x,y],
                            "edgeSamples":len(contrasts),"meanEdgeLumaContrast":round(sum(contrasts)/len(contrasts),2),
                            "lowContrastFraction":round(sum(v<24 for v in contrasts)/len(contrasts),4)})
        canvas.alpha_composite(frame,(left,top))
    return canvas.convert("RGB"),diagnostics


def main(root, hero_root, revision):
    from PIL import Image, ImageDraw
    if revision != HERO_REVISION:
        raise ValueError("unexpected hero revision")
    obs,ref,proxy,audit=(json.loads((root/f).read_text()) for f in ("observations.json","reference.json","proxy-report.json","visual-audit.json"))
    if audit["inputSha256"] != proxy["inputSha256"] or ref["revision"] != proxy["revision"] or ref["seed"] != obs["seed"] or proxy["seed"] != obs["seed"]:
        raise ValueError("terrain identity mismatch")
    top_record=next(r for r in proxy["renders"] if r["file"]=="proxy-top.png")
    if audit["proxyTopSha256"] != top_record["sha256"]:
        raise ValueError("proxy audit hash mismatch")
    top=checked_image(root/"proxy-top.png",top_record["sha256"],(1536,1024))
    heroes=[hero_frame(hero_root,hero) for hero in HEROES]
    board=Image.new("RGB",(1024,540*len(CHUNKS)),(22,25,29))
    draw=ImageDraw.Draw(board)
    scenes=[]
    for i,key in enumerate(CHUNKS):
        cx,cy=key
        chunk=next(c for c in obs["chunks"] if (c["cx"],c["cy"])==key)
        source=next(c for c in ref["chunks"] if (c["cx"],c["cy"])==key)
        layout=next(c for c in proxy["layout"] if (c["cx"],c["cy"])==key)
        if source["file"] != f"reference/{cx}_{cy}.png":
            raise ValueError("unexpected reference file")
        original=checked_image(root/source["file"],source["sha256"],(512,512))
        bounds=layout["topBoundsPx"]
        if not bounds_ok(bounds,*top.size):
            raise ValueError("bad proxy projection")
        candidate=top.transform((512,512),Image.Transform.EXTENT,tuple(bounds),Image.Resampling.BILINEAR)
        positions=choose_positions(chunk["tiles"])
        before,old=compose(original,heroes,positions)
        after,new=compose(candidate,heroes,positions)
        y=i*540
        draw.text((8,y+7),f"Original terrain + new heroes | chunk {cx},{cy}",fill="white")
        draw.text((520,y+7),"Blender terrain + same heroes | 32 px/tile",fill="white")
        board.paste(before,(0,y+28))
        board.paste(after,(512,y+28))
        scenes.append({"chunk":[cx,cy],"original":old,"candidate":new})
    board.save(root/"hero-terrain-review.png")
    report={"contract":"CH_PROCEDURAL_HERO_CONTEXT_V1","status":"diagnostic-not-approved",
            "terrainRevision":proxy["revision"],"heroRevision":revision,"seed":obs["seed"],
            "tilePx":TILE_PX,"heroScale":"2 sheet px per candidate game px; runtime integration not validated",
            "heroes":[r for _,_,r in heroes],"scenes":scenes,"boardSha256":digest(root/"hero-terrain-review.png"),
            "limitations":["static front idle composition, not actual runtime capture","archer not present in review branch",
                           "terrain proxy is flat with reused source textures; resampled from lower render resolution",
                           "no building or full entity layer, no color modifications, no artistic approval",
                           "contrast is diagnostic, not a quality score"]}
    (root/"hero-terrain-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CH_HERO_CONTEXT "+json.dumps(report,separators=(",",":")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("hero_root",type=Path)
    p.add_argument("revision")
    a=p.parse_args()
    main(a.root,a.hero_root,a.revision)
