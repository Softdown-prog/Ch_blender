"""Candidato V2 isolado: preflight 32 poses -> prévia -> revisão humana -> folha.

O caminho V1, a fila histórica, os caches e o deploy permanecem independentes.
"""
import argparse
import json
import math
import runpy
import shutil
import sys
import time
from pathlib import Path

from bake_request import asset_names, read_recipe
from candidate_v2_contract import FRAMES, VIEWS, MAX_GAME_BYTES, digest, fingerprint, validate_plan, validate_approval

HERE = Path(__file__).resolve().parent


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--terrania-root', type=Path, required=True)
    parser.add_argument('--asset', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--stage', choices=('proxy', 'final'), required=True)
    parser.add_argument('--proxy', type=Path)
    parser.add_argument('--approval', type=Path)
    args = parser.parse_args()
    model, recipe_name = asset_names(args.asset)
    handoff = HERE/'handoffs'/args.asset
    recipe = read_recipe(handoff/recipe_name, args.asset)
    canonical = args.terrania_root.resolve()/'scripts/sprites3d'
    studio = json.loads((canonical/'studio/terrania_creature_studio_v1.json').read_text())
    validate_plan(studio)
    files = {f'canonical/{name}': canonical/name for name in ('kit.py', 'build_atlas.py', 'studio/terrania_creature_studio_v1.json')}
    files.update({f'handoff/{name}': handoff/name for name in (model, recipe_name)})
    files.update({f'ch/{name}': HERE/name for name in ('candidate_v2.py', 'candidate_v2_contract.py', 'runtime_contract.py', 'bake_request.py', 'geometry_contract.py', 'geometry_preflight.py', 'render_sheet.py', 'frame_cache.py', 'visual_audit.py')})
    hashes = {name:digest(path) for name,path in files.items()}
    source_fingerprint = fingerprint(hashes)
    if args.stage == 'final':
        if args.proxy is None or args.approval is None:
            raise ValueError('Final exige prévia e aprovação explícita')
        validate_approval(json.loads(args.approval.read_text()), json.loads((args.proxy/'report.json').read_text()),
                          args.proxy/'proxy.png', args.asset, source_fingerprint)
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    src = out/'source'
    (src/'studio').mkdir(parents=True)
    (src/'recipes').mkdir()
    for name in ('kit.py', 'build_atlas.py'):
        shutil.copy2(canonical/name, src/name)
    shutil.copy2(canonical/'studio/terrania_creature_studio_v1.json', src/'studio/terrania_creature_studio_v1.json')
    shutil.copy2(handoff/model, src/model)
    shutil.copy2(handoff/recipe_name, src/'recipes'/recipe_name)
    save(out/'inputs.json', hashes)
    sys.path.insert(0, str(src))
    import bpy
    import kit
    from PIL import Image
    from geometry_preflight import inspect_pose
    from render_sheet import apply_canonical_stage
    from runtime_contract import check
    from visual_audit import analyze
    if bpy.app.version != (5, 3, 0):
        raise ValueError('Blender 5.3.0 obrigatório')
    apply_canonical_stage()
    frames = out/'frames'
    frames.mkdir()
    geometry, evidence = {}, {}
    started = time.monotonic()

    def guarded_run(a, root, pose, frames_count=6):
        if a.mode != 'all' or frames_count != 6 or tuple(n for n,_ in kit.VIEWS) != VIEWS:
            raise ValueError('Plano de poses divergente')
        scene = kit.sc
        scene.render.resolution_x = scene.render.resolution_y = a.res
        scene.render.resolution_percentage = 100
        # Todas as poses são medidas antes de iniciar qualquer render.
        for view,yaw in kit.VIEWS:
            root.rotation_euler.z = yaw
            for i in range(8):
                phase, wind = (math.tau*i/6, 0.0) if i<6 else (0.0, .5 if i==6 else 1.0)
                pose(phase, wind)
                bpy.context.view_layer.update()
                name = f'{view}_{i}.png'
                try:
                    geometry[name] = inspect_pose(scene, a.res)
                except Exception as exc:
                    save(out/'geometry-preflight.json', {'contract':'CH_TERRANIA_GEOMETRY_PREFLIGHT_V2',
                         'status':'error', 'failedPose':name, 'message':str(exc), 'poses':geometry})
                    raise
        if tuple(geometry) != FRAMES:
            raise ValueError('Preflight V2 incompleto')
        save(out/'geometry-preflight.json', {'contract':'CH_TERRANIA_GEOMETRY_PREFLIGHT_V2', 'status':'pass', 'poses':geometry})
        print('CH_V2_PREFLIGHT '+json.dumps({'assetId':args.asset, 'poses':len(geometry), 'status':'pass'}), flush=True)
        scene.cycles.samples = 16 if args.stage == 'proxy' else a.samples
        for view,yaw in kit.VIEWS:
            root.rotation_euler.z = yaw
            for i in (range(1) if args.stage == 'proxy' else range(8)):
                phase, wind = (math.tau*i/6, 0.0) if i<6 else (0.0, .5 if i==6 else 1.0)
                pose(phase, wind)
                bpy.context.view_layer.update()
                name = f'{view}_{i}.png'
                scene.render.filepath = str(frames/name)
                bpy.ops.render.render(write_still=True)
                evidence[name] = {'sha256':digest(frames/name), 'yawDegrees':math.degrees(yaw), 'phase':phase, 'windup':wind}
                print('CH_V2_FRAME '+name, flush=True)

    kit.run = guarded_run
    sys.argv = [str(src/model), '--', str(frames), str(recipe['render']['resolution']), str(recipe['render']['samples']), 'all']
    runpy.run_path(str(src/model), run_name='__main__')
    report = {'contract':'CH_TERRANIA_PROXY_V2' if args.stage=='proxy' else 'CH_TERRANIA_CANDIDATE_SHEET_V2',
              'assetId':args.asset, 'layoutVersion':2, 'blender':bpy.app.version_string,
              'sourceFingerprint':source_fingerprint, 'frameEvidence':evidence,
              'geometrySha256':digest(out/'geometry-preflight.json'), 'promotion':'candidate-not-approved',
              'seconds':round(time.monotonic()-started, 3)}
    cell = recipe['registry']['cell']
    if args.stage == 'proxy':
        board = Image.new('RGBA', (4*cell, cell))
        for i,view in enumerate(VIEWS):
            with Image.open(frames/f'{view}_0.png') as image:
                board.paste(image.resize((cell,cell), Image.Resampling.LANCZOS), (i*cell,0))
        board.save(out/'proxy.png')
        report.update(status='review-required', proxySha256=digest(out/'proxy.png'))
    else:
        if tuple(evidence) != FRAMES:
            raise ValueError('Folha sem os 32 renders independentes')
        sheet = out/f'{args.asset}.png'
        sys.argv = [str(src/'build_atlas.py'), str(frames), str(sheet), str(cell)]
        runpy.run_path(str(src/'build_atlas.py'), run_name='__main__')
        if sheet.stat().st_size > MAX_GAME_BYTES:
            raise ValueError('PNG excede o limite atual do jogo; nenhuma redução automática de qualidade')
        report.update(status='pass', sheet=check(recipe,sheet,2))
        with Image.open(sheet) as image:
            distinct = {}
            for row,view in enumerate(VIEWS):
                cells = [image.crop((i*cell,row*cell,(i+1)*cell,(row+1)*cell)).tobytes() for i in range(8)]
                if len(set(cells[:6])) < 4 or len(set(cells[6:])) != 2 or cells[0] in cells[6:]:
                    raise ValueError(f'Caminhada/preparo sem variação suficiente: {view}')
                distinct[view] = len(set(cells))
            report['distinctCells'] = distinct
        save(out/'visual-audit.json', analyze(sheet,recipe,2))
        report['visualSha256'] = digest(out/'visual-audit.json')
        shutil.copy2(args.approval, out/'approval.json')
    save(out/'report.json', report)
    print('CH_V2_RESULT '+json.dumps({k:v for k,v in report.items() if k!='frameEvidence'}), flush=True)


if __name__ == '__main__':
    main()
