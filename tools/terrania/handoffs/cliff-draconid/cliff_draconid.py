"""Draconato das Escarpas: bípede de pedra, membranas de brasa e cauda."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import *

R = recipe('cliff-draconid')
a = parse_args(R['render']['resolution'],R['render']['samples'])
M = materials(R)
root = empty('root',(0,0,0))
body = empty('body',(0,0,1.45),root)
head = empty('head',(0,-.5,2.45),body)
jaw = empty('jaw',(0,-.92,2.39),head)
tail = empty('tail',(0,.54,1.05),body)
hips = {s:empty(f'hip{s}',(s*.4,.2,.95),root) for s in (-1,1)}
wings = {s:empty(f'wing{s}',(s*.38,.25,1.95),body) for s in (-1,1)}
merge('torso',[sphere('chest',(0,-.05,1.75),(.6,.48,.73),M['scale']),
               sphere('pelvis',(0,.12,1.02),(.48,.43,.4),M['scale'])],M['scale'],parent=body,voxel=.045)
tube('neck',[(0,-.2,2),(0,-.4,2.35),(0,-.6,2.6)],[.32,.25,.26],M['scale'],parent=head)
sphere('skull',(0,-.65,2.65),(.36,.43,.3),M['scale'],parent=head)
sphere('muzzle',(0,-1.0,2.55),(.27,.4,.18),M['scale'],parent=head)
sphere('lowerJaw',(0,-1.0,2.35),(.24,.36,.1),M['belly'],parent=jaw)
for side in (-1,1):
    sphere(f'eyeSocket{side}',(side*.32,-.84,2.71),(.11,.12,.095),M['dark'],parent=head)
    sphere(f'eye{side}',(side*.355,-.875,2.71),(.075,.085,.06),M['eye'],parent=head)
    sphere(f'eyeSlit{side}',(side*.402,-.9,2.71),(.013,.033,.052),M['dark'],parent=head)
    sphere(f'nostril{side}',(side*.13,-1.35,2.62),(.045,.025,.025),M['dark'],parent=head)
    sphere(f'browRidge{side}',(side*.3,-.83,2.82),(.14,.17,.07),M['highlight'],sub=2,parent=head,flat=True)
    cone(f'horn{side}',(side*.27,-.38,2.99),.11,0,.55,M['horn'],rot=(-.6,side*.25,0),parent=head)
    tube(f'leg{side}',[(side*.4,.2,.95),(side*.48,-.02,.48),(side*.5,.12,.13)],[.25,.18,.12],M['scale'],parent=hips[side])
    sphere(f'foot{side}',(side*.5,-.07,.1),(.2,.37,.13),M['scale'],parent=hips[side])
    for k in range(3):
        cone(f'claw{side}{k}',(side*.5+(k-1)*.12,-.4,.1),.035,0,.19,M['horn'],rot=(math.pi/2,0,0),parent=hips[side])
        cone(f'tooth{side}{k}',(side*.2,-.91-k*.12,2.4),.025,0,.12,M['horn'],rot=(math.pi,0,0),parent=head)
    tube(f'arm{side}',[(side*.52,-.02,1.98),(side*.8,-.25,1.57),(side*.7,-.6,1.31)],[.16,.13,.1],M['scale'],parent=body)
    # Membranas são malhas, com dedos e bordas presos ao ombro.
    pts=[(side*.38,.25,1.95),(side*1.0,.18,2.55),(side*1.75,.25,3.08),
         (side*2.02,.55,2.42),(side*1.65,.9,1.9),(side*1.3,.8,1.53),(side*.45,.48,1.55)]
    mesh=bpy.data.meshes.new(f'membrane{side}');mesh.from_pydata(pts,[],[(0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,5,6)]);mesh.update()
    ob=bpy.data.objects.new(f'membrane{side}',mesh);bpy.context.scene.collection.objects.link(ob)
    mesh.materials.append(M['membrane']);mesh.materials.append(M['membraneInner'])
    for polygon in mesh.polygons:polygon.material_index=1 if polygon.index in (0,3) else 0
    ob.modifiers.new('thickness','SOLIDIFY').thickness=.025
    bpy.context.view_layer.update();P(ob,wings[side])
    for i in (2,3,4,5):
        tube(f'wingBone{side}{i}',[pts[0],pts[1],pts[i]],[.065,.045,.018],M['highlight'],parent=wings[side])
        mid=tuple(pts[1][j]*.35+pts[i][j]*.65 for j in range(3))
        inset=tuple(pts[0][j]*.12+mid[j]*.88 for j in range(3))
        tube(f'wingFold{side}{i}',[pts[0],inset,pts[i]],[.012,.015,.007],M['membraneVein'],parent=wings[side])
    for k in range(4):
        sphere(f'bellyPlate{side}{k}',(side*.13,-.49,1.17+k*.24),(.15,.045,.14),M['belly'],sub=2,parent=body,flat=True)
tube('tail',[(0,.5,1.1),(.25,1.05,.8),(.4,1.7,.55),(.12,2.1,.85)],[.28,.2,.12,.04],M['scale'],parent=tail)
cone('tailBlade',(.12,2.1,1.02),.14,0,.5,M['ember'],parent=tail)
for i in range(5):
    cone(f'dorsal{i}',(0,.4-i*.14,1.85+i*.2),.09,0,.3,M['ember'],parent=body)
for side in (-1,1):
    for row in range(5):
        sphere(f'flankScale{side}{row}',(side*.43,-.27,1.05+row*.23),(.16,.13,.17),
               M['highlight'] if row%3==0 else M['scale'],sub=2,parent=body,flat=True)
    sphere(f'shoulderPlate{side}',(side*.56,-.03,1.99),(.23,.25,.22),M['scale'],sub=2,parent=body,flat=True)
# Escamas sobrepostas e cristas menores, legíveis sem engrossar a silhueta.
for row in range(7):
    z=1.15+row*.16
    for col,angle in enumerate((-.95,-.53,.53,.95,1.7,2.3,3.0,3.6,4.3,4.8)):
        spread=.84+.14*math.sin(row*.53)
        x=.59*math.sin(angle)*spread;y=-.05-.49*math.cos(angle)*spread
        sphere(f'scaleTile{row}_{col}',(x,y,z),(.105,.055,.12),M['highlight'] if (row+col)%4==0 else M['scale'],
               sub=2,parent=body,rot=(0,0,-angle),flat=True)
for side in (-1,1):
    for i in range(3):
        sphere(f'cheekScale{side}{i}',(side*(.28+i*.018),-.62+i*.13,2.57),(.07,.1,.065),
               M['highlight'],sub=2,parent=head,flat=True)
tube('mouthSeam',[(-.21,-1.19,2.43),(0,-1.36,2.42),(.21,-1.19,2.43)],[.017]*3,M['dark'],parent=head)
breath=empty('breath',(0,-1.6,2.45),head)
for i in range(5):
    cone(f'cinder{i}',((i%2-.5)*.12,-1.7-i*.16,2.44+math.sin(i)*.08),.07,0,.22,M['ember'],rot=(math.pi/2,0,0),parent=breath)
root.scale=tuple(R['model']['rootScale']*axis for axis in R['model']['axisScale'])
build(R)

def pose(ph,wind=0):
    s=math.sin(ph)
    tail.rotation_euler.z=s*.18
    body.rotation_euler.z=s*.025
    head.rotation_euler.x=-wind*.2
    jaw.rotation_euler.x=wind*.6
    breath.scale=(max(.0001,wind),)*3
    for side in (-1,1):
        hips[side].rotation_euler.x=side*s*.32
        hips[side].rotation_euler.y=side*(1-math.cos(ph))*.05
        wings[side].rotation_euler.y=side*(-.15-abs(s)*.12+wind*.25)
        wings[side].rotation_euler.x=(1-math.cos(ph))*.055

run(a,root,pose)
