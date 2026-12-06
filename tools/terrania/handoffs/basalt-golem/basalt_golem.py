"""Golem de Basalto: placas vulcânicas, fissuras verdes, punho direito ativo."""
import math
from kit import *

R = recipe('basalt-golem')
a = parse_args(R['render']['resolution'], R['render']['samples'])
M = materials(R)
root = empty('root', (0, 0, 0))
torso = empty('torso', (0, 0, 1.5), root)
head = empty('head', (0, -.35, 2.75), torso)
hips = {s:empty(f'hip{s}', (s*.5, 0, .9), root) for s in (-1,1)}
arms = {s:empty(f'arm{s}', (s*1.05, 0, 2.2), torso) for s in (-1,1)}
elbows = {s:empty(f'elbow{s}', (s*1.3, -.18, 1.45), arms[s]) for s in (-1,1)}

def rock(name, loc, scale, parent, material='basalt', rotation=(0,0,0)):
    return sphere(name, loc, scale, M[material], sub=2, parent=parent,
                  rot=rotation, flat=True, disp=(.035,.35))

rock('pelvis', (0,.1,.98), (.74,.65,.5), torso)
rock('chest', (0,.03,1.95), (.94,.72,.88), torso)
for i in range(4):
    z = 1.27+i*.32
    rock(f'chestPlate{i}', ((i%2-.5)*.1,-.64,z), (.69-i*.055,.18,.2), torso, 'edge', (0,.1,i*.07))
    tube(f'greenCrack{i}', [(-.35,-.83,z+.09),(-.12,-.85,z-.03),(.14,-.83,z+.04)], [.023]*3, M['rune'], parent=torso)
rock('skull', (0,-.32,2.87), (.57,.53,.53), head)
rock('brow', (0,-.79,2.99), (.51,.15,.12), head, 'edge')
rock('jaw', (0,-.66,2.57), (.4,.2,.15), head)
for s in (-1,1):
    sphere(f'eye{s}', (s*.22,-.85,2.87), (.11,.045,.065), M['eye'], parent=head)
    cone(f'headHorn{s}', (s*.43,-.21,3.37), .16,0,.45,M['edge'],parent=head,rot=(0,s*.3,0))
    rock(f'shoulder{s}', (s*1.03,0,2.27), (.51,.57,.51), arms[s], 'edge', (.12,s*.18,.2))
    rock(f'upperArm{s}', (s*1.25,-.1,1.82), (.32,.39,.48), arms[s])
    rock(f'forearm{s}', (s*1.34,-.25,1.13), (.36,.42,.45), elbows[s])
    rock(f'fist{s}', (s*1.36,-.42,.78), (.5,.53,.44), elbows[s], 'edge')
    for k in range(3):
        rock(f'knuckle{s}{k}', (s*1.36+(k-1)*.2,-.87,.82), (.12,.12,.14), elbows[s])
    rock(f'thigh{s}', (s*.5,0,.76), (.4,.41,.4), hips[s])
    rock(f'shin{s}', (s*.54,-.02,.39), (.33,.36,.35), hips[s], 'edge')
    rock(f'foot{s}', (s*.55,-.24,.18), (.43,.62,.22), hips[s])
    tube(f'armRune{s}', [(s*1.31,-.74,1.5),(s*1.49,-.83,1.12),(s*1.34,-.94,.85)], [.025]*3,M['rune'],parent=elbows[s])
    for k in range(3):
        cone(f'backRidge{s}{k}',(s*.48,.59,1.4+k*.5),.15,0,.4,M['edge'],parent=torso,rot=(.7,s*.3,0))
# Marca assimétrica, parte real do modelo: permite revisar a vista oeste.
rock('leftShoulderMoss',(-1.1,-.42,2.52),(.26,.15,.16),arms[-1],'moss')
root.scale = tuple(R['model']['rootScale']*axis for axis in R['model']['axisScale'])
build(R)

def pose(ph, wind=0):
    s = math.sin(ph)
    bend = 1-math.cos(ph)
    torso.rotation_euler.z = s*.035
    head.rotation_euler.z = -s*.025
    for side in (-1,1):
        hips[side].rotation_euler.x = side*s*.28
        hips[side].rotation_euler.y = side*bend*.055
        arms[side].rotation_euler.x = -side*s*.23 - wind*(1.15 if side==1 else .28)
        arms[side].rotation_euler.y = side*bend*.045
        elbows[side].rotation_euler.x = -wind*(.5 if side==1 else .12)

run(a,root,pose)
