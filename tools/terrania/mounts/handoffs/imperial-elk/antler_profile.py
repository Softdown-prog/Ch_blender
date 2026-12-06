"""Galhada do Alce Imperial: haste e seis ramos conectados por lado."""
import math


def antler_paths(side,profile):
    if side not in (-1,1):raise ValueError('Lado inválido da galhada')
    beam=profile['beam'];branches=profile['branches']
    root,tip=profile['rootRadius'],profile['tipRadius']
    if not all(math.isfinite(v) and v>0 for v in (root,tip)) or root<=tip:
        raise ValueError('Raio inválido da galhada')
    def point(value):
        if len(value)!=3 or not all(math.isfinite(v) for v in value) or value[0]<=0:
            raise ValueError('Ponto inválido da galhada')
        return (side*value[0],value[1],value[2])
    if len(beam)<4 or len(branches)!=6:raise ValueError('Galhada sem haste ou seis ramos')
    points=[point(p) for p in beam]
    result=[{'name':'beam','points':points,
             'radii':[root*(1-i/(len(points)-1))**.8+tip for i in range(len(points))]}]
    for i,branch in enumerate(branches):
        index=branch['beamIndex']
        if type(index) is not int or not 0<=index<len(points):raise ValueError('Ramo desconectado da haste')
        start=points[index];end=point(branch['tip'])
        if end[2]<=start[2]:raise ValueError('Ramo deve subir a partir da haste')
        middle=tuple((a+b)/2+(0 if axis!=2 else .04) for axis,(a,b) in enumerate(zip(start,end)))
        result.append({'name':f'branch-{i}','points':[start,middle,end],
                       'radii':[root*.64,root*.38,tip*.65]})
    return result
