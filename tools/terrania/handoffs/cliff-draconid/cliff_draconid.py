"""Draconato das Escarpas: bípede de pedra, membranas de brasa e cauda."""
import math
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
    sphere(f'eye{side}',(side*.31,-.84,2.71),(.07,.09,.06),M['eye'],parent=head)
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
    mesh.materials.append(M['membrane']);ob.modifiers.new('thickness','SOLIDIFY').thickness=.025
    bpy.context.view_layer.update();P(ob,wings[side])
    for i in (2,3,4,5):
        tube(f'wingBone{side}{i}',[pts[0],pts[1],pts[i]],[.065,.045,.018],M['scale'],parent=wings[side])
    for k in range(4):
        sphere(f'bellyPlate{side}{k}',(side*.13,-.48,1.17+k*.24),(.15,.07,.14),M['belly'],sub=2,parent=body)
tube('tail',[(0,.5,1.1),(.25,1.05,.8),(.4,1.7,.55),(.12,2.1,.85)],[.28,.2,.12,.04],M['scale'],parent=tail)
cone('tailBlade',(.12,2.1,1.02),.14,0,.5,M['ember'],parent=tail)
for i in range(5):
    cone(f'dorsal{i}',(0,.4-i*.14,1.85+i*.2),.09,0,.3,M['ember'],parent=body)
for side in (-1,1):
    for row in range(5):
        sphere(f'flankScale{side}{row}',(side*.43,-.27,1.05+row*.23),(.16,.13,.17),
               M['belly'] if row%3==0 else M['scale'],sub=2,parent=body,flat=True)
    sphere(f'shoulderPlate{side}',(side*.56,-.03,1.99),(.23,.25,.22),M['scale'],sub=2,parent=body,flat=True)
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
