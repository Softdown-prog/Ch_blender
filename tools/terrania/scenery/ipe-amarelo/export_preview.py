"""Prepare transparent candidate preserving aspect; never promote to runtime."""
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

out=Path(sys.argv[1])
reference=Path(sys.argv[2])
report=json.loads((out/"preflight.json").read_text())
raw=Image.open(out/"raw.png").convert("RGBA")
bbox=raw.getchannel("A").point(lambda a: 255 if a>15 else 0).getbbox()
assert bbox and bbox[0]>0 and bbox[1]>0 and bbox[2]<raw.width and bbox[3]<raw.height
crop=raw.crop(bbox)
crop.thumbnail((164,174),Image.Resampling.LANCZOS)
canvas=Image.new("RGBA",(164,174))
offset=((164-crop.width)//2,174-crop.height)
canvas.alpha_composite(crop,offset)
path=out/"ipe-amarelo-candidate.png"
canvas.save(path,optimize=True)
assert 0<path.stat().st_size<=80000
fx,fy=report["foot"]
foot=[round(offset[0]+(fx*raw.width-bbox[0])*crop.width/(bbox[2]-bbox[0]),2),
      round(offset[1]+((1-fy)*raw.height-bbox[1])*crop.height/(bbox[3]-bbox[1]),2)]
# Foot in candidate pixels is measured, not assumed; integration must use it.
report.update({"status":"rendered-candidate-not-approved","pngBytes":path.stat().st_size,
               "pngSha256":hashlib.sha256(path.read_bytes()).hexdigest(),
               "pngSize":list(canvas.size),"projectedFootPixels":foot,"rawAlphaBounds":bbox})
(out/"candidate.json").write_text(json.dumps(report,indent=2))
green=Image.open(reference).convert("RGBA")
green.thumbnail((164,174),Image.Resampling.LANCZOS)
board=Image.new("RGB",(384,448),"#20292a")
draw=ImageDraw.Draw(board)
for row,bg in enumerate(("#d3c9ad","#32473c")):
    y=24+row*212
    draw.rectangle((0,y,383,y+191),fill=bg)
    board.paste(green,(14,y+184-green.height),green)
    board.paste(canvas,(206,y+184-canvas.height),canvas)
    draw.text((14,y+2),"Approved green",fill="#101010" if row==0 else "#ffffff")
    draw.text((206,y+2),"Ipe candidate",fill="#101010" if row==0 else "#ffffff")
board.save(out/"comparison.png")
print("IPE_CANDIDATE",json.dumps(report,separators=(",",":")))
