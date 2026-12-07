"""Ground transfer gate: reject texture/orientation/edge regressions and oversized PNGs."""
import argparse
import json
from pathlib import Path

from planner import build_plan
from visual_audit import checked_image

SIZE = 512
MAX_BYTES = 512 * 1024
MAX_EDGE_CHANNEL_ERROR = 8
MAX_MEAN_CHANNEL_ERROR = 3


def compare(source, candidate):
    from PIL import ImageChops
    diff = ImageChops.difference(source, candidate)
    hist = diff.histogram()
    mean = sum((i % 256) * n for i, n in enumerate(hist)) / (SIZE * SIZE * 3)
    # Compare the original border, not equality to the neighbor:
    # adjacent source pixels need not have identical colors.
    strips = ((0, 0, SIZE, 2), (0, SIZE-2, SIZE, SIZE),
              (0, 0, 2, SIZE), (SIZE-2, 0, SIZE, SIZE))
    edge = max(max(channel[1] for channel in diff.crop(box).getextrema()) for box in strips)
    return {"meanAbsoluteRGB": round(mean, 6), "maxEdgeChannelError": edge,
            "pass": mean <= MAX_MEAN_CHANNEL_ERROR and edge <= MAX_EDGE_CHANNEL_ERROR}


def main(root):
    obs, plan, ref, pack = (json.loads((root/n).read_text()) for n in
                           ("observations.json", "plan.json", "reference.json", "ground-candidate.json"))
    if build_plan(obs) != plan or pack["inputSha256"] != plan["inputSha256"]:
        raise ValueError("input provenance mismatch")
    if (pack["revision"], pack["seed"]) != (ref["revision"], ref["seed"]) or (ref["revision"], ref["seed"]) != (plan["source"]["revision"], plan["seed"]):
        raise ValueError("source identity mismatch")
    if pack["contract"] != "CH_TERRAIN_GROUND_CANDIDATE_V1" or pack["status"] != "candidate-not-approved" or pack["groundOnly"] is not True or (pack["width"],pack["height"],pack["tilePx"],pack["chunkTiles"]) != (512,512,32,16):
        raise ValueError("ground contract mismatch")
    refs = {(c["cx"], c["cy"]): c for c in ref["chunks"]}
    records = {(c["cx"], c["cy"]): c for c in pack["chunks"]}
    keys = {(c["cx"], c["cy"]) for c in obs["chunks"]}
    if keys != set(refs) or keys != set(records) or len(records) != len(pack["chunks"]) or len(refs) != len(ref["chunks"]):
        raise ValueError("chunk coverage mismatch")
    results = []
    for cx, cy in sorted(keys):
        record = records[(cx, cy)]
        original = refs[(cx, cy)]
        name = f"{cx}_{cy}.png"
        if record["file"] != "ground-native/" + name or original["file"] != "reference/" + name or record["sourceSha256"] != original["sha256"]:
            raise ValueError("unexpected path or source hash")
        source = checked_image(root/original["file"], original["sha256"], (SIZE,SIZE))
        candidate = checked_image(root/record["file"], record["sha256"], (SIZE,SIZE))
        size = (root/record["file"]).stat().st_size
        if size != record["bytes"]:
            raise ValueError("byte count mismatch")
        metrics = compare(source,candidate)
        results.append({"cx":cx,"cy":cy,"bytes":size,**metrics,
                        "pass":metrics["pass"] and size <= MAX_BYTES})
    adjacent = sum((x+1,y) in keys for x,y in keys) + sum((x,y+1) in keys for x,y in keys)
    report = {"contract":"CH_TERRAIN_NATIVE_AUDIT_V1","status":"diagnostic-not-approved",
              "revision":pack["revision"],"seed":pack["seed"],"inputSha256":pack["inputSha256"],
              "chunks":results,"adjacentPairsInBatch":adjacent,
              "pass":all(c["pass"] for c in results),
              "limits":{"bytesPerChunk":MAX_BYTES,"meanChannelError":MAX_MEAN_CHANNEL_ERROR,"edgeChannelError":MAX_EDGE_CHANNEL_ERROR}}
    (root/"ground-native-audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CH_NATIVE_AUDIT "+json.dumps(report,separators=(",",":")))
    if not report["pass"]:
        raise ValueError("native ground transfer exceeds candidate limits")


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    main(p.parse_args().root)
