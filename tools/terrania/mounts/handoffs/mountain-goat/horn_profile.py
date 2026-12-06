"""Perfil determinístico dos dois chifres caprinos e seus anéis de crescimento."""
import math


def horn_center(side,t,profile):
    if side not in (-1,1) or not math.isfinite(t) or not 0<=t<=1:
        raise ValueError('Lado/fase inválidos para o chifre')
    values=[profile[key] for key in ('baseX','baseY','baseZ','spread','sweep','rise','arc','drop')]
    if not all(math.isfinite(v) for v in values) or profile['sweep']<=0 or profile['rise']<=0:
        raise ValueError('Perfil de chifre inválido')
    return (side*(profile['baseX']+profile['spread']*t),
            profile['baseY']+profile['sweep']*t,
            profile['baseZ']+profile['rise']*math.sin(t*math.pi*profile['arc'])-profile['drop']*t)


def horn_ring(side,t,radius,profile,segments=16):
    center=horn_center(side,t,profile)
    if not math.isfinite(radius) or radius<=0 or type(segments) is not int or segments<8:
        raise ValueError('Anel de chifre inválido')
    tangent=(side*profile['spread'],profile['sweep'],
             profile['rise']*math.pi*profile['arc']*math.cos(t*math.pi*profile['arc'])-profile['drop'])
    length=math.sqrt(sum(v*v for v in tangent));a=tuple(v/length for v in tangent)
    # Um eixo transversal e seu produto vetorial: anel perpendicular ao chifre.
    length=math.hypot(a[1],a[2]);u=(0,a[2]/length,-a[1]/length)
    v=(a[1]*u[2]-a[2]*u[1],a[2]*u[0]-a[0]*u[2],a[0]*u[1]-a[1]*u[0])
    return [tuple(center[j]+radius*(math.cos(math.tau*i/segments)*u[j]+math.sin(math.tau*i/segments)*v[j])
                  for j in range(3)) for i in range(segments+1)]
