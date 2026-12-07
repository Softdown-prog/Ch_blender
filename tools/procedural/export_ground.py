"""Native, ground-only Blender chunk candidates. Not a production approval."""
import json
from pathlib import Path

import bpy
from planner import build_plan
from render_proxy import ground, digest

ROOT = Path("/out")
SIZE = 512


def main():
    if tuple(bpy.app.version) != (5, 3, 0):
        raise RuntimeError("unexpected Blender version")
    obs, plan, ref = (json.loads((ROOT / n).read_text()) for n in
                      ("observations.json", "plan.json", "reference.json"))
    if build_plan(obs) != plan or ref["revision"] != plan["source"]["revision"] or ref["seed"] != plan["seed"]:
        raise ValueError("source provenance mismatch")
    keys = {(c["cx"], c["cy"]) for c in obs["chunks"]}
    refs = {(c["cx"], c["cy"]): c for c in ref["chunks"]}
    if set(refs) != keys or len(refs) != len(ref["chunks"]):
        raise ValueError("reference coverage mismatch")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    scene.cycles.pixel_filter_type = "BOX"
    scene.cycles.use_denoising = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x = SIZE
    scene.render.resolution_y = SIZE
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = False
    bpy.ops.object.camera_add(location=(8, -8, 32))
    camera = bpy.context.object
    camera.rotation_euler = (0, 0, 0)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 16
    scene.camera = camera
    output = ROOT / "ground-native"
    output.mkdir(exist_ok=False)
    records = []
    for c in obs["chunks"]:
        cx, cy = c["cx"], c["cy"]
        name = f"{cx}_{cy}.png"
        source = ROOT / "reference" / name
        record = refs[(cx, cy)]
        if record["file"] != "reference/" + name or digest(source) != record["sha256"]:
            raise ValueError("reference hash mismatch")
        image = bpy.data.images.load(str(source), check_existing=False)
        if tuple(image.size) != (SIZE, SIZE):
            raise ValueError("reference dimensions mismatch")
        obj = ground(cx, cy, 0, 0, image)
        mesh, mat = obj.data, obj.data.materials[0]
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                node.interpolation = "Closest"
                node.extension = "EXTEND"
        path = output / name
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        if not path.is_file() or not path.stat().st_size:
            raise RuntimeError("missing native render")
        records.append({"cx": cx, "cy": cy, "file": "ground-native/" + name,
                        "sha256": digest(path), "bytes": path.stat().st_size,
                        "sourceSha256": record["sha256"]})
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        bpy.data.materials.remove(mat)
        bpy.data.images.remove(image)
    manifest = {"contract": "CH_TERRAIN_GROUND_CANDIDATE_V1",
                "status": "candidate-not-approved",
                "revision": ref["revision"], "seed": ref["seed"],
                "inputSha256": plan["inputSha256"], "tilePx": 32,
                "chunkTiles": 16, "width": SIZE, "height": SIZE,
                "groundOnly": True, "blender": bpy.app.version_string,
                "method": "flat mesh with original painter texture; no independent terrain relief",
                "chunks": records}
    (ROOT / "ground-candidate.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("CH_NATIVE_GROUND " + json.dumps(manifest, separators=(",", ":")))


if __name__ == "__main__":
    main()
