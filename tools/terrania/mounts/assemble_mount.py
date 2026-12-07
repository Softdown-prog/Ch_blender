"""Admite apenas quatro partes completas de um mesmo final e empacota 104 quadros."""
import argparse
import json
import math
import shutil
from pathlib import Path
from mount_parts import validate_parts
from mount_review import digest,fingerprint

from asset_inputs import MOUNT_IDS

HERE=Path(__file__).resolve().parent

def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def pack_atlas(frames,layout,recipe,out):
    from PIL import Image
    cell=recipe['registry']['cell']
    def small(name):
        # Mesmo premultiply/Lanczos/unpremultiply do empacotador canônico.
        image=Image.open(frames/name).convert('RGBA');pixels=image.load()
        for y in range(image.height):
            for x in range(image.width):
                r,g,b,a=pixels[x,y];pixels[x,y]=(r*a//255,g*a//255,b*a//255,a)
        image=image.resize((cell,cell),Image.Resampling.LANCZOS);pixels=image.load()
        for y in range(cell):
            for x in range(cell):
                r,g,b,a=pixels[x,y];pixels[x,y]=(min(255,r*255//a),min(255,g*255//a),min(255,b*255//a),a) if a else (0,0,0,0)
        return image

    board=Image.new('RGBA',(8*cell,cell))
    for col,view in enumerate(layout['views']):board.paste(small(f'{view["name"]}_0.png'),(col*cell,0))
    board.save(out/'proxy.png',optimize=True)
    walk=Image.new('RGBA',(5*cell,cell))
    for col,index in enumerate((0,1,4,7,10)):walk.paste(small(f'side_{index}.png'),(col*cell,0))
    walk.save(out/'walk-proxy.png',optimize=True)
    sheet=Image.new('RGBA',(13*cell,8*cell))
    distinct={}
    for row,view in enumerate(layout['views']):
        pixels=[]
        for col in range(13):
            frame=small(f'{view["name"]}_{col}.png')
            box=frame.getchannel('A').point(lambda a:255 if a>=32 else 0).getbbox()
            if not box or min(box)<=0 or box[2]>=cell or box[3]>=cell:
                raise ValueError('Célula vazia ou recortada no atlas: '+view['name']+'_'+str(col))
            sheet.paste(frame,(col*cell,row*cell))
            pixels.append(frame.tobytes())
        distinct[view['name']]=len(set(pixels[1:]))
        if distinct[view['name']]<8 or pixels[0] in pixels[1:]:
            raise ValueError('Repouso ou passada sem variação suficiente: '+view['name'])
    path=out/(recipe['assetId']+'.png');sheet.save(path,optimize=True)

    return path,sheet,distinct


def main():
    from PIL import Image
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parts',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--asset',choices=MOUNT_IDS,required=True)
    args=parser.parse_args()
    roots=sorted(args.parts.glob('*/part'))
    reports=[json.loads((p/'report.json').read_text(encoding='utf8')) for p in roots]
    if not roots:raise ValueError('Nenhuma parte completa recebida')
    layout=json.loads((roots[0]/'source/layout.json').read_text(encoding='utf8'))
    evidence=validate_parts(reports,layout)
    if reports[0]['assetId']!=args.asset:raise ValueError('Partes de outra montaria')
    recipe=json.loads((roots[0]/f'source/{args.asset}.recipe.json').read_text(encoding='utf8'))
    resolution=recipe['render']['resolution']
    if recipe['assetId']!=args.asset or recipe['render']['samples']!=64 or resolution!=3*recipe['registry']['cell']:
        raise ValueError('Receita final incompatível')
    sockets0=json.loads((roots[0]/'rider-sockets.json').read_text())
    for part,report in zip(roots,reports):
        for filename,field in [('geometry-preflight.json','geometrySha256'),('rider-sockets.json','riderSocketsSha256'),('approval.json','approvalSha256')]:
            if digest(part/filename)!=report[field]:raise ValueError('Hash de evidência divergente: '+str(part/filename))
        geometry=json.loads((part/'geometry-preflight.json').read_text())
        if geometry['status']!='pass' or len(geometry['poses'])!=104:raise ValueError('Preflight incompleto')
        for pose in geometry['poses'].values():
            if not pose['maximumBoneLengthError']<1e-4 or not pose['maximumJointCenterError']<1e-4:
                raise ValueError('Parte com anatomia reprovada')
        sockets=json.loads((part/'rider-sockets.json').read_text())
        if set(sockets)!=set(sockets0):raise ValueError('Soquetes incompletos')
        for name,socket in sockets.items():
            if any(not math.isfinite(a) or abs(a-b)>1e-4 for a,b in zip(socket['seatWorld'],sockets0[name]['seatWorld'])):
                raise ValueError('Assento mudou entre partes')
        for name,record in report['frameEvidence'].items():
            path=part/'frames'/name
            if digest(path)!=record['sha256']:raise ValueError('Quadro alterado: '+name)
            with Image.open(path) as image:
                if image.mode!='RGBA' or image.size!=(resolution,resolution) or not image.getchannel('A').getbbox():
                    raise ValueError('Quadro inválido: '+name)
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    frames=out/'frames';frames.mkdir()
    for part,report in zip(roots,reports):
        for name in report['frameEvidence']:shutil.copy2(part/'frames'/name,frames/name)
    for filename in ('geometry-preflight.json','rider-sockets.json','approval.json'):
        shutil.copy2(roots[0]/filename,out/filename)
    shutil.copytree(roots[0]/'source',out/'source')
    shutil.copy2(HERE/'assemble_mount.py',out/'source/assemble_mount.py')
    shutil.copy2(HERE/'mount_parts.py',out/'source/mount_parts.py')
    path,sheet,distinct=pack_atlas(frames,layout,recipe,out)
    report=dict(reports[0])
    report.pop('partViews');report.update(contract='CH_TERRANIA_MOUNT_FINAL_V1',status='rendered',
        promotion='rendered-awaiting-game-admission',format='13×8, oito giros reais, repouso e doze fases',
        renderedFrames=len(evidence),frameEvidence=evidence,distinctWalkCells=distinct,
        sheet={'sha256':digest(path),'bytes':path.stat().st_size,'width':sheet.width,'height':sheet.height,
               'decodedRGBABytes':sheet.width*sheet.height*4},
        proxySha256=digest(out/'proxy.png'),walkProxySha256=digest(out/'walk-proxy.png'),
        seconds=sum(p['seconds'] for p in reports),
        partReportHashes={p.parent.name:digest(p/'report.json') for p in roots},
        partSummaries={p.parent.name:{'views':r['partViews'],'frames':r['renderedFrames'],'seconds':r['seconds'],
            'geometrySha256':r['geometrySha256'],'riderSocketsSha256':r['riderSocketsSha256']} for p,r in zip(roots,reports)})
    assembly_inputs={f'mounts/{name}':digest(HERE/name) for name in ('assemble_mount.py','mount_parts.py')}
    report.update(assemblyInputs=assembly_inputs,assemblyFingerprint=fingerprint(assembly_inputs))
    save(out/'inputs.json',report['inputs']);save(out/'execution-inputs.json',report['executionInputs'])
    save(out/'report.json',report)
    parts=out/'part-reports';parts.mkdir()
    for p in roots:shutil.copy2(p/'report.json',parts/(p.parent.name+'.json'))
    print('CH_MOUNT_RESULT '+json.dumps({k:v for k,v in report.items() if k not in ('inputs','executionInputs','frameEvidence','reference')}),flush=True)


if __name__=='__main__':main()
