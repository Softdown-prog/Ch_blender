"""Salamandra de Magma: pele vulcânica fissurada, quatro patas, cauda curva."""
import math
from kit import *

R=recipe('magma-salamander')
a=parse_args(R['render']['resolution'],R['render']['samples'])
M=materials(R)
root=empty('root',(0,0,0))
body=empty('body',(0,0,.5),root)
head=empty('head',(0,-1.05,.57),body)
jaw=empty('jaw',(0,-1.2,.45),head)
tail=empty('tail',(0,1.0,.5),body)
merge('body',[sphere('chest',(0,-.35,.56),(.56,.8,.38),M['crust']),
               sphere('belly',(0,.45,.5),(.52,.83,.32),M['crust'])],M['crust'],parent=body,voxel=.045,disp=(.025,.2))
sphere('skull',(0,-1.15,.63),(.5,.49,.26),M['crust'],parent=head)
sphere('muzzle',(0,-1.5,.55),(.4,.29,.15),M['crust'],parent=head)
sphere('lowerJaw',(0,-1.43,.42),(.37,.32,.08),M['dark'],parent=jaw)
for side in (-1,1):
    sphere(f'eye{side}',(side*.37,-1.35,.78),(.075,.09,.07),M['eye'],parent=head)
    sphere(f'brow{side}',(side*.36,-1.31,.85),(.14,.17,.07),M['dark'],parent=head)
front={'top_y':-.6,'top_z':.48,'knee_y':-.65,'knee_z':.2,'paw_y':-.85}
back={'top_y':.65,'top_z':.45,'knee_y':.9,'knee_z':.18,'paw_y':.8}
SH,HP,KN=quad_legs(root,.59,front,back,M['crust'],M['ember'],up=(.17,.13,.1),lo=(.1,.08,.065),paw=(.22,.23,.07))
tube('tail',[(0,.95,.5),(.3,1.5,.38),(.67,2.1,.45),(.6,2.55,.95),(.22,2.7,1.25)],[.34,.27,.18,.1,.02],M['crust'],parent=tail)
tube('tailFissure',[(0,1.05,.79),(.3,1.5,.62),(.67,2.1,.62),(.6,2.55,1.04),(.22,2.7,1.25)],[.027]*5,M['ember'],parent=tail)
for k in range(10):
    y=-.85+k*.2
    cone(f'basaltRidge{k}',(0,y,.97-abs(y)*.09),.13,0,.28+(k%3)*.07,M['dark'],parent=body,rot=(.2,0,0))
    for side in (-1,1):
        tube(f'fissure{side}{k}',[(side*.12,y,.96),(side*.34,y+.08,.90),(side*.49,y-.04,.71)], [.032,.028,.024],M['ember'],parent=body)
        sphere(f'crustPlate{side}{k}',(side*.31,y,.85),(.18,.1,.065),M['edge'],sub=2,parent=body,flat=True)
root.scale=tuple(R['model']['rootScale']*axis for axis in R['model']['axisScale'])
build(R)

def pose(ph,wind=0):
    s,c=trot_pose(SH,HP,KN,ph,amp=.25,knee=.3)
    tail.rotation_euler.z=s*.17
    tail.rotation_euler.x=(1-c)*.065
    body.rotation_euler.z=s*.035
    head.rotation_euler.x=-wind*.3
    jaw.rotation_euler.x=wind*.5
    for kind in ('f','b'):
        for side in (-1,1):
            KN[(kind,side)].rotation_euler.x+=(1-c)*(.07 if kind=='f' else -.07)

run(a,root,pose)
