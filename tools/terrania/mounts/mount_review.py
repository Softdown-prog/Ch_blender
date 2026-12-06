"""Aceite humano preso aos bytes revistos. Não transforma um teste verde em aceite."""
import hashlib
import json
from asset_inputs import MOUNT_IDS


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(inputs):
    return hashlib.sha256(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def validate_approval(approval,report,proxy,current_inputs):
    if (approval.get('contract')!='CH_TERRANIA_MOUNT_APPROVAL_V1' or
            report.get('assetId') not in MOUNT_IDS or approval.get('assetId')!=report.get('assetId') or approval.get('proxyReviewed') is not True or
            not isinstance(approval.get('reviewer'),str) or not approval['reviewer'].strip() or
            not isinstance(approval.get('ownerMessage'),str) or not approval['ownerMessage'].strip() or
            type(approval.get('proxyRunId')) is not int or approval['proxyRunId']<=0):
        raise ValueError('Final exige aceite humano explícito da prévia')
    if (report.get('contract')!='CH_TERRANIA_MOUNT_PROXY_V1' or report.get('assetId') not in MOUNT_IDS or
            report.get('status')!='review-required' or report.get('preflightPoses')!=104 or
            report.get('renderedFrames')!=12 or report.get('samples')!=16 or
            report.get('blenderRegression',{}).get('appliedOriginMutantRejected') is not True):
        raise ValueError('Prévia incompleta ou incompatível')
    if (report.get('inputs')!=current_inputs or report.get('sourceFingerprint')!=fingerprint(current_inputs) or
            approval.get('sourceFingerprint')!=fingerprint(current_inputs)):
        raise ValueError('Fonte mudou depois da prévia aprovada')
    for filename,field,approved in [('proxy.png','proxySha256','approvedProxySha256'),
                                     ('walk-proxy.png','walkProxySha256','approvedWalkProxySha256')]:
        if digest(proxy/filename)!=report.get(field) or report.get(field)!=approval.get(approved):
            raise ValueError('PNG diferente da prévia aprovada: '+filename)
    for filename,field in [('geometry-preflight.json','geometrySha256'),('rider-sockets.json','riderSocketsSha256')]:
        if digest(proxy/filename)!=report.get(field):
            raise ValueError('Evidência da prévia alterada: '+filename)
