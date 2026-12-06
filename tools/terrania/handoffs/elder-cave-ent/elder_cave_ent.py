"""Ent Ancião da Gruta em 3D (ADR 0241, lote 3 do Centro; chefe da Masmorra das Raízes). Números (escala, materiais, registro) em recipes/elder-cave-ent.recipe.json.

    python scripts/sprites3d/elder_cave_ent.py -- /tmp/ent 576 48 all
    python scripts/sprites3d/build_atlas.py /tmp/ent public/creatures/elder-cave-ent.png 192 palette
Teste de um quadro: ... -- /tmp/ent 288 32 test <yaw> <preparo 0..1> <fase em graus>
Árvore velha de pé: tronco de casca em sulcos fundos com nós e uma faixa de musgo nos ombros, no peito um vão escuro com o Coração de Madeira aceso, duas pernas de raiz grossas de casco partido,
dois braços de galho de dedos de graveto, cabeça com sobrancelha pesada, olhos de brasa verde, nariz de nó, boca em fenda, barba de musgo e coroa de galhos com folhas.
Anda a passos pesados (pernas e braços em oposição); preparo do golpe: ergue os dois braços, levanta a perna da frente para o pisão e abre a boca.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
# --- helpers de madeira (scripts/sprites3d/wood.py do Terrania, embutidos: o bake do CH copia só kit.py e este arquivo) ---
import math
from mathutils import Matrix, Vector
from mathutils import Matrix, Vector


def adopt(ob, rig):
    """Prende a peça ao `rig` sem compensar o giro atual do root (o kit gira o root antes de chamar pose())."""
    ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4); return ob


def ik_knee(H, F, up_len, lo_len, bend=(0, 0, 1)):
    """Joelho de um membro de dois ossos que vai do quadril H ao pé F; `bend` é o lado para onde o joelho dobra. Devolve (joelho, pé alcançado)."""
    h = Vector(H); f = Vector(F); d = f - h
    dist = max(d.length, 1e-6)
    if dist > up_len + lo_len - .02: dist = up_len + lo_len - .02; f = h + d.normalized() * dist; d = f - h
    dirn = d.normalized(); z = Vector(bend); perp = (z - dirn * z.dot(dirn))
    perp = perp.normalized() if perp.length > 1e-6 else Vector((1, 0, 0))
    along = (up_len ** 2 - lo_len ** 2 + dist ** 2) / (2 * dist); height = math.sqrt(max(up_len ** 2 - along ** 2, 0))
    return h + dirn * along + perp * height, f


def limb(rig, parts, tag, H, F, up_len, lo_len, radii, bark, knot, claw=None, bend=(0, 0, 1), claw_n=2, twigs=None, claw_len=4.2):
    """Um membro de madeira (perna ou braço) de dois ossos com nó no joelho e, se `claw` for dado, uma garra de gravetos na ponta. `radii` = (topo, joelho, pé).
    Devolve o pé alcançado; as peças criadas entram na lista `parts` (o chamador as apaga na pose seguinte)."""
    K, Fr = ik_knee(H, F, up_len, lo_len, bend)
    Km = tuple((Vector(H) + K) / 2); Fm = tuple((K + Fr) / 2)
    parts.append(adopt(tube(f'up{tag}', [tuple(H), Km, tuple(K)], [radii[0], (radii[0] + radii[1]) / 2, radii[1]], bark, res=8), rig))
    parts.append(adopt(tube(f'lo{tag}', [tuple(K), Fm, tuple(Fr)], [radii[1], (radii[1] + radii[2]) / 2, radii[2]], bark, res=8), rig))
    parts.append(adopt(sphere(f'kn{tag}', tuple(K), (radii[1] * 1.25,) * 3, knot, sub=2, disp=(.025, .12)), rig))
    if claw:
        dirn = (Fr - K).normalized()
        side = dirn.cross(Vector((0, 1, 0))); side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        ln = radii[2] * claw_len
        for k in range(claw_n):
            off = (k - (claw_n - 1) / 2) * radii[2] * 1.7
            c_ = cone(f'cl{tag}{k}', tuple(Fr + side * off + dirn * ln * .35), radii[2] * .85, .0, ln, claw, verts=5, flat=False)
            c_.rotation_mode = 'QUATERNION'; c_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dirn + side * off * .6)
            parts.append(adopt(c_, rig))
    if twigs:
        for k in range(twigs):
            t = (k + 1) / (twigs + 1); P_ = Vector(K) + (Fr - K) * t
            parts.append(adopt(cone(f'tw{tag}{k}', tuple(P_ + Vector((0, 0, radii[1] * .6))), radii[1] * .3, .0, radii[1] * 3, claw or knot, rot=(.5 + k * .4, k * .9, 0), verts=4, flat=False), rig))
    return Fr


def clear(parts):
    for ob in parts: bpy.data.objects.remove(ob, do_unlink=True)
    parts.clear()

# --- fim dos helpers ---

R = recipe('elder-cave-ent')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
BARK, BARKL, BARKD, MOSS, MOSSL, LEAF, HEART, CAVITY, EYE, SOCKET, TOOTH, HOOF, TWIG, GLINT = (M[k] for k in ('bark', 'barkl', 'barkd', 'moss', 'mossl', 'leaf', 'heart', 'cavity', 'eye', 'socket', 'tooth', 'hoof', 'twig', 'glint'))

HIP_Z = 2.05
CHEST_Z = 3.4
HEAD_Z = 4.95
root = empty('root', (0, 0, 0))
rig = empty('rig', (0, 0, 0), root)
body = empty('body', (0, 0, 0), rig)
headp = empty('head', (0, 0, HEAD_Z), body)
jaw = empty('jaw', (0, -.5, HEAD_Z - .3), headp)
bpy.context.view_layer.update()

# tronco: quadril, barriga, peito largo, ombros; casca com relevo fundo
merge('trunk', [sphere('t0', (0, .02, HIP_Z + .1), (.85, .62, .5), BARK, sub=4), sphere('t1', (0, .0, HIP_Z + .75), (.98, .72, .85), BARK, sub=4),
                sphere('t2', (0, .02, CHEST_Z + .35), (1.08, .78, .9), BARK, sub=4), sphere('t3', (0, .0, CHEST_Z + 1.0), (1.12, .72, .5), BARK, sub=4),
                sphere('s1', (-1.0, .02, CHEST_Z + .95), (.4, .36, .38), BARK, sub=3), sphere('s2', (1.0, .02, CHEST_Z + .95), (.4, .36, .38), BARK, sub=3),
                sphere('bk', (0, .4, CHEST_Z), (.8, .5, 1.1), BARK, sub=3)], BARK, parent=body, voxel=.04, disp=(.1, .35))
PROF = ((HIP_Z - .3, .8, .58), (HIP_Z + .75, .98, .72), (CHEST_Z + .35, 1.06, .76), (CHEST_Z + 1.0, 1.08, .7), (CHEST_Z + 1.45, .8, .5))


def rad(z):
    for (z0, x0, y0), (z1, x1, y1) in zip(PROF, PROF[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0); return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    return PROF[-1][1:] if z > PROF[-1][0] else PROF[0][1:]


for k in range(13):                                          # sulcos fundos e retorcidos
    ang0 = math.radians(-110 + k * (360 / 13)); lean = (k % 3 - 1) * .5
    pts = []
    for j in range(8):
        z = HIP_Z - .25 + j * 2.7 / 7; rx, ry = rad(z); ang = ang0 + lean * j / 7 * 1.1
        pts.append((math.cos(ang) * rx * 1.0, math.sin(ang) * ry * 1.0 + .02, z))
    tube(f'gr{k}', pts, [.05, .07, .07, .065, .07, .06, .05, .03], BARKD, parent=body, res=6)
for k, (x, y, z, r) in enumerate(((-.62, -.5, HIP_Z + .7, .24), (.7, -.4, HIP_Z + 1.1, .2), (-.78, -.1, CHEST_Z + .3, .22), (.8, .1, CHEST_Z + .9, .2), (.05, .62, HIP_Z + 1.3, .3), (-.3, -.6, HIP_Z + .15, .15))):
    sphere(f'kno{k}', (x, y, z), (r, r * .8, r * .85), BARKL if k % 2 else BARKD, sub=3, parent=body, disp=(.03, .15))
# o vão do peito com o Coração de Madeira e as frestas que ele ilumina
sphere('cav', (0, -.66, CHEST_Z + .1), (.46, .14, .64), CAVITY, sub=4, parent=body)
sphere('rimc', (0, -.6, CHEST_Z + .1), (.6, .16, .8), BARKD, sub=4, parent=body)
sphere('cav2', (0, -.68, CHEST_Z + .1), (.45, .14, .63), CAVITY, sub=4, parent=body)
sphere('heart', (0, -.8, CHEST_Z + .1), (.28, .11, .34), HEART, sub=4, parent=body)
for k, ang in enumerate((0, 1.2, 2.4, 3.6, 4.8)):
    sphere(f'cr{k}', (math.cos(ang) * .36, -.82, CHEST_Z + .1 + math.sin(ang) * .5), (.05, .04, .22), HEART, sub=2, parent=body, rot=(0, ang, 0))
# musgo: faixa nos ombros e manchas
sphere('mband', (0, .0, CHEST_Z + 1.2), (1.12, .74, .22), MOSS, sub=4, parent=body, disp=(.05, .15))
for k, (x, y, z, r) in enumerate(((-.75, -.45, CHEST_Z + 1.25, .26), (.6, -.5, CHEST_Z + 1.2, .22), (.0, -.6, CHEST_Z + 1.1, .2), (-.9, .2, CHEST_Z + 1.1, .22), (.85, .1, CHEST_Z + 1.0, .2), (.3, .6, CHEST_Z + 1.1, .26), (-.55, .55, HIP_Z + 1.3, .2))):
    sphere(f'ms{k}', (x, y, z), (r, r * .9, r * .4), MOSS if k % 2 else MOSSL, sub=3, parent=body, disp=(.03, .12))
locks(body, [(math.cos(k * 2.399) * (.2 + .8 * ((k * .618) % 1)), math.sin(k * 2.399) * (.15 + .5 * ((k * .618) % 1)), CHEST_Z + 1.5 - .15 * ((k * .618) % 1)) for k in range(18)], MOSSL, L=.4, r=.06, seed=41, down=False)

# cabeça: crânio largo, sobrancelha pesada, olhos de brasa, nariz de nó, boca em fenda, barba de musgo
merge('head', [sphere('h1', (0, -.02, HEAD_Z), (.66, .6, .62), BARK, sub=4), sphere('h2', (0, -.28, HEAD_Z - .22), (.5, .42, .4), BARK, sub=3), sphere('h3', (0, .08, HEAD_Z + .18), (.56, .52, .5), BARK, sub=3)],
      BARK, parent=headp, voxel=.03, disp=(.05, .3))
for s_ in (-1, 1):
    ex, ey, ez = s_ * .25, -.52, HEAD_Z + .02
    sphere(f'soc{s_}', (ex, ey + .03, ez), (.19, .11, .2), SOCKET, sub=3, parent=headp)
    sphere(f'eye{s_}', (ex, ey - .03, ez), (.11, .07, .13), EYE, sub=3, parent=headp)
    sphere(f'gl{s_}', (ex - s_ * .04, ey - .085, ez + .05), (.024, .016, .024), GLINT, sub=2, parent=headp)
    sphere(f'brow{s_}', (s_ * .26, -.5, HEAD_Z + .25), (.3, .13, .1), BARKD, sub=3, parent=headp, rot=(0, s_ * .3, s_ * -.14))
sphere('nose', (0, -.6, HEAD_Z - .2), (.12, .14, .17), BARKL, sub=3, parent=headp, disp=(.02, .15))
sphere('mouth', (0, -.5, HEAD_Z - .55), (.28, .1, .08), SOCKET, sub=3, parent=jaw)
for k in range(5):
    cone(f'tooth{k}', ((k - 2) * .1, -.53, HEAD_Z - .47), .03, .0, .12, TOOTH, rot=(math.pi, 0, 0), parent=jaw, verts=4, flat=True)
locks(headp, [((k - 3.5) * .13, -.45 - .08 * abs(k - 3.5) * 0 + (0.02 * (k % 2)), HEAD_Z - .66 - .06 * abs(k - 3.5)) for k in range(8)], MOSSL, L=.5, r=.075, seed=42, down=True)   # barba
# coroa de galhos: sete galhos em leque, cada um com folhas
for k in range(7):
    ang = math.radians(-70 + k * 23.3); lx, lz = math.sin(ang), math.cos(ang)
    P0 = (lx * .3, .0, HEAD_Z + .58); P1 = (lx * .7, .02 + ((k % 2) - .5) * .12, HEAD_Z + .58 + lz * .7); P2 = (lx * 1.05, .0, HEAD_Z + .58 + lz * 1.15)
    tube(f'cb{k}', [P0, P1, P2], [.075, .05, .02], BARKL, parent=headp, res=6)
    for j in range(3):
        sphere(f'lf{k}{j}', (P2[0] + (j - 1) * .13, P2[1] + (j % 2) * .07, P2[2] + .02 + (1 - abs(j - 1)) * .07), (.15, .06, .045), LEAF, sub=2, parent=headp, rot=(0, (j - 1) * .7 + lx * .3, k + j))
bpy.context.view_layer.update()
build(R)

LEGS, ARMS = [], []


def pose(ph, wind=0.0):
    clear(LEGS); clear(ARMS)
    standing = (ph == 0.0 and wind == 0.0)
    bob = 0.0 if standing else abs(math.sin(ph)) * .08
    body.location.z = bob
    body.rotation_euler.x = -wind * .1
    body.rotation_euler.z = 0.0 if standing else math.sin(ph) * .05
    headp.rotation_euler.x = -wind * .1
    jaw.rotation_euler.x = wind * .6
    jaw.scale = (1 + wind * .4, 1 + wind * .7, 1 + wind * 2.8)
    B = body.matrix_basis
    for s_ in (-1, 1):
        stp = 0.0 if standing else math.sin(ph + (0 if s_ > 0 else math.pi))
        stomp = wind if s_ < 0 else 0.0                                    # a perna de perto (esquerda do desenho) sobe para o pisão
        F = (s_ * .62, -(0.0 if standing else stp * .5) - stomp * .15, .05 + max(0.0, stp) * .45 + stomp * .9)
        H = tuple(B @ Vector((s_ * .5, 0, HIP_Z)))
        limb(rig, LEGS, f'L{s_}', H, F, 1.0, 1.1, (.46, .34, .3), BARK, BARKL, claw=HOOF, bend=(0, -1, 0), claw_n=2, claw_len=2.2)
        sw = 0.0 if standing else math.sin(ph + (math.pi if s_ > 0 else 0))
        raise_ = wind
        Hs = tuple(B @ Vector((s_ * 1.02, 0, CHEST_Z + .95)))
        hand = (s_ * (1.6 - raise_ * .55), -.15 - sw * .5 - raise_ * .5, CHEST_Z - .95 + raise_ * 2.8 + max(0.0, sw) * .05)
        limb(rig, ARMS, f'A{s_}', Hs, hand, 1.35, 1.45, (.36, .27, .21), BARK, BARKL, claw=TWIG, bend=(0, 0.35, -1), claw_n=4, claw_len=2.7, twigs=2)


run(a, root, pose)
