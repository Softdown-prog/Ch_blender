"""Measure encoded PNG colors from controlled material swatches, not albedo."""
import hashlib
import statistics
from pathlib import Path

SIZE = 240


def hex_rgb(rgb):
    return "#" + "".join(f"{x:02X}" for x in rgb)


def measure(path):
    from PIL import Image
    with Image.open(path) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.size != (SIZE, SIZE):
            raise ValueError("Invalid calibration PNG")
        alpha = im.getchannel("A")
        bbox = alpha.getbbox()
        if not bbox or min(bbox[:2]) < 2 or max(bbox[2:]) > SIZE-2:
            raise ValueError("Empty or cropped sample")
        # Exclude transparent edges; transmissive materials may have fewer opaque pixels.
        pixels = [p[:3] for p in im.getdata() if p[3] >= 250]
        if len(pixels) < 100:
            raise ValueError("Insufficient opaque pixels")
        # Rank actual pixels by encoded luma; select real RGB triples, not a fabricated combination.
        pixels.sort(key=lambda p: (2126*p[0]+7152*p[1]+722*p[2], p))
        quantiles = {f"p{q}": hex_rgb(pixels[round((len(pixels)-1)*q/100)]) for q in (10,50,90)}
        return {"opaquePixels": len(pixels), "bounds": list(bbox), "encodedLumaQuantiles": quantiles,
                "medianRGB": hex_rgb(tuple(round(statistics.median(p[i] for p in pixels)) for i in range(3))),
                "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}
