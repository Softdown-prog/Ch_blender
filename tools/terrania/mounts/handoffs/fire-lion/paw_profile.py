"""Dados puros de quatro dedos felinos, com unha à frente de cada almofada."""
import math


def paw_digits(spec):
    values=[spec[k] for k in ('spacing','toeRadius','clawLength')]
    if spec.get('toes')!=4 or not all(isinstance(v,(int,float)) and math.isfinite(v) and v>0 for v in values):
        raise ValueError('Pata felina exige quatro dedos e medidas positivas finitas')
    if 1.5*spec['spacing']+spec['toeRadius']>=.4:
        raise ValueError('Dedos excedem a largura da pata')
    result=[]
    for i in range(4):
        x=(i-1.5)*spec['spacing'];y=-.16-(.045 if i in (1,2) else 0)
        result.append({'center':(x,y,.095),'clawTip':(x,y-spec['clawLength'],.07)})
    return result
