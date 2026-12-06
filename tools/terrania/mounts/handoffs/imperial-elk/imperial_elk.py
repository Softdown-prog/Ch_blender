"""Alce Imperial: cervídeo de pernas longas, focinho claro e galhada coroada.

Autoria própria sobre o IK e estúdio homologados. O herói permanece no jogo.
"""
import math
import kit as k
from equine_ik import knee,translated_origin
from antler_profile import antler_paths


def build(R):
    M=k.materials(R)
    root=k.empty('imperial-elk-root',(0,0,0))
    body=k.empty('cervid-body',(0,0,0),root)
    head=k.empty('cervid-head',(0,-1.85,4.60),body)
    tail=k.empty('short-deer-tail',(0,1.43,3.10),body)
    coat,cream,ridge,leather,cloth,trim,iron=(M[n] for n in ('coat','cream','ridge','leather','cloth','trim','iron'))

    # Dorso comprido, cernelha alta, peito estreito e ventre retraído.
    k.merge('continuous-cervid-anatomy',[
        k.sphere('ribcage',(0,0,2.77),(.64,1.32,.66),coat,sub=4),
        k.sphere('high-withers',(0,-.80,2.98),(.66,.58,.71),coat,sub=4),
        k.sphere('haunches',(0,.91,2.80),(.66,.60,.63),coat,sub=4),
        k.sphere('deep-chest',(0,-.98,2.66),(.49,.43,.61),coat,sub=4),
        k.sphere('neck-base',(0,-1.03,3.46),(.42,.43,.85),coat,sub=4),
        k.sphere('upright-neck',(0,-1.47,4.07),(.28,.34,.75),coat,sub=4)],
        coat,parent=body,voxel=.04)
    k.sphere('pale-belly',(0,.10,2.25),(.46,.86,.19),cream,sub=3,parent=body)
    k.sphere('pale-rump',(0,1.40,2.93),(.45,.18,.39),cream,sub=4,parent=body)
    k.sphere('withers-ridge',(0,-.69,3.52),(.14,.48,.15),ridge,sub=3,parent=body)
    for side in (-1,1):
        k.sphere(f'hip-muscle-{side}',(side*.48,.89,2.64),(.21,.42,.45),coat,sub=3,parent=body)
        for i in range(12):
            t=i/11;y=-.95+t*2.15;z=2.60+math.sin(i*1.8)*.055
            k.tube(f'flank-fur-{side}-{i}',[(side*.60,y,z),(side*.68,y+.06,z-.13),(side*.65,y+.13,z-.24)],
                   [.041,.030,.004],cream if i%5==0 else coat,parent=body,res=5)
        # Papo de pelo do cervídeo, estreito e pendente sob a garganta.
        for i in range(9):
            t=i/8;y=-1.55+t*.43;z=3.88-t*.85
            k.tube(f'neck-fringe-{side}-{i}',[(side*.18,y,z),(side*.26,y-.02,z-.20),(side*.20,y+.02,z-.38)],
                   [.050,.035,.004],ridge if i%3==0 else cream,parent=body,res=6)
    k.sphere('throat-bell',(0,-1.52,3.30),(.15,.16,.27),ridge,sub=3,parent=body)
    k.tube('throat-bell-tip',[(0,-1.54,3.23),(0,-1.48,3.02),(0,-1.41,2.88)],
           [.13,.075,.008],ridge,parent=body,res=6)

    # Crânio de cervídeo e focinho comprido, largo e claro na ponta.
    k.merge('cervid-skull',[
        k.sphere('poll',(0,-1.79,4.71),(.31,.39,.40),coat,sub=4),
        k.sphere('long-face-bridge',(0,-2.17,4.47),(.26,.49,.27),coat,sub=4),
        k.sphere('jaw',(0,-2.09,4.30),(.27,.39,.22),cream,sub=4)],coat,parent=head,voxel=.026)
    k.sphere('broad-pale-muzzle',(0,-2.63,4.25),(.33,.37,.24),M['muzzle'],sub=4,parent=head)
    k.sphere('lower-lip',(0,-2.69,4.08),(.27,.24,.065),M['muzzle'],sub=3,parent=head)
    k.sphere('dark-nose',(0,-2.92,4.30),(.245,.08,.145),M['dark'],sub=4,parent=head)
    k.tube('mouth-seam',[(-.25,-2.79,4.12),(0,-2.96,4.10),(.25,-2.79,4.12)],
           [.012,.015,.012],M['dark'],parent=head,res=6)
    for side in (-1,1):
        k.sphere(f'nostril-{side}',(side*.16,-2.997,4.33),(.045,.018,.033),M['pupil'],sub=3,parent=head)
        k.sphere(f'nose-glint-{side}',(side*.10,-2.997,4.38),(.032,.009,.011),M['highlight'],sub=2,parent=head)
        k.sphere(f'cheek-{side}',(side*.255,-1.99,4.47),(.15,.25,.21),cream,sub=3,parent=head)
        k.sphere(f'brow-{side}',(side*.28,-2.02,4.82),(.11,.17,.052),ridge,sub=3,parent=head)
        k.sphere(f'eye-socket-{side}',(side*.309,-2.03,4.71),(.071,.094,.075),M['dark'],sub=3,parent=head)
        k.sphere(f'amber-iris-{side}',(side*.364,-2.04,4.71),(.021,.059,.054),M['iris'],sub=3,parent=head)
        k.sphere(f'eye-pupil-{side}',(side*.382,-2.05,4.71),(.009,.018,.040),M['pupil'],sub=3,parent=head)
        k.sphere(f'eye-glint-{side}',(side*.390,-2.07,4.731),(.008,.011,.010),M['highlight'],sub=2,parent=head)
        k.tube(f'tear-gland-{side}',[(side*.314,-2.12,4.65),(side*.315,-2.13,4.55)],
               [.019,.010],ridge,parent=head,res=5)
        k.sphere(f'long-ear-{side}',(side*.64,-1.55,4.88),(.39,.14,.115),coat,
                 sub=4,parent=head,rot=(0,side*.16,side*.36))
        k.sphere(f'ear-lining-{side}',(side*.66,-1.59,4.92),(.28,.065,.057),M['ear'],
                 sub=3,parent=head,rot=(0,side*.16,side*.36))
        for i in range(4):
            z=4.39-i*.055
            k.tube(f'cheek-lock-{side}-{i}',[(side*.27,-1.95,z),(side*.35,-1.87,z-.09),(side*.32,-1.80,z-.18)],
                   [.037,.025,.003],cream,parent=head,res=5)

    # Cada galhada é uma árvore: quatro pontas distribuídas e coroa bifurcada.
    for side in (-1,1):
        paths=antler_paths(side,R['antlers'])
        for path in paths:
            k.tube(f'antler-{side}-{path["name"]}',path['points'],path['radii'],M['antler'],parent=head,res=8)
            a,b=path['points'][-2:]
            start=tuple(a[i]*.3+b[i]*.7 for i in range(3))
            k.tube(f'pale-antler-tip-{side}-{path["name"]}',[start,b],
                   [path['radii'][-2]*.4,path['radii'][-1]*1.01],M['antlerTip'],parent=head,res=5)
        for i in range(6):
            angle=math.tau*i/6;x=side*.25+math.cos(angle)*.095;y=-1.63+math.sin(angle)*.095
            k.sphere(f'antler-burr-{side}-{i}',(x,y,4.995),(.028,.027,.036),M['antler'],sub=2,parent=head)
    for i in range(5):
        x=(i-2)*.055
        k.tube(f'forelock-{i}',[(x,-1.88,4.98),(x+.012,-1.97,5.04),(x+.018,-2.05,4.91)],
               [.032,.028,.004],ridge,parent=head,res=5)
    k.sphere('short-tail',(0,1.62,3.16),(.16,.29,.16),cream,sub=4,parent=tail,rot=(.16,0,0))
    for i in range(5):
        x=(i-2)*.045
        k.tube(f'tail-lock-{i}',[(x,1.68,3.18),(x,1.89,3.18),(x,1.93,3.03-i%2*.03)],
               [.055,.043,.004],cream if i%2 else coat,parent=tail,res=5)

    # Cabresto discreto e rédeas; a galhada e os olhos permanecem livres.
    for side in (-1,1):
        k.tube(f'halter-cheek-{side}',[(side*.29,-1.51,4.76),(side*.31,-2.09,4.46),(side*.31,-2.59,4.29)],
               [.025,.023,.022],leather,parent=head,res=6)
        k.sphere(f'halter-stud-{side}',(side*.327,-2.09,4.46),(.019,.034,.034),trim,sub=3,parent=head)
        k.tube(f'rein-{side}',[(side*.31,-2.59,4.30),(side*.60,-1.06,3.83),(side*.44,-.25,R['rider']['seatModel'][2]+.28)],
               [.015,.015,.012],leather,parent=body,res=8)
    k.tube('noseband',[(-.32,-2.60,4.40),(0,-2.87,4.43),(.32,-2.60,4.40)],
           [.025]*3,leather,parent=head,res=6)

    # Manta verde imperial, costura clara, cilha e estribos de ferro.
    seat_z=R['rider']['seatModel'][2]
    for side in (-1,1):
        k.sphere(f'blanket-{side}',(side*.62,.02,3.12),(.15,.66,.34),cloth,sub=4,parent=body)
        k.tube(f'blanket-trim-{side}',[(side*.72,-.59,3.30),(side*.77,-.59,2.94),(side*.77,0,2.81),
                   (side*.76,.62,2.96),(side*.70,.62,3.30)],[.022]*5,trim,parent=body,res=7)
        k.sphere(f'leather-fender-{side}',(side*.75,-.06,3.12),(.040,.29,.26),leather,sub=3,parent=body)
        k.tube(f'girth-{side}',[(side*.48,-.17,seat_z-.14),(side*.68,-.17,2.72),(side*.42,-.17,2.16),(0,-.17,2.12)],
               [.043]*4,leather,parent=body,res=6)
        k.tube(f'stirrup-leather-{side}',[(side*.43,-.24,seat_z-.12),(side*.62,-.24,seat_z-.37),(side*.65,-.24,seat_z-.66)],
               [.023,.021,.021],leather,parent=body,res=6)
        ring=[(side*.66,-.24+math.cos(math.tau*i/16)*.10,seat_z-.68+math.sin(math.tau*i/16)*.10) for i in range(17)]
        k.tube(f'iron-stirrup-{side}',ring,[.018]*17,iron,parent=body,res=4)
        k.tube(f'breast-strap-{side}',[(side*.44,-.46,seat_z-.08),(side*.52,-1.04,3.03),(0,-1.38,2.94)],
               [.028,.026,.026],leather,parent=body,res=6)
        for i in range(10):
            k.sphere(f'seat-stitch-{side}-{i}',(side*.40,-.36+i*.08,seat_z-.018),(.011,.020,.009),trim,sub=2,parent=body)
    k.sphere('breast-medallion',(0,-1.41,2.94),(.070,.025,.095),trim,sub=3,parent=body)
    k.sphere('saddle-seat',(0,.015,seat_z-.12),(.42,.55,.12),leather,sub=4,parent=body)
    k.tube('cantle',[(-.39,.48,seat_z-.08),(0,.54,seat_z+.12),(.39,.48,seat_z-.08)],
           [.075,.085,.075],leather,parent=body,res=6)
    k.tube('pommel',[(-.36,-.45,seat_z-.09),(0,-.50,seat_z+.10),(.36,-.45,seat_z-.09)],
           [.065,.075,.065],leather,parent=body,res=6)
    k.sphere('pommel-cap',(0,-.50,seat_z+.11),(.052,.042,.035),trim,sub=3,parent=body)
    seat=k.empty('rider-seat-socket',tuple(R['rider']['seatModel']),body)

    G=R['gait'];legs=[]
    for front in (True,False):
        for side in (-1,1):
            x=side*G['hipX'];hy=G['frontY'] if front else G['rearY'];name=f'{"front" if front else "rear"}-{side}'
            upper=k.tube('upper-'+name,[(x,hy,G['hipZ']),(x,hy,1.70),(x,hy,1.20)],
                         [.16,.115,.075],coat,parent=root,res=6)
            lower=k.tube('lower-'+name,[(x,hy,1.20),(x,hy,.70),(x,hy,.20)],
                         [.070,.055,.052],ridge,parent=root,res=6)
            joint=k.sphere('joint-'+name,(x,hy,1.20),(.092,.105,.10),coat,sub=3,parent=root)
            hoof=k.empty('hoof-'+name,(x,hy,.12),root)
            for half in (-1,1):
                k.sphere(f'cloven-half-{name}-{half}',(x+half*.070,hy-.055,.105),(.062,.155,.105),M['hoof'],sub=3,parent=hoof)
                k.sphere(f'dewclaw-{name}-{half}',(x+half*.076,hy+.070,.23),(.032,.047,.040),M['hoof'],sub=2,parent=hoof)
            k.sphere('ankle-'+name,(x,hy,.30),(.078,.088,.12),ridge,sub=3,parent=hoof)
            legs.append((front,side,x,hy,upper,lower,joint,hoof,tuple(joint.location)))
    sx,sy,sz=R['model']['axisScale'];root.scale=(sx,sy,sz)
    world_per_model=R['registry']['cell']/R['registry']['pxPerUnit']/R['stage']['box']

    def curve_points(ob,points):
        for bp,point in zip(ob.data.splines[0].bezier_points,points):bp.co=point

    def pose(phase,moving):
        body.location.z=abs(math.sin(phase))*G['bobWorldUnits']*moving/(world_per_model*sz*math.cos(math.radians(k.ELEVATION)))
        head.rotation_euler.x=math.sin(phase*2)*.009*moving
        tail.rotation_euler.z=math.cos(phase)*.045*moving
        for front,side,x,hy,upper,lower,joint,hoof,rest in legs:
            ph=phase+(math.pi if (side<0)==front else 0)
            fy=hy+math.cos(ph)*G['stride']*moving;fz=.12+max(0,math.sin(ph))*G['lift']*moving
            hip=(hy,G['hipZ'])
            ky,kz=knee((hip[0]*sy,hip[1]*sz),(fy*sy,(fz+.08)*sz),G['upper']*sz,G['lower']*sz,front)
            ky,kz=ky/sy,kz/sz
            curve_points(upper,[(x,*hip),(x,(hip[0]+ky)/2,(hip[1]+kz)/2),(x,ky,kz)])
            curve_points(lower,[(x,ky,kz),(x,(ky+fy)/2,(kz+fz+.08)/2),(x,fy,fz+.08)])
            joint.location=translated_origin(rest,(x,hy,1.20),(x,ky,kz));hoof.location=(x,fy,fz)
    pose(0,0)
    return {'root':root,'pose':pose,'seat':seat,'bones':[(leg[4],leg[5],leg[6]) for leg in legs]}
