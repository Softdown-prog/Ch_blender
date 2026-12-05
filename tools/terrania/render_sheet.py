"""Candidate 24-frame sheet: reuse the canonical model, studio and packer."""
import argparse
import hashlib
import math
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
from bake_request import asset_names, read_recipe
from frame_cache import Checkpoint, NAMES
from visual_audit import analyze, summary as visual_summary

SRC = Path('/src')
OUT = Path('/out')


def apply_canonical_stage():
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

    kit.stage = bounded_stage


def install_checkpoint_loop(checkpoint):
    # Keep the exact canonical pose order and view-layer updates, even for cached frames.
    # Only skip the expensive render call for verified cached pixels.
    if tuple(name for name, _ in kit.VIEWS) != ("front", "back", "side"):
        raise ValueError("Canonical views changed")

    def run(a, root, pose, frames=6):
        if a.mode != "all" or frames != 6 or a.res != checkpoint.resolution:
            raise ValueError("Unexpected canonical frame plan")
        scene = kit.sc
        scene.cycles.samples = a.samples
        scene.render.resolution_x = scene.render.resolution_y = a.res
        for name, yaw in kit.VIEWS:
            root.rotation_euler.z = yaw
            for f in range(frames + 2):
                if f < frames:
                    pose(2 * math.pi * f / frames, 0.0)
                else:
                    pose(0.0, .5 if f == frames else 1.0)
                bpy.context.view_layer.update()
                filename = f"{name}_{f}.png"
                scene.render.filepath = str(checkpoint.output / "frames" / filename)
                if not checkpoint.restore(filename):
                    bpy.ops.render.render(write_still=True)
                    checkpoint.record(filename)
                    checkpoint.rendered += 1

    kit.run = run


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset', required=True)
    parser.add_argument('--fingerprint', required=True)
    args = parser.parse_args()
    asset = args.asset
    model_name, recipe_name = asset_names(asset)
    model = SRC / model_name
    recipe = read_recipe(SRC / 'recipes' / recipe_name, asset)
    cell = recipe['registry']['cell']
    res, samples = recipe['render']['resolution'], recipe['render']['samples']
    if bpy.app.version != (5, 3, 0):
        raise RuntimeError('Unexpected Blender version')
    if not model.is_file():
        raise ValueError('Model missing')
    geometry = json.loads((OUT/'geometry-preflight.json').read_text())
    if geometry.get('status') != 'pass' or geometry.get('assetId') != asset or set(geometry.get('poses', {})) != set(NAMES):
        raise ValueError('Missing successful geometry preflight')
    frames = OUT / 'frames'
    frames.mkdir()
    started = time.monotonic()
    apply_canonical_stage()
    checkpoint = Checkpoint(OUT, Path('/cache'), args.fingerprint, res)
    install_checkpoint_loop(checkpoint)
    sys.argv = [str(model), '--', str(frames), str(res), str(samples), 'all']
    runpy.run_path(str(model), run_name='__main__')
    views = ('front', 'back', 'side')
    expected = set(NAMES)
    if set(checkpoint.hashes) != expected or checkpoint.reused + checkpoint.rendered != 24:
        raise ValueError('Incomplete checkpoint evidence')
    if {p.name for p in frames.iterdir()} != expected:
        raise ValueError('Expected exactly 24 canonical frames')
    bounds = {}
    hashes = {}
    for name in sorted(expected):
        path = frames / name
        with Image.open(path) as im:
            if im.format != 'PNG' or im.mode != 'RGBA' or im.size != (res, res):
                raise ValueError(f'Invalid frame {name}')
            box = im.getchannel('A').getbbox()
            if not box or min(box[:2]) < 2 or max(box[2:]) > res - 2:
                raise ValueError(f'Cropped or empty frame {name}')
            bounds[name] = list(box)
        hashes[name] = digest(path)
    sheet = OUT / f'{asset}.png'
    # Call the same packer, including its alpha-aware reduction, used by Terrania.
    sys.argv = ['/src/build_atlas.py', str(frames), str(sheet), str(cell)]
    runpy.run_path('/src/build_atlas.py', run_name='__main__')
    validated = check(recipe, sheet)
    distinct = {}
    with Image.open(sheet) as image:
        for row, view in enumerate(views):
            cells = [image.crop((i*cell, row*cell, (i+1)*cell, (row+1)*cell)).tobytes() for i in range(8)]
            distinct[view] = len(set(cells))
            if len(set(cells[:6])) < 4 or len(set(cells[6:])) != 2 or cells[0] in cells[6:]:
                raise ValueError(f'Insufficient motion/windup variation: {view}')
    audit = analyze(sheet, recipe)
    (OUT/'visual-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('CH_VISUAL_AUDIT '+json.dumps(visual_summary(audit),separators=(',', ':')),flush=True)
    peak = Path('/sys/fs/cgroup/memory.peak')
    report = {'contract':'CH_TERRANIA_CANDIDATE_SHEET_V1','status':'pass','assetId':asset,
              'blender':bpy.app.version_string,'samples':samples,'threads':2,
              'frameResolution':[res,res],'sheet':validated,'registryCandidate':recipe['registry'],
              'rows':list(views),'walkFrames':6,'windupFrames':2,'distinctCells':distinct,
              'frameSha256':hashes,'frameBounds':bounds,
              'seconds':round(time.monotonic()-started,3),
              'processPeakRSSMiB':round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,2),
              'cgroupPeakBytes':int(peak.read_text()) if peak.is_file() else None,
              'promotion':'candidate-not-approved', 'reviewEvidence':{'geometrySha256':digest(OUT/'geometry-preflight.json'), 'visualSha256':digest(OUT/'visual-audit.json')}, 'cache':{'fingerprint':args.fingerprint, 'reused':checkpoint.reused, 'rendered':checkpoint.rendered}}
    (OUT / 'report.json').write_text(json.dumps(report,indent=2)+'\n')
    summary = {k: v for k, v in report.items() if k not in ('frameSha256', 'frameBounds')}
    print('CH_CANDIDATE_SHEET '+json.dumps(summary,sort_keys=True,separators=(',', ':')),flush=True)


if __name__ == '__main__':
    main()
