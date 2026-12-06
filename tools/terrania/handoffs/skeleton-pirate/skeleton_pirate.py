"""Pirata Esqueleto do Leste: candidato procedural, estúdio canônico Terrania.
No kit fixado: python scripts/sprites3d/skeleton_pirate.py -- /tmp/pirate 432 64 all
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

R = recipe('skeleton-pirate')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
B, D, N, G, T, L, S, E, A, H, F = (M[k] for k in
    ('bone','socket','navy','gold','red','leather','steel','eye','algae','barnacle','flower'))
root = empty('root', (0,0,0))
torso = empty('torso', (0,0,1.23), root)
head = empty('head', (0,0,2.53), torso)
hip, knee, shoulder, elbow, grip = {}, {}, {}, {}, {}
for s in (-1,1):
    hip[s] = empty(f'hip{s}', (s*.22,0,1.22), root)
    knee[s] = empty(f'knee{s}', (s*.24,0,.66), hip[s])
    shoulder[s] = empty(f'shoulder{s}', (s*.52,0,2.19), torso)
    elbow[s] = empty(f'elbow{s}', (s*.62,0,1.69), shoulder[s])
    grip[s] = empty(f'grip{s}', (s*.65,-.02,1.18), elbow[s])

def panel(name, verts, material, parent, thickness=.045):
    """Model a cloth or blade surface with actual thickness, not a billboard."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [tuple(range(len(verts)))])
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    md = ob.modifiers.new('thickness','SOLIDIFY'); md.thickness = thickness
    md = ob.modifiers.new('edge','BEVEL'); md.width=.018; md.segments=2
    bpy.context.view_layer.update()
    return P(ob,parent)

def line(name, points, radius, mat, parent):
    return tube(name,points,[radius]*len(points),mat,parent=parent)

# Exposed spinal column, open rib cage, collarbones and pelvis.
for i in range(10):
    z=1.27+i*.106
    sphere(f'vertebra{i}',(0,.08,z),(.115,.12,.075),B,sub=2,parent=torso)
for i in range(5):
    z=2.09-i*.145; w=.45-i*.035
    for s in (-1,1):
        line(f'rib{i}_{s}',[(s*.07,.12,z),(s*w,.06,z-.06),
             (s*w,-.17,z-.11),(s*.18,-.29,z-.10)],.048,B,torso)
line('sternum',[(0,-.27,2.12),(0,-.31,1.89),(0,-.26,1.64)],.064,B,torso)
for s in (-1,1):
    line(f'clavicle{s}',[(0,-.13,2.20),(s*.3,-.15,2.26),(s*.52,0,2.20)],.067,B,torso)
    sphere(f'pelvis{s}',(s*.18,0,1.28),(.22,.18,.18),B,sub=3,parent=torso)

# Legs, boots, upper sleeves, forearm bones and finger joints.
for s in (-1,1):
    x=s*.24
    line(f'femur{s}',[(s*.22,0,1.22),(x,0,.94),(x,0,.66)],.082,B,hip[s])
    sphere(f'kneecap{s}',(x,-.035,.66),(.12,.105,.115),B,sub=3,parent=knee[s])
    for off in (-.05,.05):
        line(f'shin{s}_{off}',[(x+off,0,.65),(x+off,0,.44),(x+off,0,.29)],.044,B,knee[s])
    sphere(f'bootshaft{s}',(x,0,.24),(.19,.18,.25),L,sub=3,parent=knee[s])
    sphere(f'boot{s}',(x,-.105,.12),(.19,.30,.12),L,sub=3,parent=knee[s])
    sphere(f'sole{s}',(x,-.11,.045),(.20,.31,.045),D,sub=2,parent=knee[s])
    cyl(f'bootcuff{s}',(x,0,.43),.207,.105,L,parent=knee[s],verts=20)
    sphere(f'bootbuckle{s}',(x,-.19,.33),(.079,.032,.056),G,sub=2,parent=knee[s])
    sphere(f'sleeve{s}',(s*.54,0,2.04),(.24,.24,.28),N,sub=3,parent=shoulder[s])
    line(f'upperarm{s}',[(s*.52,0,2.19),(s*.58,0,1.95),(s*.62,0,1.69)],.079,B,shoulder[s])
    sphere(f'elbowjoint{s}',(s*.62,0,1.69),(.10,.10,.11),B,sub=2,parent=elbow[s])
    for off in (-.055,.055):
        line(f'forearm{s}_{off}',[(s*.62+off,0,1.69),(s*.65+off,0,1.43),(s*.65+off,0,1.24)],.045,B,elbow[s])
    cyl(f'cuff{s}',(s*.65,0,1.30),.15,.15,N,parent=elbow[s],verts=20)
    cyl(f'cuffgold{s}',(s*.65,0,1.23),.152,.035,G,parent=elbow[s],verts=20)
    sphere(f'palm{s}',(s*.65,-.015,1.15),(.105,.083,.125),B,sub=3,parent=grip[s])
    for i in range(4):
        dx=(i-1.5)*.052
        pts=[(s*.65+dx,-.025,1.13),(s*.65+dx,-.055,1.02),(s*.65+dx,-.12,1.06 if s==-1 else .97)]
        line(f'finger{s}_{i}',pts,.025,B,grip[s])
    line(f'thumb{s}',[(s*.65-s*.075,-.02,1.17),(s*.65-s*.13,-.08,1.10),(s*.65-s*.085,-.13,1.08)],.032,B,grip[s])

# Ragged open navy coat, gold lapels, rear tails (real depth).
for s in (-1,1):
    panel(f'coatfront{s}',[(s*.15,-.20,2.22),(s*.51,-.15,2.24),
      (s*.54,-.09,1.63),(s*.43,-.16,1.15),(s*.25,-.28,1.28),
      (s*.31,-.28,1.73)],N,torso,.08)
    line(f'lapel{s}',[(s*.15,-.24,2.22),(s*.31,-.32,1.73),
      (s*.25,-.32,1.28)],.035,G,torso)
    panel(f'coatside{s}',[(s*.49,-.12,2.13),(s*.50,.20,2.13),
      (s*.43,.29,1.22),(s*.51,.26,.76),(s*.32,.16,.95),
      (s*.37,-.11,1.18)],N,torso,.07)
    for i in range(3):
        sphere(f'button{s}_{i}',(s*.40,-.225,1.84-i*.19),(.045,.028,.045),G,sub=2,parent=torso)
    panel(f'coattail{s}',[(s*.02,.28,2.11),(s*.48,.25,2.18),
      (s*.42,.33,1.35),(s*.54,.44,.53),(s*.32,.45,.68),
      (s*.23,.43,.46),(s*.14,.36,.82),(s*.02,.32,1.27)],N,torso,.06)
    line(f'tailtrim{s}',[(s*.42,.37,1.35),(s*.46,.44,.91),(s*.52,.47,.58)],.025,G,torso)
cyl('sash',(0,0,1.26),.39,.16,T,parent=torso,verts=28,scale=(1,.76,1))
cyl('belt',(0,0,1.32),.40,.085,L,parent=torso,verts=28,scale=(1,.80,1))
sphere('buckle',(0,-.34,1.32),(.125,.04,.08),G,sub=2,parent=torso)
panel('sash_tail',[(.13,-.30,1.27),(.36,-.27,1.25),(.44,-.29,.51),
    (.29,-.32,.60),(.21,-.30,.40),(.12,-.32,.87)],T,torso)
line('cheststrap',[(-.37,-.18,2.14),(-.15,-.34,1.90),(.14,-.35,1.64),(.36,-.21,1.32)],.065,L,torso)
sphere('strapbuckle',(-.10,-.39,1.87),(.09,.035,.10),G,sub=2,parent=torso)
sphere('pouch',(-.43,-.08,1.12),(.15,.12,.19),L,sub=3,parent=torso)
cyl('compass',(-.27,-.36,1.08),.105,.045,G,rot=(math.pi/2,0,0),parent=torso)
sphere('compassface',(-.27,-.39,1.08),(.075,.018,.075),B,sub=2,parent=torso)
for i in range(3):
    pts=[(-.43+.13*math.cos(t*math.tau/16),-.12+i*.045,.99+.23*math.sin(t*math.tau/16)) for t in range(17)]
    line(f'rope{i}',pts,.023,H,torso)

# Skull: sockets, cheekbones, separate jaw, individual teeth, bandana.
line('neck',[(0,0,2.13),(0,0,2.35),(0,0,2.56)],.10,B,torso)
sphere('cranium',(0,0,2.78),(.36,.31,.38),B,sub=4,parent=head)
sphere('face',(0,-.19,2.64),(.29,.17,.25),B,sub=3,parent=head)
for s in (-1,1):
    sphere(f'socket{s}',(s*.145,-.326,2.78),(.116,.045,.107),D,sub=3,parent=head,rot=(0,s*.12,0))
    sphere(f'glow{s}',(s*.145,-.365,2.78),(.054,.027,.056),E,sub=3,parent=head)
    sphere(f'cheek{s}',(s*.235,-.25,2.60),(.10,.11,.075),B,sub=3,parent=head)
    line(f'brow{s}',[(s*.055,-.33,2.87),(s*.145,-.36,2.91),(s*.255,-.29,2.89)],.045,B,head)
    line(f'jaw{s}',[(s*.24,-.10,2.65),(s*.23,-.21,2.43),(s*.12,-.28,2.40),(0,-.28,2.42)],.060,B,head)
sphere('nose',(0,-.351,2.64),(.052,.029,.067),D,sub=2,parent=head)
for i in range(7):
    x=(i-3)*.064; y=-.345+.06*(abs(x)/.20)**2
    sphere(f'uppertooth{i}',(x,y,2.53),(.032,.04,.055),B,sub=2,parent=head)
    sphere(f'lowertooth{i}',(x,y+.02,2.45),(.030,.035,.045),B,sub=2,parent=head)
cyl('bandana',(0,0,2.98),.357,.12,T,parent=head,verts=32,scale=(1,.90,1))
panel('bandanatail',[(-.29,.10,2.98),(-.35,.16,2.91),(-.76,.24,2.68),
    (-.60,.23,2.70),(-.72,.26,2.55),(-.43,.18,2.74)],T,head)

# Tricorne: three rising corners, thick crown and continuous gold edging.
cyl('hatcrown',(0,0,3.11),.35,.24,N,parent=head,verts=32,scale=(1,.90,1))
verts=[]; rim=[]
for i in range(48):
    t=math.tau*i/48
    lobe=(1+math.cos(3*(t+math.pi/2)))/2
    radius=.50+.17*lobe
    verts.append((.33*math.cos(t),.30*math.sin(t),3.08))
    rim.append((radius*math.cos(t),radius*.79*math.sin(t),3.12+.25*lobe))
mesh=bpy.data.meshes.new('tricorne')
mesh.from_pydata(verts+rim,[],[(i,(i+1)%48,(i+1)%48+48,i+48) for i in range(48)])
mesh.update()
hat=bpy.data.objects.new('tricorne',mesh); bpy.context.scene.collection.objects.link(hat)
hat.data.materials.append(N)
md=hat.modifiers.new('felt','SOLIDIFY'); md.thickness=.055
bpy.context.view_layer.update(); P(hat,head)
line('hat_gold_edge',rim+[rim[0]],.026,G,head)
line('anchor_stem',[(0,-.43,3.16),(0,-.43,3.30)],.022,G,head)
line('anchor_flukes',[(-.10,-.43,3.22),(-.065,-.45,3.16),(0,-.45,3.15),(.065,-.45,3.16),(.10,-.43,3.22)],.018,G,head)
line('anchor_cross',[(-.06,-.43,3.25),(.06,-.43,3.25)],.016,G,head)
for i in range(5):
    t=i*math.tau/5
    sphere(f'flowerpetal{i}',(-.39+.075*math.cos(t),-.26,3.22+.075*math.sin(t)),(.064,.038,.064),F,sub=2,parent=head)
sphere('flowercenter',(-.39,-.30,3.22),(.035,.025,.035),G,sub=2,parent=head)
for i in range(3):
    line(f'leaf{i}',[(-.36,-.18,3.23),(-.52-i*.06,-.15,3.30+i*.03),(-.60-i*.06,-.13,3.36+i*.03)],.035,A,head)

# Curved cutlass, in anatomical right hand (-X when facing -Y).
hand=grip[-1]
cyl('sabre_hilt',(-.65,-.055,1.15),.047,.25,L,parent=hand,verts=12)
line('sabre_guard',[(-.51,-.05,1.28),(-.76,-.05,1.28),(-.82,-.05,1.16),(-.77,-.05,1.02),(-.65,-.05,1.02)],.042,G,hand)
panel('sabre_blade',[(-.59,-.055,1.29),(-.71,-.055,1.29),(-.80,-.055,1.67),
    (-.93,-.055,1.98),(-1.11,-.055,2.24),(-.87,-.055,2.12),(-.72,-.055,1.91),
    (-.64,-.055,1.62)],S,hand,.065)
line('sabre_edge',[(-.71,-.065,1.31),(-.80,-.065,1.67),(-.93,-.065,1.98),(-1.11,-.065,2.24)],.017,H,hand)
# Deterministic marine encrustations, asymmetric and attached to moving parts.
for parent, x,y,z in [(shoulder[-1],-.54,-.10,2.22),(head,.46,-.11,3.20),
                     (knee[1],.24,-.15,.43),(torso,.40,.26,.82),(hand,-.82,-.10,1.81)]:
    for i in range(4):
        dx=(i%2)*.075-.04; dz=(i//2)*.07
        sphere(f'barnacle_{parent.name}_{i}',(x+dx,y,z+dz),(.06,.046,.058),H,sub=2,parent=parent)
        sphere(f'barnaclehole_{parent.name}_{i}',(x+dx,y-.041,z+dz),(.022,.014,.022),D,sub=2,parent=parent)
    line(f'algae_{parent.name}',[(x,y,z),(x-.04,y-.015,z-.16),(x+.03,y,z-.28)],.029,A,parent)

root.scale=(R['model']['rootScale'],)*3
build(R)

def pose(ph, wind=0.0):
    q=math.sin(ph)
    torso.rotation_euler=(.04*abs(q)-.10*wind,0,.06*q)
    head.rotation_euler=(0,0,-.045*q)
    for s in (-1,1):
        step=s*q
        hip[s].rotation_euler=(.43*step,0,0)
        knee[s].rotation_euler=(max(0,-step)*.65,0,0)
        shoulder[s].rotation_euler=(-.30*step,0,-s*.14)
        elbow[s].rotation_euler=(-.20-max(0,step)*.22,0,0)
        grip[s].rotation_euler=(0,0,0)
    shoulder[-1].rotation_euler.x=-.29+.18*q-1.05*wind
    elbow[-1].rotation_euler.x=-.68+.32*wind
    grip[-1].rotation_euler.x=.30-(shoulder[-1].rotation_euler.x+elbow[-1].rotation_euler.x)-.75*wind
    shoulder[1].rotation_euler.x=-.15-.27*q+.15*wind

run(a,root,pose)
