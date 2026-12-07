"""Plano próprio de montaria: 8 vistas reais × (repouso + 12 fases)."""
import math

EXPECTED_VIEWS=(('front',0),('back',180),('side',90),('west',-90),
                ('frontSide',45),('frontWest',-45),('backSide',135),('backWest',-135))


def validate(layout,recipe):
    if layout.get('contract')!='TERRANIA_MOUNT_LAYOUT_V1' or (layout.get('columns'),layout.get('walkFrames'),layout.get('idleColumn'))!=(13,12,0):
        raise ValueError('Montaria exige repouso próprio e doze fases')
    if tuple((v['name'],v['yawDegrees']) for v in layout['views'])!=EXPECTED_VIEWS:
        raise ValueError('Montaria exige as oito vistas reais do contrato')
    if recipe.get('contract')!='TERRANIA_MOUNT_RECIPE_V1' or recipe.get('studioPreset')!='TERRANIA_CREATURE_STUDIO_V1':
        raise ValueError('Receita de montaria ou estúdio incompatível')
    if recipe.get('canonicalKitCommit')!='fdcaca5b5f9c49c500ce16ee97c6372c9382f993':
        raise ValueError('Kit canônico deve estar fixado')
    reg,stage=recipe['registry'],recipe['stage']
    cell,ppu=reg['cell'],reg['pxPerUnit']
    if type(cell) is not int or not 64<=cell<=256 or not math.isfinite(ppu) or ppu<1.5:
        raise ValueError('Célula/nitidez inválida')
    if recipe['render']['resolution']!=3*cell or recipe['render']['samples']!=64 or recipe['render']['proxySamples']!=16:
        raise ValueError('Resolução ou amostras divergentes')
    if (reg['footX'],reg['footY'])!=(cell//2,round(cell*(.5+stage['targetZ']*math.cos(math.radians(28))/stage['box']))):
        raise ValueError('Pivô não vem da câmera canônica')
    if recipe['gait']['walkFrames']!=12 or recipe['gait']['bobWorldUnits']!=1.1:
        raise ValueError('Passada/bob não correspondem ao cavaleiro')
    if not all(math.isfinite(v) and v>0 for v in recipe['model']['axisScale']):
        raise ValueError('Escala inválida')


def poses(layout):
    for view in layout['views']:
        for col in range(13):
            yield {'name':f'{view["name"]}_{col}.png','view':view['name'],'column':col,
                   'yawDegrees':view['yawDegrees'],'phase':math.tau*(col-1)/12 if col else 0,
                   'moving':1 if col else 0}
