"""Candidate coral crab, authored for the canonical Terrania sprites3d kit.

Copy with its recipe into scripts/sprites3d in the Terrania checkout for review.
No production sheet or registry entry exists yet.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

R = recipe('coral-crab')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
root = empty('root', (0, 0, 0))
body = empty('body', (0, 0, .75), root)
bpy.context.view_layer.update()
sphere('carapace', (0, 0, .92), (1.75, 1.1, .76), M['shell'], parent=body, sub=4)
sphere('underside', (0, -.08, .53), (1.38, .93, .38), M['dark'], parent=body, sub=3)
for s in (-1, 1):
    for i in range(3):
        sphere(f'plate{s}_{i}', (s*(.55+i*.38), .10+i*.12, 1.37-i*.11),
               (.43,.65,.22), M['shell'], parent=body, sub=3)
    tube(f'eye-stalk{s}', [(s*.55,-.85,1.12),(s*.65,-1.11,1.46)], [.13,.095], M['dark'], parent=body)
    sphere(f'eye{s}', (s*.65,-1.13,1.48), (.17,.16,.17), M['eye'], parent=body)
    sphere(f'pupil{s}', (s*.65,-1.27,1.49), (.085,.055,.09), M['dark'], parent=body)
# Coral branches on the dorsal shell; deterministic placement and silhouette.
for i in range(9):
    t = i * 2.399963
    x, y = math.cos(t)*1.12, math.sin(t)*.67
    z = 1.34
    tip = (x+.14*math.cos(t), y+.12*math.sin(t), z+.43+(i%3)*.12)
    tube(f'coral{i}', [(x,y,z), (x,y,z+.21), tip], [.105,.08,.035], M['coral'], parent=body)
    tube(f'coral-fork{i}', [(x,y,z+.21),(x+.24*math.sin(t),y-.18*math.cos(t),z+.39)],
         [.07,.032], M['coral'], parent=body)
legs, arms, fingers = [], [], []
for s in (-1, 1):
    for i in range(4):
        y = -.58+i*.43
        joint = empty(f'leg{s}_{i}', (s*1.22,y,.65), root)
        bpy.context.view_layer.update()
        knee = (s*(2.02+i*.09),y+.13,.92)
        end = (s*(2.58+i*.10),y+.25,.12)
        tube(f'leg-upper{s}_{i}', [(s*1.22,y,.65),knee], [.17,.115], M['shell'], parent=joint)
        tube(f'leg-lower{s}_{i}', [knee,end], [.13,.045], M['dark'], parent=joint)
        sphere(f'foot{s}_{i}', end, (.12,.10,.12), M['shell'], parent=joint)
        legs.append((joint,s,i))
    arm = empty(f'arm{s}', (s*1.12,-.68,.78), root)
    bpy.context.view_layer.update()
    tube(f'claw-arm{s}', [(s*1.12,-.68,.78),(s*2.0,-1.0,.95),(s*2.45,-1.45,.76)], [.24,.22,.18], M['shell'], parent=arm)
    sphere(f'claw-palm{s}', (s*2.48,-1.56,.78), (.50,.48,.32), M['shell'], parent=arm)
    arms.append((arm,s))
    for k in (-1,1):
        finger = empty(f'finger{s}_{k}', (s*2.48+k*.24,-1.83,.79), arm)
        bpy.context.view_layer.update()
        x = s*2.48+k*.24
        tube(f'claw-finger{s}_{k}', [(x,-1.83,.79),(x+k*.12,-2.15,.80),(x-k*.16,-2.43,.78)], [.21,.14,.04], M['shell'], parent=finger)
        fingers.append((finger,k))
root.scale = (R['model']['rootScale'],)*3


def pose(phase, wind):
    for joint,s,i in legs:
        joint.rotation_euler.z = s*.12*math.sin(phase+i*math.pi+s*math.pi/2)*math.sin(phase/2)**2
    for arm,s in arms:
        arm.rotation_euler.z = s*(-.26*wind+.05*math.sin(phase))
    for finger,k in fingers:
        finger.rotation_euler.z = -k*.24*wind


build(R)
run(a, root, pose)
