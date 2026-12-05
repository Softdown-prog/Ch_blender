"""Render one actual candidate frame using the pinned Terrania kit and validated image."""
import hashlib
import json
import resource
import runpy
import sys
import time
from pathlib import Path

import bpy
import kit
from PIL import Image

OUT = Path('/out')
START = time.monotonic()
if bpy.app.version != (5, 3, 0):
    raise RuntimeError('Unexpected Blender version')
original_stage = kit.stage


def bounded_stage(*args, **kwargs):
    result = original_stage(*args, **kwargs)
    scene = kit.sc
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.cycles.seed = 7
    # The kit's RNA enum inspection can select Standard even with AgX installed.
    # Set the canonical preset explicitly; Blender raises if it is unavailable.
    scene.view_settings.view_transform = kit.STUDIO['render']['viewTransform']
    if scene.view_settings.view_transform != 'AgX':
        raise RuntimeError('Canonical AgX not available')
    if not scene.cycles.use_denoising or scene.cycles.denoiser != 'OPENIMAGEDENOISE':
        raise RuntimeError('Canonical denoising not available')
    return result


kit.stage = bounded_stage
# Model uses recipe, materials, stage and run from the real Terrania kit.
sys.argv = ['/src/coral_crab.py', '--', '/out', '480', '32', 'test', '0', '0', '0']
runpy.run_path('/src/coral_crab.py', run_name='__main__')
path = OUT / 'test.png'
full = OUT / 'coral-crab-480.png'
path.rename(full)
small = OUT / 'coral-crab-160.png'
with Image.open(full) as image:
    if image.format != 'PNG' or image.mode != 'RGBA' or image.size != (480,480):
        raise ValueError('Expected real RGBA render')
    bounds = image.getchannel('A').getbbox()
    if not bounds or bounds[0] == 0 or bounds[1] == 0 or bounds[2] == 480 or bounds[3] == 480:
        raise ValueError('Empty or cropped frame')
    # Pillow RGBa is premultiplied; resize before conversion back to straight alpha.
    image.convert('RGBa').resize((160,160), Image.Resampling.LANCZOS).convert('RGBA').save(small)
with Image.open(small) as image:
    b = image.getchannel('A').getbbox()
    if not b or b[0] == 0 or b[1] == 0 or b[2] == 160 or b[3] == 160:
        raise ValueError('Empty or cropped downsized preview')
peak = Path('/sys/fs/cgroup/memory.peak')
report = {'contract':'CH_TERRANIA_REAL_PREVIEW_V1','status':'pass','assetId':'coral-crab',
          'blender':bpy.app.version_string,'view':'front','samples':32,'threads':2,
          'seconds':round(time.monotonic()-START,3),'processPeakRSSMiB':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
          'cgroupPeakBytes':int(peak.read_text()) if peak.is_file() else None,
          'bounds480':list(bounds),'bounds160':list(b),
          'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (full,small)},
          'promotion':'candidate-not-approved'}
(OUT / 'report.json').write_text(json.dumps(report,indent=2)+'\n')
print('CH_REAL_PREVIEW '+json.dumps(report,sort_keys=True),flush=True)
