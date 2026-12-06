"""Bounded, read-only adapters to existing CH Blender contracts.

The checkout and its imported Python modules must be trusted by the operator.
Tool arguments never select a script, shell command, URL or arbitrary path.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/ch_blender"))
sys.path.insert(0, str(ROOT / "tools/terrania"))

from agent_capabilities import capabilities
from bake_request import CONTRACT, CONTRACT_V2, JOB, asset_names, read_recipe, resolve_request, safe_id
from runtime_contract import sheet_layout
from material_library import FIELDS, catalog, describe, hex_to_linear
from visual_audit import analyze, summary

MAX_JSON = 128 * 1024
MAX_RESPONSE = 4096


def compact(value):
    result = json.dumps(value, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    if len(result.encode("utf-8")) > MAX_RESPONSE:
        raise ValueError("Response exceeds compact tool budget")
    return result


def bounded_file(root, relative, limit):
    root = root.resolve()
    path = root / relative
    if not path.is_relative_to(root) or not path.resolve().is_relative_to(root):
        raise ValueError("Input outside allowed workspace")
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise ValueError("Symlink input forbidden")
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError("Missing or oversized input")
    return path


def profile_info(profile=None):
    return capabilities(ROOT, profile)


def material_list(kind=None):
    if kind is not None and kind not in FIELDS:
        raise ValueError("Unknown material kind")
    return {"contract":"CH_TERRANIA_MATERIAL_QUERY_V1", "status":"ok",
            "materials":[x for x in catalog()["entries"] if kind is None or x["kind"] == kind]}


def material_info(material_id):
    return {"contract":"CH_TERRANIA_MATERIAL_QUERY_V1","status":"ok","material":describe(material_id)}


def color_info(value):
    return {"contract":"CH_TERRANIA_MATERIAL_QUERY_V1","status":"ok",
            "inputSRGB":value,"sceneLinearRGB":hex_to_linear(value),
            "note":"Encoding conversion only; not inverse AgX"}


def recipe_info(asset_id, root=ROOT):
    model, name = asset_names(asset_id)
    folder = f"tools/terrania/handoffs/{asset_id}"
    path = bounded_file(root,f"{folder}/{name}",MAX_JSON)
    recipe = read_recipe(path,asset_id)
    bounded_file(root,f"{folder}/{model}",1024*1024)
    return {"contract":"CH_MCP_RECIPE_CHECK_V1","status":"ok","assetId":asset_id,
            "recipeSha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "registry":recipe["registry"],"stage":recipe["stage"],"render":recipe["render"],
            "scope":"recipe routing and structural contract only; no geometry or artistic approval"}


def request_info(job_id, root=ROOT):
    safe_id(job_id,JOB)
    bounded_file(root,f"tools/terrania/bake_jobs/{job_id}.job.json",MAX_JSON)
    # Reuse the production request validator. The checkout is trusted.
    plan = resolve_request(root,job_id)
    recipe_info(plan["asset"],root)
    return {"contract":CONTRACT_V2 if plan["layout_version"] == 2 else CONTRACT,
            "status":"ok","plan":plan,
            "scope":"validated request; not submitted or executed"}


def sprite_info(job_id, expected_sha256, root=ROOT):
    if not isinstance(expected_sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",expected_sha256):
        raise ValueError("Expected trusted lowercase SHA256")
    plan = request_info(job_id,root)["plan"]
    asset = plan["asset"]
    version = plan["layout_version"]
    views, budget = sheet_layout(version)
    png = bounded_file(root,f"out/ch_blender_mcp/{job_id}/{asset}.png",budget)
    path = bounded_file(root,f"{plan['handoff']}/{plan['recipe']}",MAX_JSON)
    if hashlib.sha256(png.read_bytes()).hexdigest() != expected_sha256:
        raise ValueError("Source PNG SHA256 mismatch")
    recipe = read_recipe(path,asset)
    result = analyze(png,recipe,version)
    if result["sheet"]["sha256"] != expected_sha256:
        raise ValueError("PNG changed during audit")
    return {**summary(result),"recipeSha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "layoutVersion":version,"rows":len(views),"poses":result["sheet"]["poses"],
            "bytes":result["sheet"]["bytes"],"maxBytes":budget,
            "budgetStatus":"provisional" if version == 2 else "legacy",
            "promotion":"candidate-not-approved",
            "scope":"local PNG measured against current checkout recipe; not provenance or runtime approval"}
