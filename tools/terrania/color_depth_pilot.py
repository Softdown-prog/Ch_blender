"""Measure loss from 160/256-color quantization against verified RGBA game sheets.

Input: extracted CH Blender Actions artifact directory, with report.json and PNG.
This never modifies the source, canonical materials, studio, or game assets.
"""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

CONTRACT = "CH_TERRANIA_COLOR_DEPTH_PILOT_V1"


def load(source, asset):
    source = Path(source)
    asset_file = source / (asset + ".png")
    if not asset_file.is_file():
        raise ValueError("Missing source PNG for requested asset")
    data = asset_file.read_bytes()
    report = json.loads((source / "report.json").read_text(encoding="utf-8"))
    if (report.get("status") != "pass" or report.get("assetId") != asset
            or hashlib.sha256(data).hexdigest() != report.get("sheet", {}).get("sha256")):
        raise ValueError("Unverified original render or wrong asset")
    with Image.open(asset_file) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.width % 8 or im.height != im.width // 2:
            raise ValueError("Expected exact RGBA 8x4 original")
        return im.copy(), len(data), hashlib.sha256(data).hexdigest()


def compare(source, asset, output):
    reference, source_bytes, digest = load(source, asset)
    dest = Path(output)
    if not dest.is_dir():
        raise ValueError("Create a separate output directory first")
    result = []
    for mode in ("160", "256", "rgba"):
        image = (reference.copy() if mode == "rgba" else reference.quantize(
            colors=int(mode), method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE).convert("RGBA"))
        path = dest / (asset + "-" + mode + ".png")
        if path.exists():
            raise ValueError("Refusing overwrite")
        image.save(path, optimize=True)
        alpha_delta = ImageChops.difference(reference.getchannel("A"), image.getchannel("A"))
        rgb_delta = ImageChops.difference(reference, image).convert("RGB")
        rgb = ImageStat.Stat(rgb_delta, mask=reference.getchannel("A")).mean
        result.append({"mode":mode, "pngBytes":path.stat().st_size,
                       "weightedVisibleRgbError":round(sum(rgb)/3, 3),
                       "meanAlphaError":round(ImageStat.Stat(alpha_delta).mean[0], 3),
                       "alphaUnchanged":alpha_delta.getbbox() is None,
                       "decodedRGBABytes":image.width*image.height*4})
    return {"assetId":asset, "sourceBytes":source_bytes, "sourceSha256":digest,
            "size":[reference.width,reference.height], "variants":result}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",action="append",required=True,help="asset=extracted-artifact-dir")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    if args.out.exists():
        parser.error("Refusing output directory overwrite")
    selected={}
    for value in args.source:
        if "=" not in value:
            parser.error("Expected --source asset=directory")
        asset,source=value.split("=",1)
        if not asset or not all(c.isalnum() or c=="-" for c in asset) or not source or asset in selected:
            parser.error("Invalid/repeated asset")
        selected[asset]=source
    for asset,source in selected.items():
        load(source,asset)
    args.out.mkdir(parents=True)
    results=[compare(path,asset,args.out) for asset,path in selected.items()]
    report={"contract":CONTRACT,"status":"review-only","assets":results}
    (args.out/"metrics.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,separators=(",",":")))


if __name__ == "__main__":
    main()
