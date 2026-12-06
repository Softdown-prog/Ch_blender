"""Contratos do candidato V2: nenhuma aprovação ou promoção implícita."""
import hashlib
import json
from pathlib import Path

VIEWS = ('front', 'back', 'side', 'west')
FRAMES = tuple(f'{view}_{i}.png' for view in VIEWS for i in range(8))
MAX_GAME_BYTES = 250000  # respeita também o teto mais restrito do estúdio canônico


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(inputs):
    return hashlib.sha256(json.dumps(inputs, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def validate_plan(studio):
    views = studio['camera']['views']
    if tuple(v['name'] for v in views) != VIEWS or tuple(v['rootYawDegrees'] for v in views) != (0, 180, 90, -90):
        raise ValueError('V2 exige quatro vistas independentes no estúdio canônico')


def validate_approval(approval, proxy, proxy_png, asset, source_fingerprint):
    if (proxy.get('contract') != 'CH_TERRANIA_PROXY_V2' or proxy.get('status') != 'review-required'
            or proxy.get('assetId') != asset or proxy.get('sourceFingerprint') != source_fingerprint
            or proxy.get('proxySha256') != digest(proxy_png)):
        raise ValueError('Prévia ausente, alterada ou de outra fonte')
    if (approval.get('assetId') != asset or approval.get('proxyReviewed') is not True
            or approval.get('sourceFingerprint') != source_fingerprint
            or approval.get('approvedProxySha256') != proxy['proxySha256']
            or not isinstance(approval.get('reviewer'), str) or not approval['reviewer'].strip()):
        raise ValueError('Aprovação visual explícita vinculada à prévia é obrigatória')
