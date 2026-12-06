"""Cavalo de Batalha candidato: malha equina, arreio e sela; sem cavaleiro assado.

Autoria baseada no quadrúpede do kit (wild_boar.py); receita própria e IK de
dois ossos. O executor de montarias fornece estúdio, poses e prévia. Não chama
o run de monstros: montarias têm oito vistas, repouso e doze fases de passada.
"""
import math
import kit as k
from equine_ik import knee,translated_origin


def build(R):
    M=k.materials(R)
    root=k.empty('mount-root',(0,0,0))
    body=k.empty('equine-body',(0,0,0),root)
    head=k.empty('equine-head',(0,-1.55,4.02),body)
    tail=k.empty('equine-tail',(0,1.25,2.55),body)
    coat,mane,leather,cloth,trim,iron=(M[name] for name in ('coat','mane','leather','cloth','trim','iron'))

    # Peito, lombo e ancas fundidos, com músculos que nascem dentro do tronco.
    parts=[k.sphere('ribcage',(0,0,2.5),(.64,1.25,.70),coat,sub=4),
           k.sphere('shoulders',(0,-.86,2.55),(.68,.60,.76),coat,sub=4),
           k.sphere('haunches',(0,.92,2.52),(.66,.64,.72),coat,sub=4),
           k.sphere('chest',(0,-1.08,2.35),(.48,.42,.58),coat,sub=4),
           k.sphere('neck-base',(0,-1.04,2.96),(.51,.47,.77),coat,sub=4),
           k.sphere('neck-arch',(0,-1.39,3.65),(.36,.41,.76),coat,sub=4)]
    k.merge('continuous-equine-anatomy',parts,coat,parent=body,voxel=.045)
    k.sphere('warm-belly',(0,.05,2.05),(.53,.95,.34),M['warm'],sub=3,parent=body)
    for side in (-1,1):
        k.sphere(f'flank-muscle-{side}',(side*.44,.85,2.45),(.24,.56,.56),coat,sub=3,parent=body)

    # Crânio longo, mandíbula afilada e focinho macio, sem bico ou cabeça de burro.
    k.merge('equine-skull',[
        k.sphere('poll',(0,-1.66,4.24),(.33,.42,.40),coat,sub=4),
        k.sphere('nose-bridge',(0,-2.02,4.02),(.27,.60,.30),coat,sub=4),
        k.sphere('jaw',(0,-1.94,3.88),(.29,.43,.30),coat,sub=4)],coat,parent=head,voxel=.028)
    k.sphere('soft-muzzle',(0,-2.49,3.79),(.32,.35,.23),M['muzzle'],sub=4,parent=head)
    k.sphere('lower-lip',(0,-2.47,3.64),(.26,.29,.07),M['muzzle'],sub=3,parent=head)
    k.tube('mouth-seam',[(-.25,-2.70,3.70),(0,-2.82,3.69),(.25,-2.70,3.70)],[.013,.018,.013],M['dark'],parent=head)
    k.sphere('forehead-star',(0,-2.10,4.33),(.11,.028,.12),M['mark'],sub=3,parent=head)
    for side in (-1,1):
        k.sphere(f'nostril-{side}',(side*.19,-2.76,3.85),(.065,.025,.046),M['dark'],sub=3,parent=head)
        k.sphere(f'cheekbone-{side}',(side*.25,-1.89,4.15),(.15,.26,.22),coat,sub=3,parent=head)
        k.sphere(f'eyebrow-{side}',(side*.30,-2.05,4.31),(.11,.14,.065),coat,sub=3,parent=head)
        k.sphere(f'eye-socket-{side}',(side*.315,-2.10,4.22),(.079,.090,.073),M['dark'],sub=3,parent=head)
        k.sphere(f'eye-{side}',(side*.35,-2.14,4.235),(.047,.053,.045),M['eye'],sub=3,parent=head)
        k.sphere(f'catchlight-{side}',(side*.37,-2.18,4.255),(.012,.012,.012),M['mark'],sub=2,parent=head)
        k.cone(f'ear-{side}',(side*.21,-1.56,4.77),.135,.025,.56,coat,
               rot=(-.18,side*.15,0),parent=head,verts=10,flat=False)
        k.sphere(f'inner-ear-{side}',(side*.21,-1.625,4.79),(.054,.027,.18),M['ear'],sub=3,parent=head,rot=(-.18,side*.15,0))

    # Crina e cauda em fios curvos, presos à superfície e com variação estável.
    for i in range(18):
        t=i/17
        y=-1.38+t*.70
        z=4.33-t*1.15
        k.tube(f'mane-lock-{i}',[(0,y,z),(.13,y+.11,z-.09),(.20+math.sin(i*2.4)*.035,y+.17,z-.32)],
               [.065,.055,.008],mane,parent=body,res=6)
    for i in range(12):
        x=(i%4-1.5)*.045
        k.tube(f'tail-lock-{i}',[(x,1.31,2.65),(x,1.64,2.24),(x+.06*math.sin(i),2.03,1.27),(x+.04,2.06+i%3*.025,.92)],
               [.070,.060,.042,.009],mane,parent=tail,res=6)

    # Arreio: cabeçada atrás dos olhos, testeira, focinheira e freio metálico.
    for side in (-1,1):
        x=side*.365
        k.tube(f'cheek-strap-{side}',[(x,-1.48,4.40),(x,-1.88,4.13),(side*.31,-2.40,3.78)],
               [.030,.029,.027],leather,parent=head,res=6)
        ring=[]
        for i in range(17):
            a=math.tau*i/16
            ring.append((side*.345,-2.43+math.cos(a)*.09,3.77+math.sin(a)*.09))
        k.tube(f'bit-ring-{side}',ring,[.017]*17,iron,parent=head,res=4)
        k.tube(f'rein-{side}',[(side*.35,-2.43,3.79),(side*.66,-1.35,3.40),(side*.52,-.42,3.45)],
               [.018,.017,.014],leather,parent=body,res=8)
    k.tube('browband',[(-.34,-1.98,4.34),(0,-2.05,4.37),(.34,-1.98,4.34)],[.026]*3,leather,parent=head)
    k.tube('noseband',[(-.31,-2.48,3.98),(0,-2.66,3.99),(.31,-2.48,3.98)],[.032]*3,leather,parent=head)

    # Manta curva drapeada, assento de couro, arção, patilha, cilha e estribos.
    for side in (-1,1):
        k.sphere(f'blanket-{side}',(side*.59,.04,2.89),(.19,.70,.39),cloth,sub=4,parent=body)
        k.tube(f'blanket-trim-{side}',[(side*.71,-.57,3.02),(side*.76,-.58,2.63),(side*.77,.0,2.51),(side*.75,.61,2.64),(side*.69,.60,3.02)],
               [.025]*5,trim,parent=body,res=8)
        k.sphere(f'leather-fender-{side}',(side*.77,-.03,2.86),(.055,.37,.32),leather,sub=3,parent=body)
        k.tube(f'girth-{side}',[(side*.54,-.13,3.20),(side*.73,-.13,2.50),(side*.50,-.13,1.91),(0,-.13,1.80)],
               [.054]*4,leather,parent=body,res=6)
        k.tube(f'stirrup-leather-{side}',[(side*.46,-.27,3.31),(side*.62,-.27,3.04),(side*.65,-.27,2.79)],
               [.026,.024,.024],leather,parent=body,res=6)
        ring=[]
        for i in range(17):
            a=math.tau*i/16
            ring.append((side*.66,-.27+math.cos(a)*.11,2.78+math.sin(a)*.12))
        k.tube(f'iron-stirrup-{side}',ring,[.020]*17,iron,parent=body,res=4)
        for j in range(9):
            k.sphere(f'seat-stitch-{side}-{j}',(side*.46,-.35+j*.09,3.385),(.013,.024,.012),trim,sub=2,parent=body)
    k.sphere('saddle-seat',(0,.02,3.29),(.47,.58,.14),leather,sub=4,parent=body)
    k.tube('cantle',[(-.43,.49,3.32),(0,.57,3.59),(.43,.49,3.32)],[.095,.10,.095],leather,parent=body)
    k.tube('pommel',[(-.40,-.46,3.33),(0,-.53,3.58),(.40,-.46,3.33)],[.075,.09,.075],leather,parent=body)
    k.sphere('pommel-brass',(0,-.54,3.59),(.065,.06,.048),trim,sub=3,parent=body)
    seat=k.empty('rider-seat-socket',tuple(R['rider']['seatModel']),body)

    # Pernas articuladas de dois ossos. O casco de apoio fica no chão em cada pose.
    G=R['gait']
    legs=[]
    for front in (True,False):
        for side in (-1,1):
            x=side*G['hipX'];hy=G['frontY'] if front else G['rearY']
            label=f'{"front" if front else "rear"}-{side}'
            upper=k.tube('upper-'+label,[(x,hy,G['hipZ']),(x,hy,1.5),(x,hy,1.1)],[.23,.18,.115],coat,parent=root,res=6)
            lower=k.tube('lower-'+label,[(x,hy,1.1),(x,hy,.65),(x,hy,.23)],[.105,.083,.075],M['dark'],parent=root,res=6)
            joint=k.sphere('joint-'+label,(x,hy,1.1),(.13,.14,.14),coat,sub=3,parent=root)
            hoof=k.empty('hoof-'+label,(x,hy,.12),root)
            k.sphere('horn-'+label,(x,hy-.04,.12),(.15,.22,.12),M['hoof'],sub=3,parent=hoof)
            k.sphere('fetlock-'+label,(x,hy,.31),(.12,.13,.17),M['dark'],sub=3,parent=hoof)
            k.tube('horseshoe-'+label,[(x-.12,hy+.06,.025),(x-.13,hy-.12,.025),(x,hy-.22,.025),(x+.13,hy-.12,.025),(x+.12,hy+.06,.025)],
                   [.014]*5,iron,parent=hoof,res=4)
            legs.append((front,side,x,hy,upper,lower,joint,hoof,tuple(joint.location)))
    sx,sy,sz=R['model']['axisScale']
    root.scale=(sx,sy,sz)
    world_per_model=R['registry']['cell']/R['registry']['pxPerUnit']/R['stage']['box']

    def curve_points(ob,points):
        for bp,point in zip(ob.data.splines[0].bezier_points,points):bp.co=point

    def pose(phase,moving):
        bob=abs(math.sin(phase))*R['gait']['bobWorldUnits']*moving/(world_per_model*sz*math.cos(math.radians(k.ELEVATION)))
        body.location.z=bob
        head.rotation_euler.x=math.sin(phase*2)*.014*moving
        tail.rotation_euler.z=math.cos(phase)*.075*moving
        for front,side,x,hy,upper,lower,joint,hoof,joint_rest in legs:
            ph=phase+(math.pi if (side<0)==front else 0)
            fy=hy+math.cos(ph)*G['stride']*moving
            fz=.12+max(0,math.sin(ph))*G['lift']*moving
            # Como no painter: o tronco oscila sobre a inserção das pernas;
            # os quadris e cascos não sobem junto com o bob do assento.
            hip=(hy,G['hipZ'])
            # Resolve depois da calibração de proporções: os ossos não esticam
            # quando a fase muda sob uma escala não uniforme do corpo.
            ky,kz=knee((hip[0]*sy,hip[1]*sz),(fy*sy,(fz+.08)*sz),G['upper']*sz,G['lower']*sz,front)
            ky,kz=ky/sy,kz/sz
            curve_points(upper,[(x,*hip),(x,(hip[0]+ky)/2,(hip[1]+kz)/2),(x,ky,kz)])
            curve_points(lower,[(x,ky,kz),(x,(ky+fy)/2,(kz+fz+.08)/2),(x,fy,fz+.08)])
            joint.location=translated_origin(joint_rest,(x,hy,1.1),(x,ky,kz))
            hoof.location=(x,fy,fz)
    pose(0,0)
    return {'root':root,'pose':pose,'seat':seat,
            'bones':[(leg[4],leg[5],leg[6]) for leg in legs]}
