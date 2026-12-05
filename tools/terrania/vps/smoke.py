"""Render one synthetic CPU fixture; not a Terrania production asset."""
import hashlib
import json
import math
import resource
import time
from pathlib import Path


def main():
    start = time.monotonic()
    import bpy
    from PIL import Image
    from mathutils import Vector
    if bpy.app.version != (5, 3, 0):
        raise RuntimeError(f'Unexpected Blender: {bpy.app.version_string}')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 8
    scene.cycles.seed = 7
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.render.resolution_x = scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0, .6))
    bpy.context.object.scale = (.9, .65, .6)
    bpy.ops.object.camera_add(location=(0, -8, 4.8))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0,0,.6))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 3
    scene.camera = camera
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(52),0,math.radians(-38)))
    bpy.context.object.data.energy = 3.2
    output = Path('/tmp/ch-probe.png')
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    with Image.open(output) as image:
        if image.mode != 'RGBA' or image.size != (480,480):
            raise RuntimeError('Invalid PNG mode/size')
        bounds = image.getchannel('A').getbbox()
        if not bounds or bounds[0] == 0 or bounds[1] == 0 or bounds[2] == 480 or bounds[3] == 480:
            raise RuntimeError('Empty or cropped fixture')
    peak = Path('/sys/fs/cgroup/memory.peak')
    result = {'contract':'CH_TERRANIA_VPS_SMOKE_V1','status':'pass','blender':bpy.app.version_string,
              'device':'CPU','denoiser':'OPENIMAGEDENOISE','threads':2,'samples':8,'resolution':[480,480],
              'seconds':round(time.monotonic()-start,3),'processPeakRSSMiB':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
              'cgroupPeakBytes':int(peak.read_text().strip()) if peak.is_file() else None,
              'pngSha256':hashlib.sha256(output.read_bytes()).hexdigest(),'promotion':'candidate-not-approved'}
    print('CH_SMOKE_RESULT '+json.dumps(result,sort_keys=True),flush=True)


if __name__ == '__main__':
    main()
