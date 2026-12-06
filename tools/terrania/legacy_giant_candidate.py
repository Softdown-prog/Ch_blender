"""Prepare and validate a legacy giant candidate with larger canvas, unchanged world scale."""
import argparse
import hashlib
import json
from pathlib import Path

VIEWS=("front","back","side","west")
CELL=160
RES=480


def prepare(source, output):
    code=source.read_text()
    for old,new in (
        ("cam.ortho_scale = 6.4","cam.ortho_scale = 8.0"),
        ("sc.render.threads = 4","sc.render.threads_mode = 'FIXED'; sc.render.threads = 2"),
    ):
        if code.count(old)!=1:
            raise ValueError("Unexpected pinned legacy source: "+old)
        code=code.replace(old,new)
    output.write_text(code)


def verify(frames, sheet, out):
    from PIL import Image
    expected={f"{v}_{i}.png" for v in VIEWS for i in range(8)}
    if {p.name for p in frames.glob("*.png")}!=expected:
        raise ValueError("Expected exactly 32 real frames")
    def bounds(im):
        box=im.getchannel("A").getbbox()
        if not box or min(box[:2])<=0 or box[2]>=im.width or box[3]>=im.height:
            raise ValueError("Empty or clipped cell: "+str(box))
        return box
    evidence={}
    for name in sorted(expected):
        p=frames/name
        with Image.open(p) as im:
            if im.mode!="RGBA" or im.size!=(RES,RES):
                raise ValueError("Bad frame format: "+name)
            evidence[name]={"bounds":bounds(im),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    with Image.open(sheet) as im:
        if im.mode!="RGBA" or im.size!=(8*CELL,4*CELL):
            raise ValueError("Bad sheet format")
        cells=[]
        for row in range(4):
            for col in range(8):
                cells.append(bounds(im.crop((col*CELL,row*CELL,(col+1)*CELL,(row+1)*CELL))))
    size=sheet.stat().st_size
    result={"contract":"CH_TERRANIA_LEGACY_GIANT_CANDIDATE_V2","promotion":"candidate-not-approved",
        "assetId":"ice-giant","layoutVersion":2,"frames":32,"registryCandidate":{"cell":160,
        "pxPerUnit":1,"footX":80,"footY":128,"shadowRadius":22,"barY":-86},
        "camera":{"orthoScale":8.0,"targetZ":2.5},"sheet":{"bytes":size,
        "sha256":hashlib.sha256(sheet.read_bytes()).hexdigest(),"size":[1280,640],
        "withinCandidateBudget":size<=350000,"withinGameBudget":size<=256000},
        "frameEvidence":evidence,"cellBounds":cells}
    out.write_text(json.dumps(result,indent=2)+"\n")
    print("CH_GIANT_CANDIDATE "+json.dumps({k:v for k,v in result.items() if k not in ("frameEvidence","cellBounds")},separators=(",",":")))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("prepare","verify"))
    p.add_argument("paths",nargs="+",type=Path)
    a=p.parse_args()
    if a.mode=="prepare":
        prepare(*a.paths)
    else:
        verify(*a.paths)
