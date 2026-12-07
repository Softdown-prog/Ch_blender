"""Prévia por montaria: autoria própria, referência fixada, 104 poses e revisão humana."""
import argparse
import hashlib
import json
import math
import runpy
import shutil
import sys
import time
from pathlib import Path

from layout import poses,validate
from asset_inputs import MOUNT_IDS,model_files

HERE=Path(__file__).resolve().parent


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canonical-root',type=Path,required=True)
    parser.add_argument('--game-root',type=Path,required=True)
    parser.add_argument('--game-commit',required=True)
    parser.add_argument('--asset',choices=MOUNT_IDS,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    handoff=HERE/'handoffs'/args.asset
    rp=handoff/f'{args.asset}.recipe.json'
    recipe=json.loads(rp.read_text(encoding='utf8'))
    layout_path=args.game_root/'scripts/sprites3d/mounts/layout.json'
    reference_path=handoff/'reference.json'
    layout=json.loads(layout_path.read_text(encoding='utf8'))
    reference=json.loads(reference_path.read_text(encoding='utf8'))
    validate(layout,recipe)
    if reference.get('assetId')!=args.asset:raise ValueError('Montaria sem referência do jogo')
    if reference.get('sourceCommit')!=args.game_commit:raise ValueError('Referência exige o commit medido do jogo')
    for name,expected in reference['sources'].items():
        path=args.game_root/name
        if not name.startswith(('src/render/','scripts/sprites3d/mounts/')) or '..' in Path(name).parts:
            raise ValueError('Referência fora da superfície medida')
        if digest(path)!=expected:raise ValueError('Painter medido mudou: '+name)
    authored=model_files(recipe)
    for name in authored:
        if (handoff/name).resolve().parent!=handoff.resolve():raise ValueError('Fonte fora da pasta da montaria')
    canonical=args.canonical_root/'scripts/sprites3d'
    files={f'canonical/{name}':canonical/name for name in ('kit.py','studio/terrania_creature_studio_v1.json')}
    files.update({f'handoff/{name}':handoff/name for name in (*authored,rp.name)})
    files.update({f'mounts/{name}':HERE/name for name in ('preview.py','asset_inputs.py','layout.py','equine_ik.py','blender_regressions.py')})
    files.update({f'ch/{name}':HERE.parent/name for name in ('geometry_preflight.py','geometry_contract.py','render_sheet.py')})
    files.update({'game/layout.json':layout_path,'handoff/reference.json':reference_path})
    files.update({f'game/source/{name}':args.game_root/name for name in reference['sources']})
    inputs={name:digest(path) for name,path in files.items()}
    fingerprint=hashlib.sha256(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    src=out/'source';(src/'studio').mkdir(parents=True)
    for name in ('kit.py','studio/terrania_creature_studio_v1.json'):shutil.copy2(canonical/name,src/name)
    for name in (*authored,rp.name):shutil.copy2(handoff/name,src/name)
    shutil.copy2(HERE/'equine_ik.py',src/'equine_ik.py')
    shutil.copy2(layout_path,src/'layout.json')
    shutil.copy2(reference_path,src/'reference.json')
    save(out/'inputs.json',inputs)
    sys.path[:0]=[str(src),str(HERE.parent)]
    import bpy
    import kit
    from bpy_extras.object_utils import world_to_camera_view
    from geometry_preflight import inspect_pose
    from render_sheet import apply_canonical_stage
    from blender_regressions import check_origin_recovery,center
    from PIL import Image
    if bpy.app.version!=(5,3,0):raise ValueError('Blender 5.3.0 obrigatório')
    started=time.monotonic()
    regression=check_origin_recovery(kit)
    print('CH_MOUNT_REGRESSION '+json.dumps(regression),flush=True)
    kit.reset();apply_canonical_stage()
    model=runpy.run_path(str(src/recipe['model']['script']))['build'](recipe)
    kit.stage(recipe['stage']['box'],recipe['stage']['targetZ'])
    scene=kit.sc
    resolution=recipe['render']['resolution']
    scene.render.resolution_x=scene.render.resolution_y=resolution
    scene.render.resolution_percentage=100
    scene.cycles.samples=recipe['render']['proxySamples']
    plan=list(poses(layout));geometry={};sockets={}
    root,pose,seat=model['root'],model['pose'],model['seat']
    cell=recipe['registry']['cell']

    def setup(item):
        root.rotation_euler.z=math.radians(item['yawDegrees'])
        pose(item['phase'],item['moving'])
        bpy.context.view_layer.update()

    for item in plan:
        setup(item)
        try:
            geometry[item['name']]=inspect_pose(scene,resolution)
            error=0.0;center_error=0.0
            for upper,lower,joint in model['bones']:
                for bone,expected in ((upper,recipe['gait']['upper']),(lower,recipe['gait']['lower'])):
                    points=bone.data.splines[0].bezier_points
                    actual=(bone.matrix_world@points[0].co-bone.matrix_world@points[-1].co).length
                    error=max(error,abs(actual-expected*recipe['model']['axisScale'][2]))
                knee_point=upper.matrix_world@upper.data.splines[0].bezier_points[-1].co
                center_error=max(center_error,(center(joint)-knee_point).length)
            if error>1e-4:raise ValueError('Ossos esticaram após a calibração do modelo')
            if center_error>1e-4:raise ValueError('Articulação solta, fora do encontro dos ossos')
            geometry[item['name']]['maximumBoneLengthError']=error
            geometry[item['name']]['maximumJointCenterError']=center_error
        except Exception as exc:
            save(out/'geometry-preflight.json',{'status':'error','failedPose':item,'message':str(exc),'poses':geometry})
            raise
        point=world_to_camera_view(scene,scene.camera,seat.matrix_world.translation)
        px,py=point.x*cell,(1-point.y)*cell
        sockets[item['name']]={'seatPx':[round(px,5),round(py,5)],
            'seatWorld':[(px-recipe['registry']['footX'])/recipe['registry']['pxPerUnit'],
                         (py-recipe['registry']['footY'])/recipe['registry']['pxPerUnit']],
            'bobWorld':-abs(math.sin(item['phase']))*recipe['gait']['bobWorldUnits']*item['moving']}
    save(out/'geometry-preflight.json',{'contract':'CH_TERRANIA_MOUNT_GEOMETRY_V1','status':'pass','poses':geometry})
    save(out/'rider-sockets.json',sockets)
    print('CH_MOUNT_PREFLIGHT '+json.dumps({'asset':args.asset,'poses':len(plan),'status':'pass'}),flush=True)
    frames=out/'frames';frames.mkdir()
    review=[item for item in plan if item['column']==0 or item['view']=='side' and item['column'] in (1,4,7,10)]
    evidence={}
    for item in review:
        setup(item)
        path=frames/item['name'];scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as image:
            if image.mode!='RGBA' or image.size!=(resolution,resolution) or not image.getchannel('A').getbbox():
                raise ValueError('Render vazio ou incompatível')
        evidence[item['name']]={**item,'sha256':digest(path)}
        print('CH_MOUNT_FRAME '+item['name'],flush=True)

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
    report={'contract':'CH_TERRANIA_MOUNT_PROXY_V1','status':'review-required','assetId':args.asset,
        'promotion':'candidate-no-game-registration','format':'prévia, não é folha final de 104 quadros',
        'blender':bpy.app.version_string,'samples':16,'views':layout['views'],'columns':13,'preflightPoses':len(plan),
        'gameCommit':args.game_commit,'canonicalKitCommit':recipe['canonicalKitCommit'],
        'sourceFingerprint':fingerprint,'inputs':inputs,'frameEvidence':evidence,'renderedFrames':len(evidence),
        'proxySha256':digest(out/'proxy.png'),'walkProxySha256':digest(out/'walk-proxy.png'),
        'geometrySha256':digest(out/'geometry-preflight.json'),'riderSocketsSha256':digest(out/'rider-sockets.json'),
        'blenderRegression':regression,
        'reference':reference['mount'],'seconds':round(time.monotonic()-started,3)}
    save(out/'report.json',report)
    print('CH_MOUNT_RESULT '+json.dumps({k:v for k,v in report.items() if k not in ('inputs','frameEvidence','reference')}),flush=True)


if __name__=='__main__':main()
