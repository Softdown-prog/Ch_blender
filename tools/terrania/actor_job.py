"""Blender entrypoint for candidate actor jobs. Final bakes are intentionally disabled."""
import argparse
import hashlib
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from queue_contract import BUILDERS, validate_recipe
from studio import configure_studio, load_studio, fingerprint
from blender_gate import preflight


def main():
    import bpy
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--stage", required=True, choices=("preflight", "proxy"))
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    recipe = json.loads(args.recipe.read_text(encoding="utf-8"))
    spec = validate_recipe(recipe)
    args.output.mkdir(parents=True, exist_ok=True)
    config = load_studio()
    scene = bpy.data.scenes.new("TerraniaActorJob")
    configure_studio(scene, spec, config)
    root = importlib.import_module(BUILDERS[recipe["builder"]]).build(scene, config)
    report = preflight(scene, root, spec, recipe["frames"], required_roles=recipe["requiredRoles"], grounded=recipe["grounded"])
    report.update(assetId=recipe["assetId"], studioFingerprint=fingerprint(config))
    (args.output / "preflight_report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    if report["status"] != "pass":
        raise RuntimeError(report)
    if args.stage == "proxy":
        scene.frame_set(recipe["frames"][0])
        root.rotation_euler = (0,0,0)
        scene.cycles.samples = min(8, config["render"]["samples"])
        path = args.output / "proxy_south.png"
        scene.render.filepath = str(path.resolve())
        bpy.ops.render.render(write_still=True, scene=scene.name)
        proxy = {"contract":"CH_TERRANIA_PROXY_V1", "status":"ok", "assetId":recipe["assetId"],
                 "direction":"south", "frame":recipe["frames"][0], "size":[spec.width,spec.height],
                 "studioFingerprint":fingerprint(config), "samples":scene.cycles.samples,
                 "sha256":hashlib.sha256(path.read_bytes()).hexdigest(), "promotion":"candidate-not-approved"}
        (args.output / "proxy_report.json").write_text(json.dumps(proxy, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
