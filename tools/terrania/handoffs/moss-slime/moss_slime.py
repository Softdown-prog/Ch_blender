"""Slime de Musgo em 3D (ADR 0241, lote 3 do Centro). Números (escala, materiais, registro) em recipes/moss-slime.recipe.json.

    python scripts/sprites3d/moss_slime.py -- /tmp/slime 384 48 all
    python scripts/sprites3d/build_atlas.py /tmp/slime public/creatures/moss-slime.png 128 palette
Teste de um quadro: ... -- /tmp/slime 288 32 test <yaw> <preparo 0..1> <fase em graus>
Gota de gel verde translúcida com um núcleo escuro, bolhas e detritos por dentro, tufos e placas de musgo nas costas, dois olhos úmidos com pálpebra e uma poça que se espalha embaixo.
Anda aos pulinhos: achata ao pousar e estica ao saltar (a fase do ciclo); parada só respira. Preparo: encolhe para trás e abre a boca escura com um fio de gel.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

R = recipe('moss-slime')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
GEL, CORE, BUBBLE, PUDDLE, MOSS, MOSSL, MOSSD, EYE, PUPIL, MOUTH, TONGUE, GLINT = (M[k] for k in ('gel', 'core', 'bubble', 'puddle', 'moss', 'mossl', 'mossd', 'eye', 'pupil', 'mouth', 'tongue', 'glint'))

RX, RY, RZ = 1.0, .92, .78                              # a gota (semieixos), de frente para -Y

root = empty('root', (0, 0, 0))
body = empty('body', (0, 0, 0), root)
jaw = empty('jaw', (0, -RY * .82, RZ * .62), body)
bpy.context.view_layer.update()

# a poça: disco achatado e irregular, fica no chão (não encolhe com o pulo)
pud = merge('puddle', [sphere('p1', (0, 0, .015), (1.45, 1.32, .045), PUDDLE, sub=4), sphere('p2', (.6, .4, .015), (.8, .7, .04), PUDDLE, sub=3),
                       sphere('p3', (-.7, -.3, .015), (.7, .62, .04), PUDDLE, sub=3)], PUDDLE, parent=root, voxel=.035, disp=(.03, .6))

# o corpo de gel: gota larga e baixa, mais cheia atrás; a pele de gel é uma casca por cima do núcleo escuro
merge('gel', [sphere('g1', (0, 0, RZ), (RX, RY, RZ), GEL, sub=5), sphere('g2', (0, .12, RZ * .55), (RX * 1.05, RY * 1.05, RZ * .6), GEL, sub=4),
              sphere('g3', (.12, .18, RZ * .95), (RX * .7, RY * .6, RZ * .75), GEL, sub=4)], GEL, parent=body, voxel=.028, disp=(.02, .8))
sphere('core', (.15, .05, RZ * .72), (.46, .4, .34), CORE, sub=4, parent=body)                       # núcleo escuro
for k, (x, y, z, r) in enumerate(((-.38, -.3, .95, .09), (.35, -.2, .62, .07), (-.12, .3, .5, .08), (.5, .22, 1.0, .06), (-.55, .1, .55, .06), (.05, -.1, 1.15, .05), (.28, .4, .78, .05))):
    sphere(f'bub{k}', (x, y, z), (r, r, r), BUBBLE, sub=2, parent=body)                              # bolhas
for k, (x, y, z, w) in enumerate(((-.2, .15, .66, .13), (.32, -.05, .8, .1), (-.5, -.1, .72, .09), (.12, .32, .88, .11))):
    sphere(f'det{k}', (x, y, z), (w, w * .35, w * .28), CORE, sub=2, parent=body, rot=(0, k * .9, k * 1.7))   # detritos em suspensão

# musgo: placas achatadas nas costas e tufos de lâminas
for k, (x, y, z, r) in enumerate(((-.3, .35, 1.4, .34), (.38, .22, 1.34, .28), (.0, .5, 1.2, .3), (-.62, .05, 1.2, .22), (.6, .45, 1.0, .2), (.05, .05, 1.52, .26))):
    sphere(f'pl{k}', (x, y, z), (r, r * .92, r * .42), MOSSD if k % 2 else MOSS, sub=3, parent=body, disp=(.03, .12))
tufts = []
for k in range(26):
    ang = k * 2.399; rad = .1 + .52 * ((k * .618) % 1)
    x, y = math.cos(ang) * rad * .95, math.sin(ang) * rad * .85 + .15
    z = RZ * (1 + .93 * math.sqrt(max(1 - (x / RX) ** 2 - ((y - .05) / RY) ** 2, .02))) + .02
    tufts.append((x, y, z))
locks(body, tufts, MOSSL, L=.46, r=.06, seed=21, down=False)
locks(body, [(x * .8, y, z - .05) for x, y, z in tufts[::2]], MOSS, L=.3, r=.08, seed=22, down=False)
for k in range(5):                                                                                    # trevos pequenos entre os tufos
    x, y, z = tufts[k * 4]
    for j in range(3):
        sphere(f'tr{k}{j}', (x + math.cos(j * 2.1) * .07, y + math.sin(j * 2.1) * .07, z + .3), (.075, .075, .028), MOSSL, sub=2, parent=body)

# rosto: olhos úmidos na frente, pálpebra pesada, boca escura (a mandíbula é só uma sombra que abre)
for s_ in (-1, 1):
    ex, ey, ez = s_ * .34, -RY * .86, RZ * 1.0
    sphere(f'eye{s_}', (ex, ey, ez), (.18, .12, .2), EYE, sub=3, parent=body)
    sphere(f'pup{s_}', (ex + s_ * .01, ey - .08, ez - .01), (.075, .045, .105), PUPIL, sub=3, parent=body)
    sphere(f'gl{s_}', (ex - s_ * .045, ey - .11, ez + .07), (.032, .02, .032), GLINT, sub=2, parent=body)
    sphere(f'lid{s_}', (ex, ey + .01, ez + .12), (.2, .13, .09), GEL, sub=3, parent=body, rot=(0, s_ * -.22, 0))
mouth = sphere('mouth', (0, -RY * .9, RZ * .56), (.3, .1, .06), MOUTH, sub=3, parent=jaw)
tongue = sphere('tongue', (0, -RY * .86, RZ * .5), (.1, .12, .035), TONGUE, sub=2, parent=jaw)
drip = tube('drip', [(0, -RY * .93, RZ * .5), (0, -RY * .97, RZ * .38), (0, -RY * .96, RZ * .26)], [.028, .02, .035], GEL, parent=jaw, res=6)
bpy.context.view_layer.update()
build(R)


def pose(ph, wind=0.0):
    hop = math.sin(ph)                                              # +1 = no ar (esticado), -1 = pousando (achatado)
    sz = 1 + hop * .16 - wind * .26
    sxy = 1 - hop * .09 + wind * .1
    body.scale = (sxy, sxy, sz)
    body.location.z = max(0.0, hop) * .22
    body.rotation_euler.x = -wind * .2                              # encolhe para trás no preparo
    body.location.y = wind * .1
    pud.scale = (1 + wind * .1 + max(0.0, -hop) * .06, 1 + wind * .1 + max(0.0, -hop) * .06, 1)
    jaw.rotation_euler.x = wind * .75                               # a boca abre no golpe (mouth/tongue/drip seguem a mandíbula)
    jaw.scale = (1 + wind * .3, 1 + wind * .6, 1 + wind * 2.6)
    jaw.location.z = RZ * .62 - wind * .06


run(a, root, pose)
