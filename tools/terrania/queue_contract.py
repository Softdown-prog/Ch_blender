"""CH worker contract for Terrania candidate preflight/proxy jobs."""
import json
import re
from pathlib import Path

from camera import CameraSpec

OPERATION = "terrania_actor"
RECIPE_CONTRACT = "CH_TERRANIA_ACTOR_RECIPE_V1"
BUILDERS = {"calibration-fixture": "calibration_fixture"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_recipe(recipe):
    require(isinstance(recipe, dict) and set(recipe) == {"contract", "assetId", "builder", "canvas", "frames", "requiredRoles", "grounded"}, "Invalid recipe fields")
    require(recipe["contract"] == RECIPE_CONTRACT, "Invalid recipe contract")
    require(isinstance(recipe["assetId"], str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", recipe["assetId"]), "Invalid asset ID")
    require(isinstance(recipe["builder"], str) and recipe["builder"] in BUILDERS, "Unregistered actor builder")
    canvas = recipe["canvas"]
    require(isinstance(canvas, dict) and set(canvas) == {"width", "height", "pivot_x", "pivot_y"}, "Invalid canvas fields")
    spec = CameraSpec(**canvas)
    require(max(spec.width, spec.height) <= 512, "Actor frame exceeds 512 px")
    frames = recipe["frames"]
    require(isinstance(frames, list) and 1 <= len(frames) <= 32 and all(type(f) is int and 1 <= f <= 10000 for f in frames) and frames == sorted(set(frames)), "Invalid frame sequence")
    require(spec.width * len(frames) <= 2048 and spec.height * 8 <= 2048, "Actor atlas exceeds 2048 px")
    roles = recipe["requiredRoles"]
    require(isinstance(roles, list) and bool(roles) and all(isinstance(r, str) and r for r in roles), "Missing required roles")
    require(len(roles) == len(set(roles)), "Duplicate required role")
    require(type(recipe["grounded"]) is bool, "Invalid grounded flag")
    return spec


def resolve_job(job, root):
    """Validate before Blender startup. No arbitrary script or command arguments."""
    require(set(job) == {"contract", "jobId", "operation", "qualityStage", "recipe", "outputDir"}, "Unexpected Terrania job fields")
    require(job["contract"] == "CH_BLENDER_AGENT_JOB_V1" and job["operation"] == OPERATION, "Wrong job contract")
    require(isinstance(job["jobId"], str) and re.fullmatch(r"terrania\.[a-z0-9][a-z0-9.-]{0,99}", job["jobId"]), "Invalid Terrania job ID")
    require(job["qualityStage"] in ("preflight", "proxy"), "Only preflight/proxy enabled; final requires validated approval pipeline")
    root = Path(root).resolve()
    prefix = root / "tools/terrania/recipes"
    name = job["recipe"]
    require(isinstance(name, str) and re.fullmatch(r"tools/terrania/recipes/[a-z0-9-]+\.json", name), "Invalid recipe path")
    recipe_path = (root / name).resolve()
    require(recipe_path.parent == prefix and recipe_path.is_file(), "Missing or external recipe")
    expected = "out/ch_blender_agent/" + job["jobId"]
    require(job["outputDir"] == expected, "Output must match job ID")
    output = (root / expected).resolve()
    require(output == root / expected and not output.is_file(), "Unsafe output path")
    recipe = json.loads(recipe_path.read_text(encoding="utf-8"))
    validate_recipe(recipe)
    return recipe_path, output, recipe
