"""Blender-only smoke probe for the isolated Terrania studio. No production bake."""
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera import CameraSpec
from studio import configure_studio, fingerprint, load_studio
from material import create_material


def main():
    original = bpy.context.scene
    old_camera = original.camera
    old_world = original.world
    old_objects = tuple(original.objects)
    scene = bpy.data.scenes.new("TerraniaStudioProbe")
    config = load_studio()
    camera = configure_studio(scene, CameraSpec(96, 96, 48, 80), config)
    assert camera == scene.camera and camera.data.type == "ORTHO"
    assert scene.render.film_transparent and scene.render.image_settings.color_mode == "RGBA"
    assert scene.render.engine == "CYCLES" and scene.cycles.device == "CPU"
    assert scene.cycles.samples == config["render"]["samples"]
    assert not scene.cycles.use_denoising
    assert len(scene.objects) == 4
    for item in config["lights"]:
        obj = scene.objects.get("Terrania_" + item["name"])
        assert obj is not None and obj.type == "LIGHT"
        assert abs(obj.data.energy - item["energy"]) < 0.001
    for role, values in config["materials"].items():
        mat = create_material("TerraniaProbe_" + role, role, [0.35, 0.45, 0.55], config)
        shader = mat.node_tree.nodes.get("Principled BSDF")
        for prop, key in [("Roughness", "roughness"), ("Metallic", "metallic")]:
            assert abs(shader.inputs[prop].default_value - values[key]) < 0.001
    assert original.camera == old_camera and original.world == old_world
    assert tuple(original.objects) == old_objects
    assert scene["terrania.studioFingerprint"] == fingerprint(config)
    print(json.dumps({"contract": "CH_TERRANIA_STUDIO_PROBE_V1", "status": "pass",
                      "blenderVersion": bpy.app.version_string, "fingerprint": fingerprint(config),
                      "lights": len(config["lights"]), "materials": len(config["materials"])}, indent=2))


if __name__ == "__main__":
    main()
