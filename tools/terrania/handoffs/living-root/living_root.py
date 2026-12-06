"""Raiz-Viva em 3D (ADR 0241, lote 3 do Centro). Números (escala, materiais, registro) em recipes/living-root.recipe.json.

    python scripts/sprites3d/living_root.py -- /tmp/raiz 480 48 all
    python scripts/sprites3d/build_atlas.py /tmp/raiz public/creatures/living-root.png 160 palette
Teste de um quadro: ... -- /tmp/raiz 288 32 test <yaw> <preparo 0..1> <fase em graus>
Tronco retorcido de casca em sulcos fundos com nós, musgo e brotos no alto e um rosto escavado (órbitas fundas, olhos de seiva acesa, sobrancelha pesada, boca em fenda com dentes de lasca);
seis raízes de dois ossos com ponta em gancho (cinemática inversa, tripés alternados) o carregam; duas raízes compridas e espinhosas ficam enroladas ao lado e chicoteiam para a frente no preparo.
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

R = recipe('living-root')
a = parse_args(default_res=R['render']['resolution'], default_samples=R['render']['samples'])
M = materials(R)
BARK, BARKL, BARKD, MOSS, MOSSL, SAP, SOCKET, TOOTH, THORN, LEAF, GLINT = (M[k] for k in ('bark', 'barkl', 'barkd', 'moss', 'mossl', 'sap', 'socket', 'tooth', 'thorn', 'leaf', 'glint'))

BZ = 1.0
PROFILE = ((BZ - .7, .6, .5), (BZ, .74, .62), (BZ + .75, .6, .52), (BZ + 1.35, .5, .46), (BZ + 1.8, .34, .32))   # (z, semieixo x, semieixo y) do tronco


def rad(z):
    for (z0, x0, y0), (z1, x1, y1) in zip(PROFILE, PROFILE[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0); return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    return PROFILE[-1][1:] if z > PROFILE[-1][0] else PROFILE[0][1:]


root = empty('root', (0, 0, 0))
rig = empty('rig', (0, 0, 0), root)
body = empty('body', (0, 0, BZ), rig)
jaw = empty('jaw', (0, -.5, BZ + .8), body)
bpy.context.view_layer.update()

# tronco retorcido: três massas que se estreitam, ombros nodosos; o relevo da casca vem do displace da malha fundida
merge('trunk', [sphere('t1', (0, .02, BZ), (.74, .64, .82), BARK, sub=4), sphere('t2', (.03, 0, BZ + .75), (.6, .54, .72), BARK, sub=4),
                sphere('t3', (-.03, -.02, BZ + 1.35), (.5, .46, .5), BARK, sub=4), sphere('t4', (.0, .02, BZ + 1.75), (.34, .32, .3), BARK, sub=3),
                sphere('s1', (-.52, .05, BZ + .5), (.28, .26, .3), BARK, sub=3), sphere('s2', (.52, .05, BZ + .35), (.26, .24, .28), BARK, sub=3),
                sphere('b1', (0, .4, BZ + .3), (.5, .38, .6), BARK, sub=3)], BARK, parent=body, voxel=.03, disp=(.075, .3))
# sulcos fundos que sobem e se torcem; fendas escuras e nós claros
for k in range(11):
    ang0 = math.radians(-100 + k * (360 / 11)); lean = (k % 3 - 1) * .5
    pts = []
    for j in range(8):
        z = BZ - .62 + j * 2.3 / 7; rx, ry = rad(z); ang = ang0 + lean * j / 7 * 1.2
        pts.append((math.cos(ang) * rx * 1.0, math.sin(ang) * ry * 1.0 + .02, z))
    tube(f'gr{k}', pts, [.035, .05, .05, .045, .05, .04, .035, .02], BARKD, parent=body, res=6)
for k, (x, y, z, r) in enumerate(((-.4, -.52, BZ + .12, .17), (.45, -.45, BZ + .55, .14), (.1, -.6, BZ + .2, .1), (-.55, .1, BZ + .85, .16), (.5, .22, BZ + 1.0, .14), (0.05, .52, BZ + .55, .2), (-.3, -.4, BZ + 1.62, .1))):
    sphere(f'kno{k}', (x, y, z), (r, r * .8, r * .85), BARKL if k % 2 else BARKD, sub=3, parent=body, disp=(.02, .15))
# musgo e brotos no alto
for k, (x, y, z, r) in enumerate(((-.2, .05, BZ + 1.95, .3), (.22, -.05, BZ + 1.88, .25), (.0, .15, BZ + 1.8, .28), (-.45, .1, BZ + 1.55, .2), (.45, .15, BZ + 1.45, .17), (-.5, -.2, BZ + .95, .16))):
    sphere(f'ms{k}', (x, y, z), (r, r * .92, r * .4), MOSS, sub=3, parent=body, disp=(.03, .12))
crown = [(math.cos(k * 2.399) * (.08 + .3 * ((k * .618) % 1)), math.sin(k * 2.399) * (.08 + .26 * ((k * .618) % 1)) + .05, BZ + 2.0 - .1 * ((k * .618) % 1)) for k in range(18)]
locks(body, crown, MOSSL, L=.4, r=.05, seed=31, down=False)
for k, (dx, dy, dz, rz) in enumerate(((.18, -.05, 2.2, .3), (-.2, .1, 2.12, -.5))):     # dois brotos com folhas
    tube(f'br{k}', [(dx * .4, dy * .4, BZ + 1.9), (dx, dy, BZ + dz - .15), (dx * 1.3, dy, BZ + dz + .12)], [.03, .025, .018], BARKL, parent=body, res=5)
    for j in range(2):
        sphere(f'lf{k}{j}', (dx * 1.3 + (j * 2 - 1) * .12, dy, BZ + dz + .14), (.14, .06, .035), LEAF, sub=2, parent=body, rot=(0, (j * 2 - 1) * .6, rz))

# rosto escavado
for s_ in (-1, 1):
    ex, ey, ez = s_ * .21, -.5, BZ + 1.12
    sphere(f'soc{s_}', (ex, ey + .03, ez), (.17, .1, .19), SOCKET, sub=3, parent=body)
    sphere(f'eye{s_}', (ex, ey - .03, ez - .005), (.095, .06, .12), SAP, sub=3, parent=body)
    sphere(f'gl{s_}', (ex - s_ * .03, ey - .075, ez + .045), (.022, .014, .022), GLINT, sub=2, parent=body)
    sphere(f'brow{s_}', (s_ * .2, -.5, BZ + 1.34), (.22, .1, .075), BARKD, sub=3, parent=body, rot=(0, s_ * .28, s_ * -.12))
sphere('nose', (0, -.55, BZ + 1.02), (.07, .09, .1), BARKL, sub=3, parent=body)
sphere('mouth', (0, -.55, BZ + .82), (.24, .085, .07), SOCKET, sub=3, parent=jaw)
for k in range(5):
    cone(f'tooth{k}', ((k - 2) * .09, -.58, BZ + .87 - (.012 if k % 2 else 0)), .026, .0, .1, TOOTH, rot=(math.pi, 0, 0), parent=jaw, verts=4, flat=True)
sap_drip = tube('drip', [(0, -.6, BZ + .76), (0, -.63, BZ + .62), (0, -.62, BZ + .5)], [.026, .02, .036], SAP, parent=jaw, res=6)
bpy.context.view_layer.update()
build(R)

HIP_Y = (-.55, .0, .55)
FOOT_Y = (-1.0, -.05, .95)
FOOT_X = (1.4, 1.6, 1.4)
HIP_Z = BZ - .42
UP, LO = .85, 1.05
LEGS, LASH = [], []
SQUASH = .72


def lash(s_, wind):
    """Chicote: enrolado ao lado do tronco, parado; no preparo estica para a frente e para cima. Espinhos ao longo."""
    S = Vector((s_ * .52, .0, BZ + .58 * SQUASH))
    pts, rads = [], []
    N = 7
    for j in range(N):
        u = j / (N - 1)
        rest = Vector((s_ * (.62 + .22 * math.sin(u * 4.4)), .35 * math.cos(u * 5.6) - .05, S.z - u * 1.15 + .08 * math.sin(u * 7)))
        whip = Vector((s_ * (.55 + .28 * u + .12 * math.sin(u * 5)), -u * 2.1, S.z + .2 + .55 * math.sin(u * 3.0) - u * .15))
        pts.append(tuple(S + (rest - S) * (1 - wind) + (whip - S) * wind) if j else tuple(S))
        rads.append(.15 * (1 - u * .8) + .025)
    LASH.append(adopt(tube(f'lash{s_}', pts, rads, BARK, res=8), rig))
    for j in (1, 2, 3, 4, 5):
        p = Vector(pts[j]); LASH.append(adopt(cone(f'th{s_}{j}', tuple(p + Vector((0, 0, rads[j] * .6))), rads[j] * .6, .0, .2 - j * .018, THORN, rot=(.3 * s_, 0, 0), verts=4, flat=False), rig))
    tip = Vector(pts[-1])
    LASH.append(adopt(cone(f'tip{s_}', tuple(tip), .035, .0, .22, THORN, rot=(math.pi / 2 + wind * .0, 0, 0), verts=5, flat=False), rig))


def pose(ph, wind=0.0):
    clear(LEGS); clear(LASH)
    standing = (ph == 0.0 and wind == 0.0)
    body.location.z = BZ + (0.0 if standing else abs(math.sin(ph * 2)) * .04) + wind * .05
    body.scale = (1, 1, SQUASH)                          # tronco mais baixo e largo, como o desenho antigo (49 x 41)
    body.rotation_euler.x = -wind * .13
    body.rotation_euler.z = 0.0 if standing else math.sin(ph) * .05
    jaw.rotation_euler.x = wind * .55
    jaw.scale = (1 + wind * .4, 1 + wind * .8, 1 + wind * 2.6)
    for s_ in (-1, 1):
        for i in range(3):
            off = ((i + (1 if s_ > 0 else 0)) % 2) * math.pi
            ang = ph + off
            dy = 0.0 if standing else math.sin(ang) * .3
            lift = 0.0 if standing else max(0.0, math.cos(ang)) * .32
            F = (s_ * (FOOT_X[i] + lift * .1), FOOT_Y[i] + dy, .03 + lift)
            H = (s_ * .46, HIP_Y[i], HIP_Z)
            limb(rig, LEGS, f'{s_}{i}', H, F, UP, LO, (.23, .17, .075), BARK, BARKL, claw=THORN, claw_n=2, twigs=2)
        lash(s_, wind)


run(a, root, pose)
