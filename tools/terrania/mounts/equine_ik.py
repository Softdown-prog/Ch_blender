"""Joelho equino em Y/Z: dois ossos constantes, anterior e jarrete opostos."""
import math


def translated_origin(rest_location,original_center,target_center):
    """Move pelo delta: o helper Blender pode já ter aplicado a posição à malha."""
    return tuple(rest+target-original for rest,original,target in zip(rest_location,original_center,target_center))


def knee(hip, foot, upper, lower, front):
    hy,hz = hip
    fy,fz = foot
    dy,dz = fy-hy,fz-hz
    distance = math.hypot(dy,dz)
    if not all(math.isfinite(v) for v in (*hip,*foot,upper,lower)) or min(upper,lower,distance)<=0:
        raise ValueError('Medida não finita ou osso vazio')
    if distance>upper+lower+1e-9 or distance<abs(upper-lower)-1e-9:
        raise ValueError('Pata fora do alcance dos dois ossos')
    along = (upper*upper-lower*lower+distance*distance)/(2*distance)
    height = math.sqrt(max(0,upper*upper-along*along))
    sign = -1 if front else 1
    return (hy+along*dy/distance+sign*height*(-dz/distance),
            hz+along*dz/distance+sign*height*(dy/distance))
