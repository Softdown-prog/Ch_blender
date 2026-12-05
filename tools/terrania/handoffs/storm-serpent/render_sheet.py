"""Candidate 24-frame sheet: reuse the canonical model, studio and packer."""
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
from runtime_contract import check

ASSET = 'storm-serpent'
OUT = Path('/out')
FRAMES = OUT / 'frames'
FRAMES.mkdir()
START = time.monotonic()
RECIPE = json.loads(Path(f'/src/recipes/{ASSET}.recipe.json').read_text())
CELL = RECIPE['registry']['cell']
RES = RECIPE['render']['resolution']
SAMPLES = RECIPE['render']['samples']
if bpy.app.version != (5, 3, 0):
    raise RuntimeError('Unexpected Blender version')
if RECIPE['assetId'] != ASSET or SAMPLES != 64 or RES != CELL * 3:
    raise ValueError('Expected full quality recipe')
original_stage = kit.stage


def bounded_stage(*args, **kwargs):
    result = original_stage(*args, **kwargs)
    scene = kit.sc
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.cycles.seed = kit.STUDIO['render']['randomSeed']
    scene.view_settings.view_transform = kit.STUDIO['render']['viewTransform']
    if scene.view_settings.view_transform != 'AgX' or not scene.cycles.use_denoising or scene.cycles.denoiser != 'OPENIMAGEDENOISE':
        raise RuntimeError('Canonical color/denoiser not available')
    return result


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    kit.stage = bounded_stage
    sys.argv = [f'/src/{ASSET.replace(chr(45), chr(95))}.py', '--', str(FRAMES), str(RES), str(SAMPLES), 'all']
    runpy.run_path('/src/coral_crab.py', run_name='__main__')
    views = ('front', 'back', 'side')
    expected = {f'{view}_{i}.png' for view in views for i in range(8)}
    if {p.name for p in FRAMES.iterdir()} != expected:
        raise ValueError('Expected exactly 24 canonical frames')
    bounds = {}
    hashes = {}
    for name in sorted(expected):
        path = FRAMES / name
        with Image.open(path) as im:
            if im.format != 'PNG' or im.mode != 'RGBA' or im.size != (RES, RES):
                raise ValueError(f'Invalid frame {name}')
            box = im.getchannel('A').getbbox()
            if not box or min(box[:2]) < 2 or max(box[2:]) > RES - 2:
                raise ValueError(f'Cropped or empty frame {name}')
            bounds[name] = list(box)
        hashes[name] = digest(path)
    sheet = OUT / f'{ASSET}.png'
    # Call the same packer, including its alpha-aware reduction, used by Terrania.
    sys.argv = ['/src/build_atlas.py', str(FRAMES), str(sheet), str(CELL)]
    runpy.run_path('/src/build_atlas.py', run_name='__main__')
    validated = check(RECIPE, sheet)
    distinct = {}
    with Image.open(sheet) as image:
        for row, view in enumerate(views):
            cells = [image.crop((i*CELL, row*CELL, (i+1)*CELL, (row+1)*CELL)).tobytes() for i in range(8)]
            distinct[view] = len(set(cells))
            if len(set(cells[:6])) < 4 or len(set(cells[6:])) != 2 or cells[0] in cells[6:]:
                raise ValueError(f'Insufficient motion/windup variation: {view}')
    peak = Path('/sys/fs/cgroup/memory.peak')
    report = {'contract':'CH_TERRANIA_CANDIDATE_SHEET_V1','status':'pass','assetId':ASSET,
              'blender':bpy.app.version_string,'samples':SAMPLES,'threads':2,
              'frameResolution':[RES,RES],'sheet':validated,'registryCandidate':RECIPE['registry'],
              'rows':list(views),'walkFrames':6,'windupFrames':2,'distinctCells':distinct,
              'frameSha256':hashes,'frameBounds':bounds,
              'seconds':round(time.monotonic()-START,3),
              'processPeakRSSMiB':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
              'cgroupPeakBytes':int(peak.read_text()) if peak.is_file() else None,
              'promotion':'candidate-not-approved'}
    (OUT / 'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('CH_CANDIDATE_SHEET '+json.dumps(report,sort_keys=True),flush=True)


if __name__ == '__main__':
    main()
