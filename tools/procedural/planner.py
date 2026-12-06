"""Plan candidate 3D assets from observed, bounded procedural map data.

No script execution, Blender invocation, or publication occurs here.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

INPUT = "CH_PROCEDURAL_TILES_V1"
OUTPUT = "CH_PROCEDURAL_PLAN_V1"
MAX_BYTES = 4 * 1024 * 1024
MAX_CHUNKS = 16
SIZE = 16
EDGE = 15625
GROUNDS = {"grass", "forest", "path", "sand", "water"}


def build_plan(data):
    if not isinstance(data, dict) or data.get("contract") != INPUT:
        raise ValueError("unsupported tile contract")
    seed = data.get("seed")
    if type(seed) is not int or not -(2**31) <= seed < 2**31:
        raise ValueError("invalid seed")
    chunks = data.get("chunks")
    if not isinstance(chunks, list) or not 1 <= len(chunks) <= MAX_CHUNKS:
        raise ValueError("expected 1..16 chunks")
    source = data.get("source")
    if not isinstance(source, dict) or source.get("adapter") != "terrania-getTile-v1":
        raise ValueError("unsupported source adapter")
    revision = source.get("revision")
    if not isinstance(revision, str) or len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("expected source commit SHA")
    seen = set()
    inventory = Counter()
    sections = []
    for chunk in chunks:
        cx, cy = chunk["cx"], chunk["cy"]
        if type(cx) is not int or type(cy) is not int or (cx, cy) in seen:
            raise ValueError("invalid or duplicate chunk")
        if any(abs(v) > EDGE for v in (cx * SIZE, cy * SIZE, cx * SIZE + SIZE - 1, cy * SIZE + SIZE - 1)):
            raise ValueError("chunk outside map")
        seen.add((cx, cy))
        tiles = chunk["tiles"]
        if not isinstance(tiles, list) or len(tiles) != SIZE**2:
            raise ValueError("incomplete chunk")
        groups = {}
        for index, tile in enumerate(tiles):
            ground, biome = tile["ground"], tile["biome"]
            if ground not in GROUNDS or not isinstance(biome, str) or not 1 <= len(biome) <= 64 or not all(c.isascii() and (c.isalnum() or c in "-_") for c in biome):
                raise ValueError("invalid terrain")
            if any(type(tile.get(k)) is not bool for k in ("tree", "rock", "glacier")):
                raise ValueError("invalid feature flags")
            detail = tile.get("decoration")
            if type(detail) not in (int, float) or not math.isfinite(detail) or not 0 <= detail <= 1:
                raise ValueError("invalid decoration")
            roles = ["ground:" + ground]
            if tile["tree"]:
                roles.append("tree")
            if tile["glacier"]:
                roles.append("glacier")
            elif tile["rock"]:
                roles.append("rock")
            for role in roles:
                asset = biome + "/" + role
                inventory[asset] += 1
                groups.setdefault(asset, []).append([cx * SIZE + index % SIZE, cy * SIZE + index // SIZE, detail])
        sections.append({"cx": cx, "cy": cy, "instances": groups})
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return {"contract": OUTPUT, "status": "candidate-not-approved",
            "source": source, "seed": seed,
            "inputSha256": hashlib.sha256(canonical.encode()).hexdigest(),
            "coverage": {"chunks": len(seen), "tiles": len(seen) * SIZE**2, "completeWorld": False},
            "assets": [{"id": k, "instances": v} for k, v in sorted(inventory.items())],
            "chunks": sections,
            "unresolved": ["mesh geometry", "materials", "height", "structures", "artistic review"],
            "nextStage": "source-visual-reference-and-3d-proxy"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    args = parser.parse_args()
    with args.observations.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        parser.error("observation byte budget exceeded")
    try:
        print(json.dumps(build_plan(json.loads(raw)), separators=(",", ":"), allow_nan=False))
    except (ValueError, TypeError, KeyError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
