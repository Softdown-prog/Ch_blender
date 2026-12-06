"""Grifo dos Cumes: corpo leonino, cabeça de águia e penas prateadas."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import *

R=recipe('summit-griffin')
a=parse_args(R['render']['resolution'],R['render']['samples'])
M=materials(R)
root=empty('root',(0,0,0))
torso=empty('torso',(0,0,1.05),root)
head=empty('head',(0,-1.0,2.03),torso)
wings={s:empty(f'wing{s}',(s*.45,-.2,1.6),torso) for s in (-1,1)}
tail=empty('tail',(0,1.05,1.0),torso)

def plume(name,base,tip,width,material,parent):
    """Pena curva com seção lenticular, ponta afilada e nervura em relevo."""
    start,end=Vector(base),Vector(tip)
    mid=start.lerp(end,.48)
    cross=Vector((end.y-start.y,start.x-end.x,0)).normalized()*width
    verts=[];faces=[]
    sections=((0,.22),(.18,.75),(.42,1),(.68,.84),(.88,.44),(1,.015))
    for t,spread in sections:
        center=start.lerp(end,t)+Vector((0,0,.055*math.sin(math.pi*t)))
        for q in (-1,-.55,0,.55,1):
            ridge=.035*(1-q*q)*math.sin(math.pi*t)
            verts.append(tuple(center+cross*(spread*q)+Vector((0,0,ridge))))
    for row in range(len(sections)-1):
        for col in range(4):
            k=row*5+col;faces.append((k,k+1,k+6,k+5))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    for polygon in mesh.polygons:polygon.use_smooth=True
    ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob);mesh.materials.append(material)
    ob.modifiers.new('featherThickness','SOLIDIFY').thickness=.014
    bpy.context.view_layer.update();P(ob,parent)
    tube(name+'Shaft',[tuple(start),tuple(mid+Vector((0,0,.098))),tuple(end)],
         [.014,.011,.004],M['shaft'],parent=parent)

merge('lionBody',[sphere('chest',(0,-.35,1.15),(.6,.8,.68),M['fur']),
                  sphere('haunch',(0,.65,1.0),(.6,.72,.5),M['fur'])],M['fur'],parent=torso,voxel=.045)
sphere('breast',(0,-.78,1.45),(.48,.35,.6),M['feather'],parent=torso)
tube('neck',[(0,-.7,1.55),(0,-.98,1.9),(0,-1.13,2.2)],[.4,.33,.3],M['feather'],parent=head)
sphere('eagleSkull',(0,-1.18,2.31),(.34,.41,.35),M['feather'],parent=head)
cone('beak',(0,-1.66,2.27),.21,.045,.6,M['gold'],rot=(math.pi/2+.2,0,0),parent=head,verts=10,flat=False)
cone('hook',(0,-1.9,2.14),.1,0,.28,M['gold'],parent=head,rot=(math.pi,0,0),verts=8,flat=False)
for side in (-1,1):
    sphere(f'eyeSocket{side}',(side*.29,-1.39,2.4),(.11,.09,.09),M['dark'],parent=head)
    sphere(f'eye{side}',(side*.335,-1.42,2.4),(.065,.06,.055),M['eye'],parent=head)
    sphere(f'pupil{side}',(side*.373,-1.435,2.4),(.016,.022,.043),M['dark'],parent=head)
    sphere(f'beakNostril{side}',(side*.105,-1.7,2.34),(.026,.037,.02),M['dark'],parent=head)
    sphere(f'brow{side}',(side*.25,-1.42,2.5),(.13,.13,.06),M['feather'],parent=head)
    # Penas de voo sobrepostas, separadas da massa do corpo e presas à asa.
    sphere(f'wingCover{side}',(side*.95,-.03,1.8),(.75,.35,.2),M['feather'],parent=wings[side],rot=(0,side*-.25,0))
    for k in range(9):
        x=side*(.72+k*.19);y=.12+k*.06;z=1.86+k*.07
        plume(f'flightFeather{side}{k}',(x,y-.39,z+.05),(x+side*.11,y+.7+k*.02,z-.04),.135,
              M['primary'] if k>4 else M['feather'],wings[side])
    for k in range(7):
        x=side*(.68+k*.2);y=-.06+k*.055;z=2.01+k*.065
        plume(f'coverFeather{side}{k}',(x,y-.32,z),(x+side*.06,y+.3,z-.035),.16,
              M['feather'] if k%2 else M['edge'],wings[side])
    for k in range(5):
        cone(f'neckFeather{side}{k}',(side*.27,-.91,1.68+k*.13),.1,0,.28,M['feather'],parent=head,rot=(.35,side*.3,0),flat=False)
    for row in range(3):
        for k in range(4):
            angle=side*(.35+k*.33)
            x=.36*math.sin(angle);y=-1.0-.28*math.cos(angle);z=1.7+row*.16
            cone(f'ruff{side}_{row}_{k}',(x,y,z),.075,0,.23,M['feather'] if row%2 else M['edge'],
                 parent=head,rot=(math.pi-.25,side*.22,0),flat=False)
front={'top_y':-.62,'top_z':1.05,'knee_y':-.7,'knee_z':.52,'paw_y':-.77}
back={'top_y':.68,'top_z':1.0,'knee_y':.87,'knee_z':.5,'paw_y':.73}
SH,HP,KN=quad_legs(root,.42,front,back,M['fur'],M['gold'],up=(.18,.14,.12),lo=(.1,.08,.07),paw=(.16,.26,.09))
tube('lionTail',[(0,1.02,1.0),(.22,1.56,.8),(.48,2.0,1.0),(.35,2.2,1.45)],[.1,.08,.06,.045],M['fur'],parent=tail)
sphere('tailTuft',(.35,2.2,1.52),(.16,.15,.25),M['edge'],parent=tail)
locks(tail,[(.27,2.19,1.56),(.41,2.18,1.56),(.35,2.25,1.5)],M['primary'],L=.19,r=.05,seed=41)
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
