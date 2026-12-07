"""Bode Montanhês Gigante: caprino compacto, pelagem, chifres e cascos próprios.

Receita derivada do piloto equino; estúdio e execução pertencem ao runner.
O cavaleiro continua no Terrania, separado do animal.
"""
import math
import kit as k
from equine_ik import knee,translated_origin
from horn_profile import horn_center,horn_ring


def build(R):
    M=k.materials(R)
    root=k.empty('goat-root',(0,0,0))
    body=k.empty('caprine-body',(0,0,0),root)
    head=k.empty('caprine-head',(0,-1.28,3.0),body)
    tail=k.empty('short-tail',(0,1.08,2.10),body)
    coat,cream,ridge,leather,cloth,trim,iron=(M[name] for name in ('coat','cream','ridge','leather','cloth','trim','iron'))

    # Tronco curto, tórax largo e pescoço espesso; não reutiliza a malha equina.
    k.merge('continuous-caprine-anatomy',[
        k.sphere('ribcage',(0,0,1.87),(.70,1.00,.62),coat,sub=4),
        k.sphere('shoulders',(0,-.65,1.93),(.74,.49,.68),coat,sub=4),
        k.sphere('haunches',(0,.65,1.86),(.70,.52,.65),coat,sub=4),
        k.sphere('chest',(0,-.87,1.84),(.52,.40,.50),coat,sub=4),
        k.sphere('neck-base',(0,-.89,2.37),(.46,.39,.60),coat,sub=4),
        k.sphere('neck-upper',(0,-1.19,2.79),(.35,.34,.52),coat,sub=4)],
        coat,parent=body,voxel=.04)
    k.sphere('cream-chest',(0,-1.02,1.99),(.45,.31,.55),cream,sub=4,parent=body)
    k.sphere('warm-belly',(0,.07,1.47),(.57,.78,.26),cream,sub=3,parent=body)
    k.sphere('dark-shoulder-ridge',(0,-.72,2.48),(.19,.49,.13),ridge,sub=3,parent=body)
    for side in (-1,1):
        k.sphere(f'haunch-muscle-{side}',(side*.51,.66,1.81),(.23,.40,.44),coat,sub=3,parent=body)
        for i in range(10):
            t=i/9;y=-.80+t*1.52;z=1.83+math.sin(i*1.7)*.08
            k.tube(f'flank-fur-{side}-{i}',[(side*.63,y,z),(side*.72,y+.04,z-.15),(side*.68,y+.10,z-.31)],
                   [.059,.043,.006],cream if i%3==0 else coat,parent=body,res=5)
        for i in range(7):
            t=i/6;y=-1.13+t*.32;z=2.70-t*.66
            k.tube(f'neck-lock-{side}-{i}',[(side*.24,y,z),(side*.38,y+.10,z-.16),(side*.36,y+.17,z-.33)],
                   [.060,.046,.007],cream if i%2 else coat,parent=body,res=6)

    # Cabeça arqueada curta, focinho quadrado, olhos laterais de pupila horizontal.
    k.merge('caprine-skull',[
        k.sphere('poll',(0,-1.37,3.10),(.32,.35,.36),coat,sub=4),
        k.sphere('nose-bridge',(0,-1.70,2.98),(.25,.43,.25),coat,sub=4),
        k.sphere('jaw',(0,-1.62,2.83),(.27,.36,.24),cream,sub=4)],coat,parent=head,voxel=.025)
    k.sphere('square-muzzle',(0,-2.02,2.76),(.28,.24,.18),M['muzzle'],sub=4,parent=head)
    k.sphere('lower-lip',(0,-2.01,2.63),(.21,.17,.045),M['muzzle'],sub=3,parent=head)
    k.tube('mouth-seam',[(-.21,-2.17,2.66),(0,-2.25,2.64),(.21,-2.17,2.66)],
           [.013,.016,.013],M['dark'],parent=head)
    for side in (-1,1):
        k.sphere(f'nostril-{side}',(side*.17,-2.23,2.81),(.048,.027,.035),M['dark'],sub=3,parent=head)
        k.sphere(f'cheek-{side}',(side*.245,-1.51,2.96),(.15,.24,.22),cream,sub=3,parent=head)
        k.sphere(f'brow-{side}',(side*.29,-1.62,3.24),(.115,.17,.056),coat,sub=3,parent=head)
        k.sphere(f'eye-socket-{side}',(side*.317,-1.64,3.15),(.079,.10,.082),M['dark'],sub=3,parent=head)
        k.sphere(f'gold-iris-{side}',(side*.371,-1.65,3.15),(.024,.066,.058),M['iris'],sub=3,parent=head)
        k.sphere(f'horizontal-pupil-{side}',(side*.393,-1.66,3.15),(.011,.047,.012),M['pupil'],sub=3,parent=head)
        k.sphere(f'eye-glint-{side}',(side*.403,-1.685,3.174),(.009,.012,.010),M['highlight'],sub=2,parent=head)
        k.sphere(f'lateral-ear-{side}',(side*.50,-1.20,3.17),(.32,.13,.10),coat,
                 sub=4,parent=head,rot=(0,side*.09,side*.28))
        k.sphere(f'inner-ear-{side}',(side*.51,-1.25,3.19),(.22,.048,.055),M['ear'],
                 sub=3,parent=head,rot=(0,side*.09,side*.28))

    # Dois chifres reais: curva varrida para trás, anéis perpendiculares ao eixo.
    H=R['horns']
    for side in (-1,1):
        steps=18
        points=[horn_center(side,i/steps,H) for i in range(steps+1)]
        radii=[H['baseRadius']*(1-i/steps)**1.2+H['tipRadius'] for i in range(steps+1)]
        k.tube(f'curved-horn-{side}',points,radii,M['horn'],parent=head,res=8)
        for i in range(1,H['rings']+1):
            t=i/(H['rings']+1)
            radius=H['baseRadius']*(1-t)**1.2+H['tipRadius']+.003
            ring=horn_ring(side,t,radius,H)
            k.tube(f'growth-ring-{side}-{i}',ring,[.014]*len(ring),M['hornRing'],parent=head,res=4)
    for i in range(5):
        x=(i-2)*.065
        k.tube(f'forelock-{i}',[(x,-1.44,3.36),(x+.018,-1.54,3.47),(x+.025,-1.62,3.31)],
               [.040,.042,.006],cream,parent=head,res=5)
    for i in range(11):
        x=(i%4-1.5)*.055;y=-1.92+(i//4)*.035;z=2.66
        k.tube(f'pointed-beard-{i}',[(x,y,z),(x*.75,y+.045,z-.22),(x*.30,y+.12,z-.47-(i%3)*.025)],
               [.045,.033,.004],cream if i%3 else ridge,parent=head,res=6)
    for i in range(7):
        x=(i%3-1)*.055
        k.tube(f'upright-tail-lock-{i}',[(x,1.09,2.10),(x,1.36,2.34),(x+.015,1.54,2.37-i%2*.045)],
               [.085,.067,.008],cream if i%2 else coat,parent=tail,res=6)

    # Cabresto macio; não usa ferraduras nem freio de cavalo.
    for side in (-1,1):
        k.tube(f'halter-cheek-{side}',[(side*.30,-1.22,3.20),(side*.31,-1.72,2.90),(side*.28,-1.99,2.77)],
               [.025,.023,.022],leather,parent=head,res=6)
        k.tube(f'rein-{side}',[(side*.28,-1.99,2.79),(side*.59,-.80,2.73),(side*.43,-.25,R['rider']['seatModel'][2]+.28)],
               [.015,.015,.012],leather,parent=body,res=8)
    k.tube('noseband',[(-.27,-2.02,2.88),(0,-2.22,2.89),(.27,-2.02,2.88)],
           [.025]*3,leather,parent=head,res=6)

    # Sela própria de dorso curto, manta, costura, cilha e estribos.
    seat_z=R['rider']['seatModel'][2]
    for side in (-1,1):
        k.sphere(f'blanket-{side}',(side*.65,.01,2.25),(.15,.53,.31),cloth,sub=4,parent=body)
        k.tube(f'blanket-trim-{side}',[(side*.75,-.47,2.38),(side*.79,-.46,2.05),(side*.79,.0,1.94),
                   (side*.78,.47,2.05),(side*.73,.47,2.38)],[.022]*5,trim,parent=body,res=7)
        k.sphere(f'leather-fender-{side}',(side*.785,-.08,2.24),(.040,.26,.24),leather,sub=3,parent=body)
        k.tube(f'girth-{side}',[(side*.49,-.12,seat_z-.14),(side*.72,-.12,1.88),(side*.46,-.12,1.29),(0,-.12,1.22)],
               [.044]*4,leather,parent=body,res=6)
        k.tube(f'stirrup-leather-{side}',[(side*.43,-.22,seat_z-.12),(side*.64,-.22,seat_z-.37),(side*.67,-.22,seat_z-.61)],
               [.023,.021,.021],leather,parent=body,res=6)
        ring=[(side*.68,-.22+math.cos(math.tau*i/16)*.095,seat_z-.62+math.sin(math.tau*i/16)*.10) for i in range(17)]
        k.tube(f'iron-stirrup-{side}',ring,[.018]*17,iron,parent=body,res=4)
        for i in range(8):
            k.sphere(f'seat-stitch-{side}-{i}',(side*.40,-.28+i*.08,seat_z-.018),(.011,.021,.009),trim,sub=2,parent=body)
    k.sphere('saddle-seat',(0,.015,seat_z-.12),(.42,.46,.12),leather,sub=4,parent=body)
    k.tube('cantle',[(-.39,.39,seat_z-.08),(0,.45,seat_z+.12),(.39,.39,seat_z-.08)],
           [.075,.085,.075],leather,parent=body,res=6)
    k.tube('pommel',[(-.36,-.35,seat_z-.09),(0,-.41,seat_z+.10),(.36,-.35,seat_z-.09)],
           [.065,.075,.065],leather,parent=body,res=6)
    k.sphere('pommel-cap',(0,-.41,seat_z+.11),(.052,.042,.035),trim,sub=3,parent=body)
    seat=k.empty('rider-seat-socket',tuple(R['rider']['seatModel']),body)

    G=R['gait'];legs=[]
    for front in (True,False):
        for side in (-1,1):
            x=side*G['hipX'];hy=G['frontY'] if front else G['rearY'];name=f'{"front" if front else "rear"}-{side}'
            upper=k.tube('upper-'+name,[(x,hy,G['hipZ']),(x,hy,1.20),(x,hy,.85)],
                         [.175,.13,.085],coat,parent=root,res=6)
            lower=k.tube('lower-'+name,[(x,hy,.85),(x,hy,.52),(x,hy,.20)],
                         [.082,.068,.06],M['dark'],parent=root,res=6)
            joint=k.sphere('joint-'+name,(x,hy,.85),(.105,.115,.11),coat,sub=3,parent=root)
            hoof=k.empty('hoof-'+name,(x,hy,.12),root)
            for half in (-1,1):
                k.sphere(f'cloven-half-{name}-{half}',(x+half*.073,hy-.055,.105),(.065,.16,.105),M['hoof'],sub=3,parent=hoof)
                k.sphere(f'dewclaw-{name}-{half}',(x+half*.080,hy+.075,.23),(.037,.053,.044),M['hoof'],sub=2,parent=hoof)
            k.sphere('fetlock-'+name,(x,hy,.29),(.11,.12,.14),cream,sub=3,parent=hoof)
            legs.append((front,side,x,hy,upper,lower,joint,hoof,tuple(joint.location)))
    sx,sy,sz=R['model']['axisScale'];root.scale=(sx,sy,sz)
    world_per_model=R['registry']['cell']/R['registry']['pxPerUnit']/R['stage']['box']

    def curve_points(ob,points):
        for bp,point in zip(ob.data.splines[0].bezier_points,points):bp.co=point

    def pose(phase,moving):
        body.location.z=abs(math.sin(phase))*G['bobWorldUnits']*moving/(world_per_model*sz*math.cos(math.radians(k.ELEVATION)))
        head.rotation_euler.x=math.sin(phase*2)*.012*moving
        tail.rotation_euler.z=math.cos(phase)*.06*moving
        for front,side,x,hy,upper,lower,joint,hoof,rest in legs:
            ph=phase+(math.pi if (side<0)==front else 0)
            fy=hy+math.cos(ph)*G['stride']*moving;fz=.12+max(0,math.sin(ph))*G['lift']*moving
            hip=(hy,G['hipZ'])
            ky,kz=knee((hip[0]*sy,hip[1]*sz),(fy*sy,(fz+.08)*sz),G['upper']*sz,G['lower']*sz,front)
            ky,kz=ky/sy,kz/sz
            curve_points(upper,[(x,*hip),(x,(hip[0]+ky)/2,(hip[1]+kz)/2),(x,ky,kz)])
            curve_points(lower,[(x,ky,kz),(x,(ky+fy)/2,(kz+fz+.08)/2),(x,fy,fz+.08)])
            joint.location=translated_origin(rest,(x,hy,.85),(x,ky,kz));hoof.location=(x,fy,fz)
    pose(0,0)
    return {'root':root,'pose':pose,'seat':seat,'bones':[(leg[4],leg[5],leg[6]) for leg in legs]}
