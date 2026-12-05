"""Read-only visual diagnostics for explicit Terrania 8x3 or 8x4 sheets. Never approves artwork."""
import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from PIL import Image
from runtime_contract import check, sheet_layout, VIEWS_V1

VIEWS = VIEWS_V1  # legacy API
CONTRACT = "CH_TERRANIA_VISUAL_AUDIT_V1"
CONTRACT_V2 = "CH_TERRANIA_VISUAL_AUDIT_V2"


def quantile(values, q):
    return sorted(values)[round((len(values)-1)*q)]


def frame_metrics(im, ppu, foot):
    alpha = im.getchannel("A")
    mask = alpha.point(lambda a: 255 if a >= 128 else 0)
    box = mask.getbbox()
    if not box:
        raise ValueError("No visible silhouette at alpha >=128")
    pixels = list(im.getdata())
    opaque = [p[:3] for p in pixels if p[3] >= 250]
    coords = [(i % im.width, i // im.width) for i,p in enumerate(pixels) if p[3] >= 128]
    luma = [(2126*p[0]+7152*p[1]+722*p[2])/10000 for p in opaque]
    center = [statistics.mean(c[i] for c in coords) for i in (0,1)]
    return {"bounds":list(box), "widthUnits":round((box[2]-box[0])/ppu,2),
            "heightUnits":round((box[3]-box[1])/ppu,2),
            "bottomFromPivotUnits":round((box[3]-foot[1])/ppu,2),
            "centerFromPivotUnits":[round((center[i]-foot[i])/ppu,2) for i in (0,1)],
            "coverage":round(len(coords)/(im.width*im.height),4),
            "opaquePixels":len(opaque),
            "lumaP10P90":[round(quantile(luma,q),2) for q in (.1,.9)] if luma else None,
            "medianRGB":"#"+"".join(f"{round(statistics.median(p[i] for p in opaque)):02X}" for i in range(3)) if opaque else None}


def difference(a,b):
    # Ignore hidden RGB; compare alpha masks and premultiplied visible channels.
    pairs = [(p,q) for p,q in zip(a.getdata(),b.getdata()) if max(p[3],q[3]) >= 128]
    if not pairs:
        raise ValueError("Empty motion pair")
    union = sum(max(p[3],q[3]) >= 128 for p,q in pairs)
    intersection = sum(min(p[3],q[3]) >= 128 for p,q in pairs)
    delta = sum(sum(abs(p[i]*p[3]-q[i]*q[3])/255 for i in range(3))+abs(p[3]-q[3])
                for p,q in pairs)/(union*4*255)
    return {"silhouetteChange":round(1-intersection/union,4),"visibleChange":round(delta,4)}


def analyze(sheet, recipe, layout_version=1):
    evidence = check(recipe,sheet,layout_version)
    directions,_ = sheet_layout(layout_version)
    reg = recipe["registry"]
    c, ppu = reg["cell"], reg["pxPerUnit"]
    foot = (reg["footX"],reg["footY"])
    views, flags = {}, []
    with Image.open(sheet) as image:
        for row,view in enumerate(directions):
            frames = [image.crop((i*c,row*c,(i+1)*c,(row+1)*c)) for i in range(8)]
            metrics = [frame_metrics(f,ppu,foot) for f in frames]
            walk = [difference(frames[i],frames[(i+1)%6]) for i in range(6)]
            attack = [difference(frames[0],frames[i]) for i in (6,7)]
            change = max(x["visibleChange"] for x in walk)
            # Initial advisory heuristics only: no cross-species quality ranking.
            if change < .015:
                flags.append({"view":view,"code":"SUBTLE_WALK"})
            if any(x["visibleChange"] < .015 for x in attack):
                flags.append({"view":view,"code":"SUBTLE_WINDUP"})
            if any(x["lumaP10P90"] is None for x in metrics):
                flags.append({"view":view,"code":"NO_OPAQUE_COLOR_SAMPLE"})
            elif metrics[0]["lumaP10P90"][1]-metrics[0]["lumaP10P90"][0] < 25:
                flags.append({"view":view,"code":"LOW_IDLE_LUMA_SPREAD"})
            views[view] = {"frames":metrics,"walkTransitions":walk,"windupFromIdle":attack,
                           "maxWalkChange":change,"idleWidthUnits":metrics[0]["widthUnits"],
                           "idleHeightUnits":metrics[0]["heightUnits"]}
    return {"contract":CONTRACT if layout_version==1 else CONTRACT_V2,"assetId":recipe["assetId"],"sheet":evidence,"views":views,
            "flags":flags,"status":"review-required","promotion":"candidate-not-approved"}


def summary(report):
    return {"contract":report["contract"],"assetId":report["assetId"],"status":report["status"],
            "sha256":report["sheet"]["sha256"],"flags":report["flags"],
            "idle":{v:{"widthUnits":d["idleWidthUnits"],"heightUnits":d["idleHeightUnits"],
                       "maxWalkChange":d["maxWalkChange"]} for v,d in report["views"].items()}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sheet",type=Path,required=True)
    p.add_argument("--recipe",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--expected-sha256")
    p.add_argument("--layout-version",type=int,choices=(1,2),default=1)
    a=p.parse_args()
    try:
        if a.expected_sha256 and hashlib.sha256(a.sheet.read_bytes()).hexdigest()!=a.expected_sha256:
            raise ValueError("Source PNG SHA256 mismatch")
        if a.out.resolve() in (a.sheet.resolve(),a.recipe.resolve()):
            raise ValueError("Output must not overwrite input")
        result=analyze(a.sheet,json.loads(a.recipe.read_text()),a.layout_version)
        a.out.write_text(json.dumps(result,indent=2)+"\n")
        print("CH_VISUAL_AUDIT "+json.dumps(summary(result),separators=(",",":")))
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({"contract":CONTRACT if a.layout_version==1 else CONTRACT_V2,"status":"error","code":"CH_VISUAL_INPUT_INVALID","message":str(exc)[:180]}))
        return 11
    return 0


if __name__=="__main__":
    raise SystemExit(main())
