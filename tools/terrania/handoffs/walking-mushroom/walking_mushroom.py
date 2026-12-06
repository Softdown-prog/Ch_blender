"""Cogumelo Andante em 3D (ADR 0241, lote 3 do Centro). Números (escala, materiais, registro) em recipes/walking-mushroom.recipe.json.

    python scripts/sprites3d/walking_mushroom.py -- /tmp/cogumelo 384 48 all
    python scripts/sprites3d/build_atlas.py /tmp/cogumelo public/creatures/walking-mushroom.png 160 palette
Teste de um quadro: ... -- /tmp/cogumelo 288 32 test <yaw> <preparo 0..1> <fase em graus>
Chapéu grande vermelho-tijolo com pintas cremes e as lamelas por baixo, caule gordo e creme com anéis de pele e um rosto sonolento (pálpebra pesada, boca pequena), dois pés curtos
sujos de terra que se alternam, e uma nuvem de esporos. Anda aos pulinhos (o corpo balança e os pés se revezam); parado só respira. Preparo do sopro: chapéu para trás, boca aberta e a nuvem cresce.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

R = recipe('walking-mushroom')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
CAP, CAPH, SPOT, GILL, STEM, STEMD, RING, FOOT, SOIL, EYE, PUPIL, LID, MOUTH, SPORE, GLINT = (M[k] for k in ('cap', 'caph', 'spot', 'gill', 'stem', 'stemd', 'ring', 'foot', 'soil', 'eye', 'pupil', 'lid', 'mouth', 'spore', 'glint'))

CAP_Z = 2.0                                                   # altura do centro do chapéu
root = empty('root', (0, 0, 0))
body = empty('body', (0, 0, 0), root)
CZ = 2.4
capp = empty('capp', (0, 0, CZ), body)
jaw = empty('jaw', (0, -.66, .9), body)
foot = {s_: empty(f'foot{s_}', (s_ * .5, -.05, .0), root) for s_ in (-1, 1)}
cloud = empty('cloud', (0, -.85, 2.0), body)
bpy.context.view_layer.update()

# caule: gordo, mais largo embaixo, com anéis de pele e fibras verticais
merge('stem', [sphere('s1', (0, 0, 1.0), (.78, .72, 1.05), STEM, sub=4), sphere('s2', (0, 0, .66), (.9, .82, .55), STEM, sub=4), sphere('s3', (0, 0, 1.75), (.62, .58, .6), STEM, sub=3)],
      STEM, parent=body, voxel=.03, disp=(.03, .5))
for k, z in enumerate((.7, 1.0, 1.4, 1.85)):
    sphere(f'rg{k}', (0, 0, z), (.82 - abs(z - .9) * .12, .76 - abs(z - .9) * .12, .035), STEMD, sub=3, parent=body, disp=(.01, .4))
for k in range(14):                                          # fibras do caule: nervuras finas de cima para baixo
    ang = k * math.pi * 2 / 14
    x, y = math.cos(ang) * .74, math.sin(ang) * .68
    if y > .1: continue
    cone(f'fib{k}', (x * .99, y * .99, 1.05), .018, .004, 1.2, STEMD, parent=body, verts=5, flat=False)
# anel de pele logo abaixo do chapéu (a saia)
sphere('skirt', (0, 0, CZ - .12), (.74, .68, .07), RING, sub=4, parent=body)
sphere('skirt2', (0, 0, CZ - .2), (.66, .61, .06), STEMD, sub=3, parent=body)

# chapéu: cúpula larga e baixa, borda arredondada; pintas de creme sobre a cúpula
merge('cap', [sphere('c1', (0, 0, CZ), (1.35, 1.27, .74), CAP, sub=5), sphere('c2', (0, 0, CZ - .12), (1.4, 1.3, .28), CAP, sub=4)], CAP, parent=capp, voxel=.03, disp=(.03, .6))
sphere('caph', (-.25, -.15, CZ + .26), (.82, .74, .46), CAPH, sub=4, parent=capp)                          # brilho de cima (tom mais claro, sem pintura)
for k, (x, y, r) in enumerate(((-.42, -.36, .2), (.45, -.25, .17), (.05, -.7, .14), (-.74, .1, .15), (.74, .2, .13), (.1, .4, .22), (-.27, .76, .12), (.4, .78, .12), (-.05, -.1, .15))):
    z = CZ + .74 * math.sqrt(max(1 - (x / 1.35) ** 2 - (y / 1.27) ** 2, .02)) - .02
    sphere(f'sp{k}', (x, y, z), (r, r * .95, r * .3), SPOT, sub=3, parent=capp, disp=(.012, .3))
# lamelas por baixo: disco claro e escuro com nervuras que saem do centro
sphere('gillbase', (0, 0, CZ - .2), (1.24, 1.16, .09), GILL, sub=4, parent=capp)
for k in range(30):
    ang = k * math.pi * 2 / 30
    cone(f'gl{k}', (math.cos(ang) * .68, math.sin(ang) * .63, CZ - .27), .035, .0, 1.22, STEMD, rot=(math.pi / 2, 0, ang + math.pi / 2), parent=capp, verts=4, flat=True)
sphere('rim', (0, 0, CZ - .14), (1.35, 1.27, .12), CAPH, sub=4, parent=capp)

# rosto no caule (frente = -Y): olhos sonolentos com pálpebra, bochechas, boca que abre no sopro
for s_ in (-1, 1):
    ex, ey, ez = s_ * .3, -.66, 1.12
    sphere(f'eye{s_}', (ex, ey, ez), (.17, .1, .15), EYE, sub=3, parent=body)
    sphere(f'pu{s_}', (ex + s_ * .01, ey - .07, ez - .02), (.07, .04, .08), PUPIL, sub=3, parent=body)
    sphere(f'gl{s_}', (ex - s_ * .04, ey - .09, ez + .04), (.025, .018, .025), GLINT, sub=2, parent=body)
    sphere(f'lid{s_}', (ex, ey - .01, ez + .075), (.2, .11, .09), LID, sub=3, parent=body, rot=(0, s_ * -.2, 0))
    sphere(f'ch{s_}', (s_ * .5, -.6, .92), (.16, .06, .1), RING, sub=3, parent=body)
mouth = sphere('mouth', (0, -.7, .9), (.12, .06, .06), MOUTH, sub=3, parent=jaw)

# pés curtos e sujos de terra; torrões e fios de raiz ao redor da base
for s_ in (-1, 1):
    f_ = foot[s_]
    sphere(f'ft{s_}', (s_ * .5, -.12, .2), (.4, .58, .24), FOOT, sub=3, parent=f_)
    sphere(f'so{s_}', (s_ * .5, .16, .11), (.34, .4, .14), SOIL, sub=3, parent=f_, disp=(.03, .15))
    for j in range(3):
        sphere(f'to{s_}{j}', (s_ * .5 + (j - 1) * .2, -.58, .07), (.075, .06, .05), SOIL, sub=2, parent=f_)

# nuvem de esporos: bolinhas emissivas; só crescem no preparo
SP = []
for k in range(22):
    ang = k * 2.4; rr = .15 + .75 * ((k * .37) % 1); zz = ((k * .53) % 1)
    SP.append(sphere(f'spore{k}', (math.cos(ang) * rr, math.sin(ang) * rr * .6 - 1.05, zz * .8 + 1.0), (.05, .05, .05), SPORE, sub=2, parent=cloud))
bpy.context.view_layer.update()
build(R)


def pose(ph, wind=0.0):
    standing = (ph == 0.0 and wind == 0.0)
    bob = 0.0 if standing else abs(math.sin(ph)) * .12
    body.location.z = bob
    body.rotation_euler.y = 0.0 if standing else math.sin(ph) * .06                 # balança de um lado para o outro a cada passo
    body.rotation_euler.x = -wind * .12
    capp.rotation_euler.x = -wind * .3
    capp.location.z = CZ + wind * .07
    jaw.rotation_euler.x = wind * .5
    jaw.scale = (1 + wind * .6, 1 + wind * 1.0, 1 + wind * 3.0)
    for s_, f_ in foot.items():
        off = math.pi if s_ > 0 else 0.0
        stp = 0.0 if standing else math.sin(ph + off)
        f_.location = (s_ * (.05 * 0), -.0 + (0.0 if standing else math.cos(ph + off) * .22), max(0.0, stp) * .2)
        f_.rotation_euler.x = -max(0.0, stp) * .35
    sw = wind                                                                       # nuvem de esporos: bolinhas do tamanho zero a cheio
    for sph in SP:
        sph.scale = (sw, sw, sw)
    cloud.location = (0, -.85 - wind * .3, 2.0 + wind * .1)


run(a, root, pose)
