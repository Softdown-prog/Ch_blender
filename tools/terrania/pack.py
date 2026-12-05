"""Pack approved-size rendered RGBA frames for Terrania; no Blender or game runtime dependency."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image

PROFILE = json.loads(Path(__file__).with_name("profile.json").read_text(encoding="utf-8"))
DIRECTIONS = tuple(PROFILE["directions"])
CLIPS = PROFILE["clips"]
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}", re.ASCII)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, low, high):
    return type(value) is int and low <= value <= high


def pack(spec, input_dir, output_dir):
    """Input color-only frames at final gameplay scale, fixed canvas and anchor."""
    require(spec.get("contract") == "CH_TERRANIA_FRAMES_V1", "Wrong frame contract")
    asset = spec.get("assetId")
    require(isinstance(asset, str) and ID.fullmatch(asset), "Invalid asset ID")
    clip = spec.get("clip")
    require(isinstance(clip, str) and clip in CLIPS, "Unknown clip")
    require(spec.get("tilePixels") == PROFILE["runtime"]["tilePixels"], "Wrong tile scale")
    size = spec.get("frameSize")
    require(isinstance(size, list) and len(size) == 2 and all(integer(v, 1, 512) for v in size), "Invalid frame size")
    w, h = size
    pivot = spec.get("pivot")
    require(isinstance(pivot, list) and len(pivot) == 2 and integer(pivot[0], 0, w-1) and integer(pivot[1], 0, h-1), "Invalid ground pivot")
    count = spec.get("frameCount")
    require(integer(count, 1, 32), "Invalid frame count")
    duration = spec.get("frameDurationMs")
    require(integer(duration, 1, 10000), "Invalid frame duration")
    directions = spec.get("directions")
    require(directions == list(DIRECTIONS), "Expected all eight directions in canonical order")
    frames = spec.get("frames")
    require(isinstance(frames, list) and len(frames) == len(DIRECTIONS)*count, "Incomplete frame set")
    width, height = w*count, h*len(DIRECTIONS)
    limit = PROFILE["runtime"]["maxAtlasSide"]
    require(width <= limit and height <= limit and width*height*4 <= PROFILE["runtime"]["maxDecodedBytes"], "Atlas exceeds memory/size budget")
    input_dir = Path(input_dir).resolve()
    output_dir = Path(output_dir).resolve()
    require(input_dir != output_dir, "Use separate input and output directories")
    atlas = Image.new("RGBA", (width, height))
    records = []
    seen = set()
    for i, frame in enumerate(frames):
        direction, number = DIRECTIONS[i//count], i%count
        require(isinstance(frame, dict) and frame.get("direction") == direction and type(frame.get("frame")) is int and frame["frame"] == number, "Wrong frame order")
        require(frame.get("pivot") == pivot, "Ground pivot drift")
        name = frame.get("file")
        require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9_.-]+[.]png", name) and name not in seen, "Invalid or repeated frame file")
        seen.add(name)
        path = (input_dir/name).resolve()
        require(path.parent == input_dir, "Frame path outside input")
        with Image.open(path) as im:
            require(im.format == "PNG" and im.mode == "RGBA" and im.size == (w,h), "Expected RGBA PNG at fixed frame size")
            bounds = im.getchannel("A").getbbox()
            require(bounds is not None, "Empty frame")
            require(bounds[0] > 0 and bounds[1] > 0 and bounds[2] < w and bounds[3] < h, "Frame touches edge; possible cropping")
            x, y = number*w, (i//count)*h
            atlas.paste(im, (x,y))
        records.append({"direction":direction,"frame":number,"x":x,"y":y,"width":w,"height":h,
                        "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = asset+"-"+clip
    atlas_path = output_dir/(stem+".png")
    manifest_path = output_dir/(stem+".json")
    require(not atlas_path.exists() and not manifest_path.exists(), "Use fresh output; refusing overwrite")
    atlas.save(atlas_path, format="PNG")
    manifest = {"contract":"CH_TERRANIA_SPRITE_V1","profile":PROFILE["contract"],"assetId":asset,
                "clip":clip,"loop":CLIPS[clip]["loop"],"tilePixels":32,"frameSize":size,
                "pivot":pivot,"frameDurationMs":duration,"frameCount":count,"directions":directions,
                "atlas":atlas_path.name,"atlasSize":[width,height],"decodedBytes":width*height*4,
                "atlasSha256":hashlib.sha256(atlas_path.read_bytes()).hexdigest(),
                "frames":records,"promotion":"candidate-not-approved"}
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = pack(json.loads(args.spec.read_text(encoding="utf-8")), args.input, args.output)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
