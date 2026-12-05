"""Serpente da Tempestade — modelo individual do Leste, candidato."""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

R = recipe('storm-serpent')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
root = empty('root', (0, 0, 0))
# Cauda apoiada, espiras baixas e pescoço erguido; -Y é a frente.
rest = [(1.1,1.65,.10),(1.58,1.05,.25),(1.55,.25,.32),
        (.76,-.17,.36),(-.15,.14,.40),(-.95,.86,.44),
        (-1.32,.35,.49),(-1.02,-.28,.68),(-.65,-.56,1.08),
        (-.13,-.50,1.55),(.18,-.66,2.07),(.12,-.94,2.60),(0,-1.25,2.95)]
radii = [.065,.15,.25,.32,.36,.38,.39,.38,.36,.33,.30,.29,.34]
body = tube('continuous-scaled-spine', rest, radii, M['scales'], parent=root, res=16)
# Ventre estreito, seguindo a curva do pescoço, sem emendas esféricas no corpo.
belly_pts = [(x,y-r*.73,z-r*.42) for (x,y,z),r in zip(rest[7:],radii[7:])]
belly = tube('ventral-stripe', belly_pts, [r*.56 for r in radii[7:]], M['belly'], parent=root)
crest = []
for i in range(3, 13):
    h = .27 + .09*(i%3) + .12*(i>=9)
    shard = cone(f'conductive-crystal-{i}', (0,0,0), .13, .025, h, M['crystal'], parent=root, verts=5)
    crest.append((i, shard, h))
head = empty('head', (0,0,0), root)
sphere('skull', (0,-.08,.035), (.48,.59,.34), M['scales'], parent=head, sub=4)
sphere('snout', (0,-.58,-.04), (.38,.40,.21), M['scales'], parent=head)
jaw = empty('jaw', (0,.17,-.15), head)
sphere('lower-jaw', (0,-.48,-.24), (.32,.50,.12), M['belly'], parent=jaw)
for s in (-1,1):
    sphere(f'brow{s}', (s*.35,-.30,.19), (.18,.26,.13), M['dark'], parent=head)
    sphere(f'eye{s}', (s*.43,-.37,.13), (.095,.14,.10), M['eye'], parent=head)
    sphere(f'pupil{s}', (s*.48,-.40,.13), (.045,.055,.075), M['dark'], parent=head)
    sphere(f'nostril{s}', (s*.20,-.91,.015), (.065,.045,.032), M['dark'], parent=head)
    cone(f'fang{s}', (s*.23,-.72,-.22), .06,.01,.23,M['tooth'],rot=(math.pi,0,0),parent=head)
    cone(f'head-crest{s}', (s*.24,.22,.39), .17,.015,.53,M['crystal'],
         rot=(-.38,s*.22,0),parent=head,verts=5)
cone('crown-crystal', (0,.04,.49), .18,.025,.61,M['crystal'],parent=head,verts=5)
root.scale = (R['model']['rootScale'],)*3


def pose(phase, wind):
    # Fase zero é parada; deformação contínua, sem translação do pivô.
    envelope = math.sin(phase/2)**2
    pts = []
    for i, (x,y,z) in enumerate(rest):
        u = i/(len(rest)-1)
        sway = envelope * (.25+.10*u)*math.sin(phase+u*7)
        pts.append((x+sway, y+.10*envelope*math.cos(phase+u*5)-.30*wind*u**4,
                    z+.13*wind*u**4))
    for bp, co in zip(body.data.splines[0].bezier_points,pts):
        bp.co = co
    for bp, (x,y,z), r in zip(belly.data.splines[0].bezier_points,pts[7:],radii[7:]):
        bp.co = (x,y-r*.73,z-r*.42)
    for i, ob, h in crest:
        x,y,z = pts[i]; r = radii[i]
        if i < 8:
            ob.location = (x,y,z+r+h*.32)
            ob.rotation_euler = (.12*wind, .16*math.sin(i), 0)
        else:
            ob.location = (x,y+r+h*.27,z+h*.23)
            ob.rotation_euler = (-.72-.18*wind, .12*math.sin(i),0)
    head.location = pts[-1]
    head.rotation_euler = (.11*wind, .08*envelope*math.sin(phase), .13*envelope*math.sin(phase))
    jaw.rotation_euler.x = .38*wind


build(R)
run(a, root, pose)
