"""Leão do Fogo: felino baixo, juba em chamas e patas com dedos e garras."""
import math
import kit as k
from equine_ik import knee,translated_origin
from flame_profile import mane_paths
from paw_profile import paw_digits


def build(R):
    M=k.materials(R)
    root=k.empty('fire-lion-root',(0,0,0))
    body=k.empty('feline-body',(0,0,0),root)
    head=k.empty('lion-head',(0,-1.80,3.35),body)
    tail=k.empty('lion-tail',(0,1.36,2.35),body)
    coat,cream,ridge,leather,cloth,trim,iron=(M[n] for n in ('coat','cream','ridge','leather','cloth','trim','iron'))
    k.merge('continuous-muscular-cat',[
        k.sphere('long-ribcage',(0,0,2.10),(.77,1.52,.62),coat,sub=4),
        k.sphere('powerful-shoulders',(0,-1.03,2.20),(.82,.76,.70),coat,sub=4),
        k.sphere('rounded-haunches',(0,1.09,2.04),(.79,.78,.65),coat,sub=4),
        k.sphere('deep-chest',(0,-1.15,1.98),(.57,.45,.62),coat,sub=4),
        k.sphere('short-strong-neck',(0,-1.34,2.74),(.48,.48,.65),coat,sub=4)],coat,parent=body,voxel=.04)
    k.sphere('warm-belly',(0,.18,1.66),(.49,.91,.18),cream,sub=3,parent=body)
    for side in (-1,1):
        k.sphere(f'scapula-{side}',(side*.59,-.89,2.20),(.25,.47,.52),coat,sub=3,parent=body,rot=(.12,0,0))
        k.sphere(f'haunch-muscle-{side}',(side*.58,.97,2.03),(.25,.48,.47),coat,sub=3,parent=body)
        for i in range(7):
            y=-.63+i*.23;z=2.15+.035*math.sin(i*1.7)
            k.tube(f'flank-coat-{side}-{i}',[(side*.69,y,z),(side*.73,y+.08,z-.10),(side*.69,y+.16,z-.19)],
                   [.025,.018,.003],cream if i%4==0 else coat,parent=body,res=5)
        k.tube(f'shoulder-fold-{side}',[(side*.70,-1.10,2.51),(side*.79,-.87,2.26),(side*.72,-.65,2.08)],
               [.027,.024,.008],ridge,parent=body,res=6)
    k.tube('dorsal-ridge',[(0,1.32,2.52),(0,.70,2.65),(0,-.25,2.67),(0,-.77,2.79)],
           [.035,.045,.042,.025],ridge,parent=body,res=7)

    # Cabeça larga, bochechas felinas, focinho claro e olhos orientados para frente/lado.
    k.merge('lion-skull',[
        k.sphere('rounded-skull',(0,-1.98,3.46),(.59,.49,.55),coat,sub=4),
        k.sphere('broad-cheeks',(0,-2.16,3.20),(.64,.36,.37),coat,sub=4),
        k.sphere('lower-jaw',(0,-2.17,2.92),(.42,.33,.22),cream,sub=4)],coat,parent=head,voxel=.028)
    for side in (-1,1):
        k.sphere(f'whisker-pad-{side}',(side*.23,-2.50,3.13),(.28,.29,.22),M['muzzle'],sub=4,parent=head)
        k.sphere(f'round-ear-{side}',(side*.57,-1.60,3.89),(.24,.14,.25),coat,sub=4,parent=head)
        k.sphere(f'ear-lining-{side}',(side*.57,-1.72,3.90),(.15,.035,.16),M['ear'],sub=3,parent=head)
        k.sphere(f'dark-ear-rim-{side}',(side*.57,-1.57,4.05),(.19,.08,.055),ridge,sub=3,parent=head)
        k.sphere(f'eye-socket-{side}',(side*.48,-2.19,3.60),(.13,.11,.10),M['dark'],sub=3,parent=head)
        k.sphere(f'ember-eye-{side}',(side*.535,-2.25,3.60),(.068,.054,.067),M['iris'],sub=3,parent=head)
        k.sphere(f'vertical-pupil-{side}',(side*.575,-2.28,3.60),(.018,.018,.053),M['pupil'],sub=3,parent=head)
        k.sphere(f'eye-glint-{side}',(side*.565,-2.313,3.63),(.012,.010,.012),M['highlight'],sub=2,parent=head)
        k.tube(f'frowning-brow-{side}',[(side*.31,-2.24,3.78),(side*.50,-2.22,3.76),(side*.65,-2.14,3.69)],
               [.055,.063,.027],ridge,parent=head,res=7)
        k.tube(f'tear-mark-{side}',[(side*.50,-2.28,3.51),(side*.47,-2.34,3.34)],
               [.018,.008],ridge,parent=head,res=5)
        for i in range(3):
            y=-2.59+i*.095;z=3.13-i*.035
            k.sphere(f'whisker-pore-{side}-{i}',(side*.46,y,z),(.016,.018,.015),M['dark'],sub=2,parent=head)
            k.tube(f'ivory-whisker-{side}-{i}',[(side*.45,y,z),(side*.72,y-.05,z+.025),
                       (side*(1.00+i*.045),y-.10,z+.06-i*.045)],[.009,.006,.0015],M['ivory'],parent=head,res=5)
        k.cone(f'canine-{side}',(side*.23,-2.51,2.925),.005,.040,.15,M['ivory'],parent=head,verts=12,flat=False)
        for i in range(4):
            x=side*(.24+i*.045)
            k.tube(f'cheek-fur-{side}-{i}',[(x,-1.96,3.12),(x+side*.075,-1.87,3.00),(x+side*.04,-1.75,2.92)],
                   [.045,.030,.004],cream,parent=head,res=6)
    k.sphere('dark-triangular-nose',(0,-2.80,3.24),(.24,.10,.12),M['dark'],sub=4,parent=head)
    k.sphere('nose-glint',(-.075,-2.893,3.28),(.04,.008,.014),M['highlight'],sub=2,parent=head)
    k.tube('mouth-midline',[(0,-2.79,3.20),(0,-2.78,3.04)],[.020,.016],M['dark'],parent=head,res=5)
    for side in (-1,1):
        k.tube(f'mouth-curve-{side}',[(0,-2.78,3.04),(side*.20,-2.72,3.00),(side*.39,-2.55,3.04)],
               [.014,.013,.008],M['dark'],parent=head,res=6)
    k.sphere('chin',(0,-2.35,2.77),(.36,.29,.11),M['muzzle'],sub=3,parent=head)

    # Chamas sólidas em camadas; a iluminação continua sendo a do estúdio único.
    k.sphere('deep-fiery-mane',(0,-1.12,3.02),(.89,.68,1.02),M['maneFur'],sub=4,parent=body)
    flames=[]
    for path in mane_paths(R['mane']):
        points=path['points'];radii=path['radii'];name=path['name']
        edge=k.tube('mane-edge-'+name,points,radii,M['flameEdge'],parent=body,res=7)
        core_points=[(x,y-.028,z) for x,y,z in points]
        core=k.tube('mane-core-'+name,core_points,[r*.62 for r in radii],M['flameCore'],parent=body,res=6)
        a,b=core_points[1:];start=tuple(a[i]*.45+b[i]*.55 for i in range(3))
        tip=k.tube('mane-gold-tip-'+name,[start,b],[radii[1]*.35,.002],M['flameTip'],parent=body,res=5)
        flames.append((edge,core,tip))

    # Cauda longa em S; tufo de fogo afastado da sela e dos estribos.
    k.tube('long-cat-tail',[(0,1.34,2.35),(.13,2.05,2.48),(.22,2.62,1.72),(.13,3.06,1.86),(0,3.31,2.30)],
           [.12,.105,.083,.065,.05],coat,parent=tail,res=10)
    for i in range(12):
        angle=math.tau*i/12
        a=(math.cos(angle)*.11,3.24,2.30+math.sin(angle)*.11)
        b=(math.cos(angle)*.26,3.44,2.30+math.sin(angle)*.26)
        c=(math.cos(angle+.15)*.30,3.70,2.43+math.sin(angle+.15)*.28)
        k.tube(f'tail-flame-{i}',[a,b,c],[.075,.065,.003],M['flameCore'] if i%2 else M['flameEdge'],parent=tail,res=6)
        start=tuple(b[j]*.4+c[j]*.6 for j in range(3))
        k.tube(f'tail-gold-{i}',[start,c],[.026,.002],M['flameTip'],parent=tail,res=5)

    # Manta vinho, couro e ferragens; não assar o cavaleiro na montaria.
    seat_z=R['rider']['seatModel'][2]
    for side in (-1,1):
        k.sphere(f'saddle-blanket-{side}',(side*.70,.06,2.42),(.13,.69,.31),cloth,sub=4,parent=body)
        k.tube(f'blanket-trim-{side}',[(side*.77,-.58,2.61),(side*.82,-.58,2.21),(side*.82,.1,2.12),
                   (side*.80,.70,2.24),(side*.76,.70,2.60)],[.022]*5,trim,parent=body,res=7)
        k.sphere(f'leather-fender-{side}',(side*.80,-.07,2.40),(.04,.28,.24),leather,sub=3,parent=body)
        k.tube(f'girth-{side}',[(side*.47,-.15,seat_z-.12),(side*.77,-.15,2.07),(side*.47,-.15,1.59),(0,-.15,1.55)],
               [.043]*4,leather,parent=body,res=6)
        k.tube(f'stirrup-leather-{side}',[(side*.43,-.25,seat_z-.12),(side*.65,-.25,seat_z-.37),(side*.71,-.25,seat_z-.66)],
               [.023,.021,.021],leather,parent=body,res=6)
        ring=[(side*.72,-.25+math.cos(math.tau*i/16)*.10,seat_z-.68+math.sin(math.tau*i/16)*.10) for i in range(17)]
        k.tube(f'iron-stirrup-{side}',ring,[.018]*17,iron,parent=body,res=4)
        k.tube(f'breast-strap-{side}',[(side*.44,-.46,seat_z-.08),(side*.71,-1.06,2.35),(0,-1.48,2.19)],
               [.028,.026,.026],leather,parent=body,res=6)
        k.tube(f'rein-{side}',[(side*.41,-2.31,3.13),(side*.60,-1.06,seat_z+.13),(side*.43,-.25,seat_z+.28)],
               [.014,.014,.012],leather,parent=body,res=7)
        for i in range(10):
            k.sphere(f'seat-stitch-{side}-{i}',(side*.40,-.36+i*.08,seat_z-.018),(.011,.020,.009),trim,sub=2,parent=body)
    k.sphere('breast-medallion',(0,-1.50,2.19),(.07,.025,.09),trim,sub=3,parent=body)
    k.sphere('saddle-seat',(0,.015,seat_z-.12),(.43,.55,.12),leather,sub=4,parent=body)
    k.tube('cantle',[(-.40,.48,seat_z-.08),(0,.54,seat_z+.12),(.40,.48,seat_z-.08)],
           [.075,.085,.075],leather,parent=body,res=6)
    k.tube('pommel',[(-.37,-.45,seat_z-.09),(0,-.50,seat_z+.10),(.37,-.45,seat_z-.09)],
           [.065,.075,.065],leather,parent=body,res=6)
    seat=k.empty('rider-seat-socket',tuple(R['rider']['seatModel']),body)

    G=R['gait'];legs=[];digits=paw_digits(R['paws'])
    for front in (True,False):
        for side in (-1,1):
            x=side*G['hipX'];hy=G['frontY'] if front else G['rearY'];name=f'{"front" if front else "rear"}-{side}'
            upper=k.tube('upper-'+name,[(x,hy,G['hipZ']),(x,hy,1.43),(x,hy,1.03)],
                         [.27,.20,.12],coat,parent=root,res=7)
            lower=k.tube('lower-'+name,[(x,hy,1.03),(x,hy,.60),(x,hy,.20)],
                         [.13,.105,.11],coat,parent=root,res=7)
            joint=k.sphere('joint-'+name,(x,hy,1.03),(.14,.16,.14),coat,sub=3,parent=root)
            paw=k.empty('paw-'+name,(x,hy,.12),root)
            k.sphere('paw-heel-'+name,(x,hy+.025,.145),(.27,.24,.145),coat,sub=4,parent=paw)
            k.sphere('paw-central-pad-'+name,(x,hy+.01,.058),(.18,.18,.055),M['pad'],sub=3,parent=paw)
            for index,digit in enumerate(digits):
                dx,dy,dz=digit['center'];cx,cy,cz=digit['clawTip']
                k.sphere(f'toe-{name}-{index}',(x+dx,hy+dy,dz),(.095,.15,.095),coat,sub=3,parent=paw)
                k.sphere(f'toe-pad-{name}-{index}',(x+dx,hy+dy,.035),(.065,.09,.032),M['pad'],sub=2,parent=paw)
                k.tube(f'claw-{name}-{index}',[(x+dx,hy+dy-.07,.13),(x+cx,hy+cy+.03,.12),(x+cx,hy+cy,cz)],
                       [.026,.019,.002],M['ivory'],parent=paw,res=5)
            legs.append((front,side,x,hy,upper,lower,joint,paw,tuple(joint.location)))
    sx,sy,sz=R['model']['axisScale'];root.scale=(sx,sy,sz)
    world_per_model=R['registry']['cell']/R['registry']['pxPerUnit']/R['stage']['box']

    def curve_points(ob,points):
        for bp,point in zip(ob.data.splines[0].bezier_points,points):bp.co=point

    def pose(phase,moving):
        body.location.z=abs(math.sin(phase))*G['bobWorldUnits']*moving/(world_per_model*sz*math.cos(math.radians(k.ELEVATION)))
        head.rotation_euler.x=math.sin(phase*2)*.010*moving
        tail.rotation_euler.z=math.cos(phase)*.035*moving
        for objects,path in zip(flames,mane_paths(R['mane'],phase,moving)):
            points=path['points'];core=[(x,y-.028,z) for x,y,z in points]
            a,b=core[1:];start=tuple(a[i]*.45+b[i]*.55 for i in range(3))
            curve_points(objects[0],points);curve_points(objects[1],core);curve_points(objects[2],[start,b])
        for front,side,x,hy,upper,lower,joint,paw,rest in legs:
            ph=phase+(math.pi if (side<0)==front else 0)
            fy=hy+math.cos(ph)*G['stride']*moving;fz=.12+max(0,math.sin(ph))*G['lift']*moving
            hip=(hy,G['hipZ'])
            ky,kz=knee((hip[0]*sy,hip[1]*sz),(fy*sy,(fz+.08)*sz),G['upper']*sz,G['lower']*sz,front)
            ky,kz=ky/sy,kz/sz
            curve_points(upper,[(x,*hip),(x,(hip[0]+ky)/2,(hip[1]+kz)/2),(x,ky,kz)])
            curve_points(lower,[(x,ky,kz),(x,(ky+fy)/2,(kz+fz+.08)/2),(x,fy,fz+.08)])
            joint.location=translated_origin(rest,(x,hy,1.03),(x,ky,kz));paw.location=(x,fy,fz)
    pose(0,0)
    return {'root':root,'pose':pose,'seat':seat,'bones':[(leg[4],leg[5],leg[6]) for leg in legs]}
