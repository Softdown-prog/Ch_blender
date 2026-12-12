"""Review-only GIF from a canonical V2 Terrania atlas. Never writes to the atlas."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from runtime_contract import VIEWS_V2

FILENAME = "walk-preview.gif"
SIZE = (510, 535)
FRAME_COUNT = 6
FRAME_MS = 100  # review cadence, not a gameplay value
LABELS = ("Sul · frente", "Norte · costas", "Leste · direita", "Oeste · esquerda")


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Older Pillow without a scalable bundled font.
        return ImageFont.load_default()


def board(atlas, cell, pivot_y, title, phase):
    im = Image.new("RGB", SIZE, "#151c22")
    draw = ImageDraw.Draw(im)
    draw.text((20, 14), title, font=font(23), fill="#f2e5cf")
    draw.text((21, 45), "Caminhada · 4 direções · prévia ampliada", font=font(13), fill="#b9c7cf")
    for i in range(FRAME_COUNT):
        left = 421 + 12*i
        draw.ellipse((left, 49, left+5, 54), fill="#f2e5cf" if i == phase else "#59635f")
    for row, label in enumerate(LABELS):
        x, y = 18+242*(row%2), 75+225*(row//2)
        draw.rounded_rectangle((x,y,x+232,y+214), radius=12, fill="#303838",
                               outline="#59615c", width=1)
        draw.text((x+12, y+7), label, font=font(15), fill="#f2e5cf")
        foot = y+22+round(pivot_y*192/cell)
        draw.line((x+24,foot,x+208,foot), fill="#525b57")
        box = (phase*cell,row*cell,(phase+1)*cell,(row+1)*cell)
        with atlas.crop(box) as original, original.resize((192,192), Image.Resampling.NEAREST) as sprite:
            im.paste(sprite,(x+20,y+22),sprite)
    return im


def write_preview(sheet, output, title, pivot_y):
    if output.resolve() == sheet.resolve() or output.exists() or output.is_symlink():
        raise ValueError("Walking preview needs a new, separate GIF path")
    with Image.open(sheet) as atlas:
        cell = atlas.width//8
        if (atlas.format != "PNG" or atlas.mode != "RGBA" or
                not 64 <= cell <= 256 or atlas.size != (cell*8,cell*4)):
            raise ValueError("Expected an RGBA V2 atlas (8 columns, 4 rows)")
        if type(pivot_y) is not int or not 0 < pivot_y < cell:
            raise ValueError("Invalid ground pivot")
        for row in range(4):
            for i in range(FRAME_COUNT):
                with atlas.crop((i*cell,row*cell,(i+1)*cell,(row+1)*cell)) as frame:
                    bounds = frame.getchannel("A").getbbox()
                    if not bounds or min(bounds[:2]) <= 0 or max(bounds[2:]) >= cell:
                        raise ValueError(f"Empty or clipped walk frame {row}:{i}")
        frames = [board(atlas,cell,pivot_y,title[:52],i) for i in range(FRAME_COUNT)]
    # One palette for the complete loop to avoid color flutter.
    with Image.new("RGB",(SIZE[0],SIZE[1]*FRAME_COUNT)) as strip:
        for i, im in enumerate(frames):
            strip.paste(im,(0,i*SIZE[1]))
        with strip.quantize(colors=256) as palette:
            indexed = [im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
    with output.open("xb") as stream:
        indexed[0].save(stream,format="GIF",save_all=True,append_images=indexed[1:],
                        duration=FRAME_MS,loop=0,disposal=2,optimize=False)
    for im in (*frames,*indexed):
        im.close()
    with Image.open(output) as gif:
        if gif.size != SIZE or gif.n_frames != FRAME_COUNT or gif.info.get("loop") != 0:
            raise ValueError("Incomplete walking GIF")
    raw = output.read_bytes()
    return {"path":output.name,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "sourceSheetSha256":hashlib.sha256(sheet.read_bytes()).hexdigest(),
            "views":list(VIEWS_V2),"frames":FRAME_COUNT,"durationMs":FRAME_MS,
            "status":"review-only"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sheet",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--foot-y",type=int,required=True)
    p.add_argument("--title")
    a = p.parse_args()
    try:
        report = write_preview(a.sheet,a.output,a.title or a.sheet.stem.replace("-"," ").title(),a.foot_y)
    except (OSError,ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
