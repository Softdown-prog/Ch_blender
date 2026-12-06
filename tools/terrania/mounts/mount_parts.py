"""Reúne somente quatro partes completas da mesma montaria e das mesmas fontes."""
import math
from layout import poses
from asset_inputs import MOUNT_IDS
from mount_review import fingerprint


def validate_parts(reports,layout):
    if len(reports)!=4:raise ValueError('Final exige quatro partes completas')
    plan={item['name']:item for item in poses(layout)}
    frames={};baseline=reports[0]
    for report in reports:
        if (report.get('contract')!='CH_TERRANIA_MOUNT_PART_V1' or report.get('status')!='rendered-part' or
                report.get('assetId') not in MOUNT_IDS or report.get('assetId')!=baseline.get('assetId') or report.get('blender')!='5.3.0' or
                report.get('samples')!=64 or report.get('preflightPoses')!=104 or report.get('renderedFrames')!=26):
            raise ValueError('Parte incompleta ou qualidade incompatível')
        for field in ('inputs','sourceFingerprint','executionInputs','executionFingerprint','approvalSha256','gameCommit','canonicalKitCommit'):
            if report.get(field)!=baseline.get(field):raise ValueError('Partes de fontes ou execuções diferentes')
        if report['sourceFingerprint']!=fingerprint(report['inputs']) or report['executionFingerprint']!=fingerprint(report['executionInputs']):
            raise ValueError('Fingerprint inválido na parte')
        views=report['partViews']
        if len(views)!=2 or len(set(views))!=2:raise ValueError('Parte deve conter duas vistas distintas')
        expected={name for name,item in plan.items() if item['view'] in views}
        if len(expected)!=26 or set(report['frameEvidence'])!=expected:
            raise ValueError('Parte sem os 26 quadros esperados')
        for name,frame in report['frameEvidence'].items():
            if name in frames:raise ValueError('Quadro duplicado entre partes')
            pose=plan[name]
            for field in ('view','column','yawDegrees','moving'):
                if frame.get(field)!=pose[field]:raise ValueError('Pose divergente: '+name)
            if not math.isfinite(frame.get('phase',float('nan'))) or abs(frame['phase']-pose['phase'])>1e-12:
                raise ValueError('Fase divergente: '+name)
            frames[name]=frame
    if set(frames)!=set(plan):raise ValueError('Atlas sem as oito vistas completas')
    return {name:frames[name] for name in plan}
