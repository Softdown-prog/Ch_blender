"""Salamandra de Magma: pele vulcânica fissurada, quatro patas, cauda curva."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import *

R=recipe('magma-salamander')
a=parse_args(R['render']['resolution'],R['render']['samples'])
M=materials(R)
for key,spec in R['weathering'].items():
    nodes=M[key].node_tree.nodes;links=M[key].node_tree.links
    noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=spec['scale'];noise.inputs['Detail'].default_value=spec['detail']
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.23;ramp.color_ramp.elements[1].position=.78
    ramp.color_ramp.elements[0].color=(*spec['low'],1);ramp.color_ramp.elements[1].color=(*spec['high'],1)
    links.new(noise.outputs['Fac'],ramp.inputs['Fac']);links.new(ramp.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
root=empty('root',(0,0,0))
body=empty('body',(0,0,.5),root)
head=empty('head',(0,-1.05,.57),body)
jaw=empty('jaw',(0,-1.2,.45),head)
tail=empty('tail',(0,1.0,.5),body)
body_lobes=(('chest',(0,-.35,.56),(.56,.8,.38)),('belly',(0,.45,.5),(.52,.83,.32)))
merge('body',[sphere(name,center,scale,M['crust']) for name,center,scale in body_lobes],
      M['crust'],parent=body,voxel=.045,disp=(.025,.2))

def crust_surface(x,y):
    """Projeta as fissuras sobre os mesmos volumes que formam a crosta."""
    heights=[]
    for _,(cx,cy,cz),(rx,ry,rz) in body_lobes:
        inside=1-((x-cx)/rx)**2-((y-cy)/ry)**2
        if inside>=0:heights.append(cz+rz*math.sqrt(inside))
    if not heights:raise ValueError('Fissura fora da superfície da salamandra')
    return max(heights)

def on_crust(x,y,lift=0):
    spans=[rx*math.sqrt(1-((y-cy)/ry)**2) for _,(_,cy,_),(rx,ry,_) in body_lobes if abs(y-cy)<=ry]
    if not spans:raise ValueError('Fissura além da crosta')
    x=math.copysign(min(abs(x),max(spans)*.9),x)
    return x,y,crust_surface(x,y)+lift
sphere('skull',(0,-1.15,.63),(.5,.49,.26),M['crust'],parent=head)
sphere('muzzle',(0,-1.5,.55),(.4,.29,.15),M['crust'],parent=head)
sphere('lowerJaw',(0,-1.43,.42),(.37,.32,.08),M['dark'],parent=jaw)
for side in (-1,1):
    sphere(f'eyeSocket{side}',(side*.37,-1.35,.78),(.11,.115,.09),M['dark'],parent=head)
    sphere(f'eye{side}',(side*.405,-1.39,.79),(.073,.075,.06),M['eye'],parent=head)
    sphere(f'pupil{side}',(side*.45,-1.415,.79),(.012,.028,.047),M['dark'],parent=head)
    sphere(f'nostril{side}',(side*.2,-1.73,.6),(.045,.022,.024),M['dark'],parent=head)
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
        offset=.035*math.sin(k*2.1)
        path=[(side*.1,y),(side*.26,y+.065+offset),(side*.37,y-.025),(side*.46,y+.025+offset)]
        fault=[on_crust(x,yy) for x,yy in path]
        tube(f'faultBed{side}{k}',[(x,yy,zz-.012) for x,yy,zz in fault],
             [.034,.033,.03,.025],M['dark'],parent=body)
        tube(f'fissure{side}{k}',[(x,yy,zz+.017) for x,yy,zz in fault],
             [.02,.018,.016,.012],M['ember'],parent=body)
        if k%2==0:
            branch=[(side*.3,y+.02),(side*.4,y+.1),(side*.45,y+.14)]
            tube(f'lavaBranch{side}{k}',[on_crust(x,yy,.015) for x,yy in branch],
                 [.015,.012,.008],M['lava'],parent=body)
        sphere(f'crustPlate{side}{k}',(side*(.27+.02*(k%2)),y+.08,.86),(.15,.095,.048),
               M['edge'] if k%3==0 else M['crust'],sub=2,parent=body,flat=True,rot=(0,0,side*.15))
for side in (-1,1):
    path=[(side*(.22+.04*math.sin(i*1.7)),y) for i,y in enumerate((-.8,-.45,-.1,.25,.6,.9))]
    tube(f'connectedLava{side}',[on_crust(x,y,.016) for x,y in path],
         [.014]*len(path),M['lava'],parent=body)
for side in (-1,1):
    for k in range(4):
        sphere(f'cheekPlate{side}{k}',(side*(.32-k*.035),-1.05-k*.12,.78),(.085,.095,.055),
               M['edge'] if k==0 else M['crust'],sub=2,parent=head,flat=True)
    tube(f'jawHeat{side}',[(side*.32,-1.48,.48),(side*.2,-1.68,.49),(0,-1.77,.49)],
         [.012,.015,.01],M['lava'],parent=jaw)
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
