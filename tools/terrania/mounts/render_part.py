"""Final por montaria aprovada: 26 quadros por parte, preservando a fonte da prévia."""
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
from mount_review import validate_approval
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
    parser.add_argument('--views',nargs='+',required=True)
    parser.add_argument('--proxy',type=Path,required=True)
    parser.add_argument('--approval',type=Path,required=True)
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
    if recipe['render']['samples']!=64 or recipe['render']['resolution']!=3*recipe['registry']['cell']:
        raise ValueError('Final exige 64 amostras e resolução 3× a célula')
    if len(args.views)!=2 or len(set(args.views))!=2 or not set(args.views)<={v['name'] for v in layout['views']}:
        raise ValueError('Cada parte exige duas vistas distintas do plano aprovado')
    fingerprint=hashlib.sha256(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    approval=json.loads(args.approval.read_text(encoding='utf8'))
    reviewed_report=json.loads((args.proxy/'report.json').read_text(encoding='utf8'))
    validate_approval(approval,reviewed_report,args.proxy,inputs)
    execution_inputs={f'mounts/{name}':digest(HERE/name) for name in ('render_part.py','mount_review.py')}
    execution_inputs.update({'review/approval.json':digest(args.approval),
                             'review/proxy-report.json':digest(args.proxy/'report.json')})
    execution_fingerprint=hashlib.sha256(json.dumps(execution_inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    src=out/'source';(src/'studio').mkdir(parents=True)
    for name in ('kit.py','studio/terrania_creature_studio_v1.json'):shutil.copy2(canonical/name,src/name)
    for name in (*authored,rp.name):shutil.copy2(handoff/name,src/name)
    shutil.copy2(HERE/'equine_ik.py',src/'equine_ik.py')
    shutil.copy2(layout_path,src/'layout.json')
    shutil.copy2(reference_path,src/'reference.json')
    save(out/'inputs.json',inputs)
    save(out/'execution-inputs.json',execution_inputs)
    shutil.copy2(args.approval,out/'approval.json')
    for name in ('render_part.py','mount_review.py'):shutil.copy2(HERE/name,src/name)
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
    scene.cycles.samples=recipe['render']['samples']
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
    review=[item for item in plan if item['view'] in args.views]
    evidence={}
    for item in review:
        setup(item)
        path=frames/item['name'];scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as image:
            if image.mode!='RGBA' or image.size!=(resolution,resolution) or not image.getchannel('A').getbbox():
                raise ValueError('Render vazio ou incompatível')
        evidence[item['name']]={**item,'sha256':digest(path)}
        save(out/'frames.checkpoint.json',{'contract':'CH_TERRANIA_MOUNT_CHECKPOINT_V1',
            'sourceFingerprint':fingerprint,'executionFingerprint':execution_fingerprint,
            'samples':64,'partViews':args.views,'frames':evidence})
        print('CH_MOUNT_FRAME '+item['name'],flush=True)

    if len(evidence)!=26:raise ValueError('Parte incompleta')
    report={'contract':'CH_TERRANIA_MOUNT_PART_V1','status':'rendered-part','assetId':args.asset,
        'promotion':'part-not-an-atlas','blender':bpy.app.version_string,'samples':64,
        'partViews':args.views,'views':layout['views'],'columns':13,'preflightPoses':len(plan),
        'gameCommit':args.game_commit,'canonicalKitCommit':recipe['canonicalKitCommit'],
        'sourceFingerprint':fingerprint,'inputs':inputs,'executionInputs':execution_inputs,
        'executionFingerprint':execution_fingerprint,'frameEvidence':evidence,'renderedFrames':len(evidence),
        'geometrySha256':digest(out/'geometry-preflight.json'),'riderSocketsSha256':digest(out/'rider-sockets.json'),
        'approvalSha256':digest(out/'approval.json'),'reviewedProxySha256':approval['approvedProxySha256'],
        'blenderRegression':regression,'reference':reference['mount'],'seconds':round(time.monotonic()-started,3)}
    save(out/'report.json',report)
    print('CH_MOUNT_PART '+json.dumps({k:v for k,v in report.items() if k not in ('inputs','executionInputs','frameEvidence','reference')}),flush=True)


if __name__=='__main__':main()
