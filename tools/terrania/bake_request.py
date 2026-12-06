"""One explicit, validated canonical Terrania bake request; no Blender required."""
import argparse
import json
import re
from pathlib import Path

from runtime_contract import validate_recipe

ROOT = Path(__file__).resolve().parent.parent.parent
CONTRACT = "CH_TERRANIA_BAKE_REQUEST_V1"
CONTRACT_V2 = "CH_TERRANIA_BAKE_REQUEST_V2"
PROFILE = "terrania"
KIT_REFS = frozenset({
    "fcf46d2efde4c8b6a37fc62d58a0019ae914f3d5",
    "b14bdcdd94a40a6081cc00de6802f7dfd9397ea0",
})
KIT_REFS_V2 = frozenset({
    "fdcaca5b5f9c49c500ce16ee97c6372c9382f993",
    "d9ac7155d9dff3166f495b3dc96e556127243d10",  # Terrania main: kit.py/build_atlas.py/estudio identicos aos do lote 3 do Centro (ADR 0241)
})  # reviewed four-view kit; candidate pilot only until measured
ASSET = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", re.ASCII)
JOB = re.compile(r"[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*", re.ASCII)


def safe_id(value, pattern):
    if not isinstance(value, str) or len(value) > 100 or not pattern.fullmatch(value):
        raise ValueError("Invalid asset/job identifier")
    return value


def file_under(root, path):
    root = root.resolve()
    p = root / path
    if not p.resolve().is_relative_to(root) or p.is_symlink() or not p.is_file():
        raise ValueError(f"Missing or unsafe input: {path}")
    return p


def asset_names(asset):
    safe_id(asset, ASSET)
    return asset.replace("-", "_") + ".py", asset + ".recipe.json"


def read_recipe(path, asset):
    model, _ = asset_names(asset)
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("assetId") != asset:
        raise ValueError("Recipe assetId differs from requested asset")
    region = data.get("region")
    if region not in {"north", "south", "east", "west", "center"}:
        raise ValueError("Invalid region")
    if data["model"]["script"] not in (f"scripts/sprites3d/{model}", f"scripts/sprites3d/{region}/{model}"):
        raise ValueError("Recipe model does not match asset")
    if data["model"]["facing"] != "-Y":
        raise ValueError("Noncanonical facing")
    if data["render"]["samples"] != 64:
        raise ValueError("Expected 64 samples for candidate full sheet")
    validate_recipe(data)
    return data


def request_layout(req):
    if not isinstance(req,dict) or set(req)!={"contract","profile","jobId","assetId","kitCommit"} or req["profile"]!=PROFILE:
        raise ValueError("Invalid canonical bake request contract")
    safe_id(req["jobId"],JOB)
    safe_id(req["assetId"],ASSET)
    if req["contract"]==CONTRACT:
        version,allowed=1,KIT_REFS
    elif req["contract"]==CONTRACT_V2:
        version,allowed=2,KIT_REFS_V2
    else:
        raise ValueError("Invalid canonical bake request contract")
    if not isinstance(req["kitCommit"],str) or req["kitCommit"] not in allowed:
        raise ValueError("Kit commit not homologated for requested layout")
    return version


def resolve_request(root, job_id):
    safe_id(job_id, JOB)
    path = file_under(root, f"tools/terrania/bake_jobs/{job_id}.job.json")
    req = json.loads(path.read_text(encoding="utf-8"))
    version = request_layout(req)
    if req["jobId"] != job_id:
        raise ValueError("Invalid canonical bake request contract")
    asset = safe_id(req["assetId"], ASSET)
    model, recipe = asset_names(asset)
    folder = f"tools/terrania/handoffs/{asset}"
    file_under(root, f"{folder}/{model}")
    read_recipe(file_under(root, f"{folder}/{recipe}"), asset)
    return {"job_id": job_id, "asset": asset, "model": model, "recipe": recipe,
            "handoff": folder, "kit_ref": req["kitCommit"], "layout_version": version, "frame_count": 8*(version+2)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job-id", required=True)
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    try:
        plan = resolve_request(ROOT, args.job_id)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "error", "code": "CH_BAKE_REQUEST_INVALID", "message": str(exc)}, separators=(",", ":")))
        return 11
    if args.github_output:
        with args.github_output.open("a", encoding="utf-8") as out:
            for key, value in plan.items():
                out.write(f"{key}={value}\n")
    print(json.dumps({"status": "ok", **plan}, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
