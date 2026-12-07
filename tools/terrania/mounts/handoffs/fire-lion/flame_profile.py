"""Curvas puras da juba: duas coroas de chamas presas à anatomia felina."""
import math


def mane_paths(spec,phase=0,moving=0):
    numbers=[*spec['center'],spec['rootRadius'],spec['length'],spec['tubeRadius'],spec['depth'],phase,moving]
    if not all(isinstance(v,(int,float)) and math.isfinite(v) for v in numbers):
        raise ValueError('Juba exige medidas e fase finitas')
    if min(spec['rootRadius'],spec['length'],spec['tubeRadius'],spec['depth'])<=0 or not 0<=moving<=1:
        raise ValueError('Juba ou movimento inválido')
    if any(type(spec[k]) is not int or not 3<=spec[k]<=64 for k in ('outerCount','innerCount')):
        raise ValueError('Coroa de chamas inválida')
    cx,cy,cz=spec['center'];paths=[]
    for ring,count in enumerate((spec['outerCount'],spec['innerCount'])):
        radius=spec['rootRadius']*(1 if ring==0 else .79)
        for i in range(count):
            angle=math.tau*i/count+ring*.13
            length=spec['length']*(.84+.16*math.sin(i*1.73)**2)*(1 if ring==0 else .82)
            sway=math.sin(phase*2+i*1.1)*.065*moving
            points=[]
            for fraction in (0,.52,1):
                r=radius+length*fraction;a=angle+.09*math.sin(i*1.31)*fraction
                points.append((cx+math.cos(a)*r+sway*fraction,
                               cy-ring*.18+spec['depth']*fraction*(1 if ring==0 else .8)-.08*math.sin(math.pi*fraction),
                               cz+math.sin(a)*r+sway*.55*fraction))
            width=spec['tubeRadius']*(1 if ring==0 else .72)
            paths.append({'name':f'{ring}-{i}','points':points,'radii':[width,width*.63,.004]})
    return paths
