"""Exporta renders V2 aprovados sem reexecutar ou alterar o modelo.

Recupera explicitamente o caso em que os 32 renders terminaram e apenas o PNG
bruto excedeu o orçamento. Mantém esse resultado original no relatório; aplica
a paleta canônica documentada e compressão PNG sem perda adicional de pixels.
"""
import argparse
import hashlib
import json
import math
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from candidate_v2_contract import FRAMES, VIEWS, MAX_GAME_BYTES, digest, fingerprint, validate_approval, validate_plan
from runtime_contract import check
from visual_audit import analyze

HERE = Path(__file__).resolve().parent


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def validate_frames(frames, log, geometry, resolution):
    if tuple(line.removeprefix('CH_V2_FRAME ') for line in log.splitlines() if line.startswith('CH_V2_FRAME ')) != FRAMES:
        raise ValueError('Log sem os 32 renders independentes na ordem aprovada')
    if geometry.get('status') != 'pass' or set(geometry.get('poses', {})) != set(FRAMES):
        raise ValueError('Preflight geométrico incompleto')
    if {p.name for p in frames.glob('*.png')} != set(FRAMES):
        raise ValueError('Quadros ausentes ou excedentes')
    evidence = {}
    for row, view in enumerate(VIEWS):
        for i in range(8):
            name = f'{view}_{i}.png'
            with Image.open(frames/name) as image:
                if image.mode != 'RGBA' or image.size != (resolution, resolution) or not image.getchannel('A').getbbox():
                    raise ValueError(f'Quadro inválido: {name}')
            evidence[name] = {'sha256':digest(frames/name), 'yawDegrees':(0,180,90,-90)[row],
                              'phase':math.tau*i/6 if i<6 else 0, 'windup':0 if i<6 else .5 if i==6 else 1}
    return evidence


def remove_resampling_ringing(image, frames, cell):
    """Descarta só o halo <=8/255 fora do alpha original + 1 pixel de margem.

    Lanczos tem suporte de três pixels e pode criar um lóbulo isolado na borda
    de uma célula mesmo quando o render tem folga. Nunca corta corpo ou padding
    arbitrário; pixels mais opacos fora desse limite exigem corrigir o render.
    """
    removed = 0
    for row,view in enumerate(VIEWS):
        for col in range(8):
            with Image.open(frames/f'{view}_{col}.png') as source:
                bounds = source.getchannel('A').getbbox()
                ratio = source.width/cell
            left,top = math.floor(bounds[0]/ratio)-1, math.floor(bounds[1]/ratio)-1
            right,bottom = math.ceil(bounds[2]/ratio)+1, math.ceil(bounds[3]/ratio)+1
            pixels = image.load()
            for y in range(cell):
                for x in range(cell):
                    if left <= x < right and top <= y < bottom:
                        continue
                    px,py = col*cell+x,row*cell+y
                    if pixels[px,py][3] > 8:
                        raise ValueError('Pixel visível fora do alpha original; requer corrigir o render')
                    if pixels[px,py] != (0,0,0,0):
                        pixels[px,py] = (0,0,0,0)
                        removed += 1
    return removed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Diretório final do artefato original')
    parser.add_argument('--proxy', type=Path, required=True)
    parser.add_argument('--approval', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--oxipng', type=Path, required=True)
    parser.add_argument('--render-run', required=True)
    args = parser.parse_args()
    src, out = args.input/'source', args.output
    recipe_paths = list((src/'recipes').glob('*.recipe.json'))
    if len(recipe_paths) != 1:
        raise ValueError('Uma receita por exportação')
    recipe = json.loads(recipe_paths[0].read_text(encoding='utf8'))
    asset = recipe['assetId']
    inputs = json.loads((args.input/'inputs.json').read_text())
    # Confere o snapshot canônico e a versão aprovada de todo o executor CH.
    for key, expected in inputs.items():
        group, name = key.split('/', 1)
        path = src/name if group=='canonical' else HERE/name if group=='ch' else (recipe_paths[0] if name.endswith('.json') else src/name)
        actual = hashlib.sha256(path.read_text(encoding='utf8').encode('utf8')).hexdigest() if group=='ch' else digest(path)
        if actual != expected:
            raise ValueError(f'Fonte alterada desde o aceite: {key}')
    source_fingerprint = fingerprint(inputs)
    approval = json.loads(args.approval.read_text(encoding='utf8'))
    validate_approval(approval, json.loads((args.proxy/'report.json').read_text()), args.proxy/'proxy.png', asset, source_fingerprint)
    studio = json.loads((src/'studio/terrania_creature_studio_v1.json').read_text())
    validate_plan(studio)
    if recipe['render']['samples'] != 64:
        raise ValueError('Exportação exige as 64 amostras aprovadas')
    log = (args.input.parent/'render.log').read_text(encoding='utf8')
    original_report = args.input/'report.json'
    if original_report.exists():
        if json.loads(original_report.read_text()).get('status') != 'pass':
            raise ValueError('Relatório original reprovado')
        original_status = 'pass'
    elif log.rstrip().splitlines()[-1] == 'ValueError: PNG excede o limite atual do jogo; nenhuma redução automática de qualidade':
        original_status = 'failed-raw-png-budget-after-32-renders'
    else:
        raise ValueError('Falha original diferente do orçamento; não recuperar automaticamente')
    geometry_path = args.input/'geometry-preflight.json'
    evidence = validate_frames(args.input/'frames', log, json.loads(geometry_path.read_text()), recipe['render']['resolution'])
    out.mkdir(parents=True, exist_ok=False)
    sheet = out/f'{asset}.png'
    raw = args.input/f'{asset}.png'
    with tempfile.TemporaryDirectory() as temp:
        packed = Path(temp)/'palette.png'
        sys.argv = [str(src/'build_atlas.py'), str(args.input/'frames'), str(packed), str(recipe['registry']['cell']), 'palette']
        runpy.run_path(str(src/'build_atlas.py'), run_name='__main__')
        with Image.open(packed) as image:
            removed = remove_resampling_ringing(image,args.input/'frames',recipe['registry']['cell'])
            image.save(packed,optimize=True)
        subprocess.run([str(args.oxipng.resolve()), '-o', '2', '-z', '--fast', '--zi', '5', '--nb', '--nc', '--np', '--out', str(sheet.resolve()), str(packed)], check=True)
        with Image.open(packed) as before, Image.open(sheet) as after:
            if before.mode != after.mode or before.tobytes() != after.tobytes():
                raise ValueError('Otimizador alterou pixels ou modo RGBA')
    if sheet.stat().st_size > MAX_GAME_BYTES:
        raise ValueError('Exportação ainda excede 250000 bytes')
    report = {'contract':'CH_TERRANIA_EXPORTED_SHEET_V2', 'status':'pass', 'assetId':asset,
              'layoutVersion':2, 'blender':'5.3.0', 'samples':64, 'sourceFingerprint':source_fingerprint,
              'inputs':inputs, 'approval':approval, 'frameEvidence':evidence,
              'frameEvidenceOrigin':'hashes dos arquivos; poses reconstruídas do executor aprovado e log completo',
              'geometrySha256':digest(geometry_path), 'sheet':check(recipe,sheet,2),
              'renderRun':args.render_run, 'originalResult':original_status,
              'originalSheetSha256':digest(raw), 'originalBytes':raw.stat().st_size,
              'packing':{'palette':'canonical FASTOCTREE 256, sem dithering', 'optimizer':'oxipng 10.2.1 -o 2 -z --fast --zi 5 --nb --nc --np', 'pixelIdenticalAfterOptimization':True,
                         'ringingGuard':'alpha original + 1 px; rejeita alpha > 8 fora do limite', 'ringingPixelsRemoved':removed}}
    report['sheet'].update(maxBytes=MAX_GAME_BYTES, budgetStatus='game-approved-existing-budget')
    with Image.open(raw) as original, Image.open(sheet) as image:
        if original.size != image.size:
            raise ValueError('Exportação mudou a resolução')
        report['packing']['meanAbsoluteRgbaError'] = ImageStat.Stat(ImageChops.difference(original.convert('RGBA'),image)).mean
        cell = recipe['registry']['cell']
        distinct = {}
        for row,view in enumerate(VIEWS):
            cells = [image.crop((i*cell,row*cell,(i+1)*cell,(row+1)*cell)).tobytes() for i in range(8)]
            if len(set(cells[:6])) < 4 or len(set(cells[6:])) != 2 or cells[0] in cells[6:]:
                raise ValueError(f'Caminhada/preparo sem variação: {view}')
            distinct[view] = len(set(cells))
        report['distinctCells'] = distinct
    save(out/'visual-audit.json', analyze(sheet,recipe,2))
    report['visualSha256'] = digest(out/'visual-audit.json')
    save(out/f'{asset}.json', report)
    print(json.dumps({'asset':asset,'bytes':sheet.stat().st_size,'status':'pass'}))


if __name__ == '__main__':
    main()
