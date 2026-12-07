"""Diagnostic comparison of actual source painter pixels and registered top proxy.
No threshold constitutes artistic approval. Geometry, height and props are separate.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

from planner import build_plan

SIDE = 256
TILE = 16


def bounds_ok(bounds, width, height):
    if len(bounds) != 4 or not all(math.isfinite(x) for x in bounds):
        return False
    x0, y0, x1, y1 = bounds
    return 0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height and abs((x1-x0)-(y1-y0)) < .1


def summarize(errors):
    if not errors:
        raise ValueError("no comparable ground samples")
    errors = sorted(errors)
    return {"samples":len(errors), "meanAbsoluteRGB":round(sum(errors)/len(errors),3),
            "p95AbsoluteRGB":round(errors[math.ceil(.95*len(errors))-1],3),
            "fractionOver24":round(sum(e>24 for e in errors)/len(errors),4)}


def clean_tile(tiles, x, y):
    # Exclude props and their immediate neighbors; not a prop fidelity metric.
    for j in range(max(0,y-1),min(16,y+2)):
        for i in range(max(0,x-1),min(16,x+2)):
            if any(tiles[j*16+i][k] for k in ("tree","rock","glacier")):
                return False
    return True


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_image(path, expected, size):
    from PIL import Image
    if digest(path) != expected:
        raise ValueError("image hash mismatch: "+path.name)
    with Image.open(path) as im:
        if im.format != "PNG" or im.size != size:
            raise ValueError("image format/size mismatch: "+path.name)
        im.load()
        return im.convert("RGB")


def audit(root):
    from PIL import Image, ImageChops, ImageDraw
    observations, plan, ref, proxy = (json.loads((root/name).read_text()) for name in
        ("observations.json","plan.json","reference.json","proxy-report.json"))
    if build_plan(observations) != plan or proxy["inputSha256"] != plan["inputSha256"]:
        raise ValueError("plan identity mismatch")
    for report in (ref,proxy):
        if report["revision"] != plan["source"]["revision"] or report["seed"] != plan["seed"]:
            raise ValueError("reference/proxy identity mismatch")
    renders = {r["file"]:r for r in proxy["renders"]}
    if set(renders) != {"proxy-top.png","proxy-oblique.png"} or len(proxy["renders"]) != 2:
        raise ValueError("unexpected renders")
    for name, record in renders.items():
        if (root/name).stat().st_size != record["bytes"]:
            raise ValueError("render size mismatch")
    top = checked_image(root/"proxy-top.png",renders["proxy-top.png"]["sha256"],(1536,1024))
    checked_image(root/"proxy-oblique.png",renders["proxy-oblique.png"]["sha256"],(1536,1024))
    refs = {(r["cx"],r["cy"]):r for r in ref["chunks"]}
    layout = {(r["cx"],r["cy"]):r for r in proxy["layout"]}
    keys = {(c["cx"],c["cy"]) for c in observations["chunks"]}
    if set(refs) != keys or set(layout) != keys or len(refs)!=len(ref["chunks"]) or len(layout)!=len(proxy["layout"]):
        raise ValueError("chunk coverage mismatch")
    row_height=SIDE+26
    board=Image.new("RGB",(SIDE*3,row_height*len(keys)),(25,29,34))
    draw=ImageDraw.Draw(board)
    chunks, all_errors = [], []
    for index, chunk in enumerate(observations["chunks"]):
        cx,cy=chunk["cx"],chunk["cy"]
        item=refs[(cx,cy)]
        name=f"reference/{cx}_{cy}.png"
        if item["file"] != name:
            raise ValueError("reference filename mismatch")
        original=checked_image(root/name,item["sha256"],(512,512))
        source=original.resize((SIDE,SIDE),Image.Resampling.BILINEAR)
        bounds=layout[(cx,cy)]["topBoundsPx"]
        if not bounds_ok(bounds,*top.size):
            raise ValueError("invalid projected chunk bounds")
        rendered=top.transform((SIDE,SIDE),Image.Transform.EXTENT,tuple(bounds),Image.Resampling.BILINEAR)
        diff=ImageChops.difference(source,rendered)
        heat=Image.new("RGB",(SIDE,SIDE),(40,40,40))
        errors=[]
        for ty in range(16):
            for tx in range(16):
                if not clean_tile(chunk["tiles"],tx,ty):
                    continue
                # Sample interior only to avoid texture filtering at tile edges.
                for y in range(ty*TILE+4,ty*TILE+12):
                    for x in range(tx*TILE+4,tx*TILE+12):
                        error=sum(diff.getpixel((x,y)))/3
                        errors.append(error)
                        heat.putpixel((x,y),(min(255,round(error*4)),0,0))
        all_errors.extend(errors)
        chunks.append({"cx":cx,"cy":cy,"metrics":summarize(errors) if errors else None,
                       "sourceSha256":item["sha256"],"topBoundsPx":bounds})
        y=index*row_height
        for i,(title,image) in enumerate((("Source "+str((cx,cy)),source),("Blender top",rendered),("RGB difference x4",heat))):
            draw.text((i*SIDE+4,y+5),title,fill="white")
            board.paste(image,(i*SIDE,y+26))
    board.save(root/"visual-review.png")
    report={"contract":"CH_PROCEDURAL_VISUAL_AUDIT_V1","status":"diagnostic-not-approved",
            "inputSha256":plan["inputSha256"],"revision":plan["source"]["revision"],
            "seed":plan["seed"],"proxyTopSha256":renders["proxy-top.png"]["sha256"],
            "groundMetrics":summarize(all_errors),"chunks":chunks,
            "boardSha256":digest(root/"visual-review.png"),
            "limitations":["ground texture reuse, not independent artistic reconstruction",
                           "props and neighbors excluded from RGB sample",
                           "no height, silhouette or full-game fidelity claim"]}
    (root/"visual-audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CH_PROCEDURAL_VISUAL_AUDIT "+json.dumps(report,separators=(",",":")))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    audit(parser.parse_args().root)
