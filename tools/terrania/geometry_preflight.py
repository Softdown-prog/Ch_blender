"""Evaluate all canonical poses in a fresh Blender process; no Cycles render."""
import argparse
import json
import math
import runpy
import sys
import time
from pathlib import Path

import bpy
import kit
from bake_request import asset_names, read_recipe
from render_sheet import apply_canonical_stage
from geometry_contract import geometry_contract, frame_names, pose_plan, projected_bounds

SRC = Path("/src")
OUT = Path("/out")


def camera_points(scene):
    deps = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera
    if camera is None or camera.data.type != "ORTHO":
        raise ValueError("Expected orthographic camera")
    inverse = camera.matrix_world.normalized().inverted()
    for instance in deps.object_instances:
        # depsgraph yields ordinary and instanced evaluated objects. Include each
        # visible instance at its own world transform, not its source transform.
        obj = instance.object
        world = instance.matrix_world.copy()
        if instance.is_instance and instance.parent is not None and instance.parent.original.hide_render:
            continue
        if obj.hide_render or obj.original.hide_render or obj.type in {"EMPTY","LIGHT","CAMERA"}:
            continue
        if obj.type not in {"MESH","CURVE","SURFACE","FONT"}:
            raise ValueError(f"Unsupported visible geometry: {obj.name}")
        # The kit uses evaluated meshes and beveled curves. Refuse differing
        # modifier settings rather than claim a viewport-only estimate is exact.
        for modifier in obj.original.modifiers:
            if modifier.show_render != modifier.show_viewport:
                raise ValueError(f"Render/viewport modifier mismatch: {obj.name}")
            if modifier.type == "SUBSURF" and modifier.show_render and modifier.levels != modifier.render_levels:
                raise ValueError(f"Subdivision mismatch: {obj.name}")
        mesh = obj.to_mesh()
        if mesh is None:
            raise ValueError(f"Cannot evaluate geometry: {obj.name}")
        try:
            transform = inverse @ world
            for vertex in mesh.vertices:
                yield transform @ vertex.co
        finally:
            obj.to_mesh_clear()


def inspect_pose(scene, resolution):
    cam = scene.camera
    if cam is None or cam.data.type != "ORTHO":
        raise ValueError("Expected orthographic camera")
    corners = cam.data.view_frame(scene=scene)
    frame = (min(v.x for v in corners),max(v.x for v in corners),
             min(v.y for v in corners),max(v.y for v in corners))
    return projected_bounds(camera_points(scene),frame,resolution,
                            (cam.data.clip_start,cam.data.clip_end))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset",required=True)
    parser.add_argument("--layout-version",type=int,choices=(1,2),default=1)
    args = parser.parse_args()
    started = time.monotonic()
    asset = args.asset
    model, recipe_name = asset_names(asset)
    recipe = read_recipe(SRC/"recipes"/recipe_name,asset)
    resolution = recipe["render"]["resolution"]
    result = {"contract":geometry_contract(args.layout_version),"assetId":asset,"status":"error","poses":{},
              "promotion":"candidate-not-approved","resolution":resolution}
    if args.layout_version==2:
        result["layoutVersion"]=2
    current = "setup"

    def preflight_run(a,root,pose,frames=6):
        nonlocal current
        if a.mode != "all" or frames != 6 or a.res != resolution:
            raise ValueError("Canonical pose plan changed")
        scene = kit.sc
        scene.render.resolution_x = scene.render.resolution_y = resolution
        scene.render.resolution_percentage = 100
        for current,yaw,phase,wind in pose_plan(kit.VIEWS,args.layout_version):
            root.rotation_euler.z = yaw
            pose(phase,wind)
            bpy.context.view_layer.update()
            result["poses"][current] = inspect_pose(scene,resolution)

    try:
        if bpy.app.version != (5,3,0):
            raise ValueError("Unexpected Blender version")
        apply_canonical_stage()
        kit.run = preflight_run
        sys.argv = [str(SRC/model),"--",str(OUT),str(resolution),str(recipe["render"]["samples"]),"all"]
        runpy.run_path(str(SRC/model),run_name="__main__")
        if tuple(result["poses"]) != frame_names(args.layout_version):
            raise ValueError("Incomplete pose preflight")
        result.update(status="pass",minimumClearancePx=min(x["clearancePx"] for x in result["poses"].values()))
    except Exception as exc:
        result.update(code="CH_BAKE_GEOMETRY",failedPose=current,message=str(exc)[:240])
    result["seconds"] = round(time.monotonic()-started,3)
    (OUT/"geometry-preflight.json").write_text(json.dumps(result,indent=2)+"\n")
    compact = {k:v for k,v in result.items() if k!="poses"}
    compact["checkedPoses"] = len(result["poses"])
    print("CH_GEOMETRY_PREFLIGHT "+json.dumps(compact,separators=(",",":")),flush=True)
    return 0 if result["status"]=="pass" else 11


if __name__=="__main__":
    raise SystemExit(main())
