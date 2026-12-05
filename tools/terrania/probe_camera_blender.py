"""Run in Blender 4.2.3: compare actual projection to the Terrania camera contract."""
import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camera import CameraSpec, configure_camera


def main():
    reports = []
    for w, h in [(96, 96), (128, 64), (64, 128)]:
        for elevation in [45, 60, 90]:
            scene = bpy.data.scenes.new("TerraniaCalibration")
            spec = CameraSpec(w, h, w // 2 - 3, h - 8, elevation=elevation)
            camera = configure_camera(scene, spec)
            scene.view_layers[0].update()
            errors = []
            for point in [(0,0,0), (1,0,0), (0,1,0), (0,0,1), (-.5,-.5,.5)]:
                p = world_to_camera_view(scene, camera, Vector(point))
                actual = (p.x*w, (1-p.y)*h)
                expected = spec.project(point)
                errors.extend(abs(a-b) for a,b in zip(actual, expected))
            max_error = max(errors)
            if max_error > 0.001:
                raise RuntimeError(f"Projection mismatch: {w}x{h}, {elevation}: {max_error}")
            if camera.data.type != "ORTHO" or not scene.render.film_transparent:
                raise RuntimeError("Invalid camera or alpha settings")
            reports.append({"size":[w,h],"elevation":elevation,"maxErrorPx":max_error})
            data = camera.data
            bpy.data.objects.remove(camera, do_unlink=True)
            bpy.data.cameras.remove(data)
            bpy.data.scenes.remove(scene)
    print(json.dumps({"contract":"CH_TERRANIA_CAMERA_PROBE_V1","status":"pass",
                      "blenderVersion":bpy.app.version_string,"cases":reports}, indent=2))


if __name__ == "__main__":
    main()
