"""Grifo dos Cumes: corpo leonino, cabeça de águia e penas prateadas."""
import math
from kit import *

R=recipe('summit-griffin')
a=parse_args(R['render']['resolution'],R['render']['samples'])
M=materials(R)
root=empty('root',(0,0,0))
torso=empty('torso',(0,0,1.05),root)
head=empty('head',(0,-1.0,2.03),torso)
wings={s:empty(f'wing{s}',(s*.45,-.2,1.6),torso) for s in (-1,1)}
tail=empty('tail',(0,1.05,1.0),torso)
merge('lionBody',[sphere('chest',(0,-.35,1.15),(.6,.8,.68),M['fur']),
                  sphere('haunch',(0,.65,1.0),(.6,.72,.5),M['fur'])],M['fur'],parent=torso,voxel=.045)
sphere('breast',(0,-.78,1.45),(.48,.35,.6),M['feather'],parent=torso)
tube('neck',[(0,-.7,1.55),(0,-.98,1.9),(0,-1.13,2.2)],[.4,.33,.3],M['feather'],parent=head)
sphere('eagleSkull',(0,-1.18,2.31),(.34,.41,.35),M['feather'],parent=head)
cone('beak',(0,-1.66,2.27),.21,.045,.6,M['gold'],rot=(math.pi/2+.2,0,0),parent=head,verts=10,flat=False)
cone('hook',(0,-1.9,2.14),.1,0,.28,M['gold'],parent=head,rot=(math.pi,0,0),verts=8,flat=False)
for side in (-1,1):
    sphere(f'eye{side}',(side*.29,-1.39,2.4),(.065,.07,.06),M['eye'],parent=head)
    sphere(f'brow{side}',(side*.25,-1.42,2.5),(.13,.13,.06),M['feather'],parent=head)
    # Penas de voo sobrepostas, separadas da massa do corpo e presas à asa.
    sphere(f'wingCover{side}',(side*.95,-.03,1.8),(.75,.35,.2),M['feather'],parent=wings[side],rot=(0,side*-.25,0))
    for k in range(9):
        x=side*(.72+k*.19);y=.12+k*.06;z=1.86+k*.07
        sphere(f'flightFeather{side}{k}',(x,y,z),(.13,.61+k*.035,.07),M['feather'] if k%2 else M['edge'],parent=wings[side],rot=(.08,side*-.2,side*-.25))
    for k in range(5):
        cone(f'neckFeather{side}{k}',(side*.27,-.91,1.68+k*.13),.1,0,.28,M['feather'],parent=head,rot=(.35,side*.3,0),flat=False)
front={'top_y':-.62,'top_z':1.05,'knee_y':-.7,'knee_z':.52,'paw_y':-.77}
back={'top_y':.68,'top_z':1.0,'knee_y':.87,'knee_z':.5,'paw_y':.73}
SH,HP,KN=quad_legs(root,.42,front,back,M['fur'],M['gold'],up=(.18,.14,.12),lo=(.1,.08,.07),paw=(.16,.26,.09))
tube('lionTail',[(0,1.02,1.0),(.22,1.56,.8),(.48,2.0,1.0),(.35,2.2,1.45)],[.1,.08,.06,.045],M['fur'],parent=tail)
sphere('tailTuft',(.35,2.2,1.52),(.16,.15,.25),M['edge'],parent=tail)
root.scale=tuple(R['model']['rootScale']*axis for axis in R['model']['axisScale'])
build(R)

def pose(ph,wind=0):
    s,c=trot_pose(SH,HP,KN,ph,amp=.26,knee=.38)
    tail.rotation_euler.z=s*.15
    tail.rotation_euler.x=(1-c)*.06
    head.rotation_euler.x=-wind*.22
    for side in (-1,1):
        wings[side].rotation_euler.y=side*(-.16-abs(s)*.22-wind*.42)
        SH[side].rotation_euler.x-=wind*.25
        for kind in ('f','b'):
            KN[(kind,side)].rotation_euler.x+=(1-c)*(.08 if kind=='f' else -.08)

run(a,root,pose)
