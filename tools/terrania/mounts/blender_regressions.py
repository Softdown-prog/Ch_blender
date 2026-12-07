"""Regressão real do helper Blender: origem aplicada não pode duplicar posição."""
from equine_ik import translated_origin


def center(obj):
    from mathutils import Vector
    return obj.matrix_world@(sum((Vector(corner) for corner in obj.bound_box),Vector())/8)


def check_origin_recovery(kit):
    import bpy
    import math
    from mathutils import Vector
    kit.reset()
    root=kit.empty('regression-root',(0,0,0))
    mesh=kit.sphere('regression-joint',(1,2,3),(.2,.2,.2),kit.mat('regression-mat',(.1,.1,.1)),parent=root)
    rest=tuple(mesh.location)
    root.scale=(1.08,1.14,1);root.rotation_euler.z=math.pi/4
    target=(2,4,6)
    mesh.location=target
    bpy.context.view_layer.update()
    expected=root.matrix_world@Vector(target)
    if (center(mesh)-expected).length<.1:
        raise ValueError('O mutante de origem aplicada não reproduziu a regressão')
    mesh.location=translated_origin(rest,(1,2,3),target)
    bpy.context.view_layer.update()
    error=(center(mesh)-expected).length
    if error>1e-5:raise ValueError('O delta não corrigiu a posição da articulação')
    return {'appliedOriginMutantRejected':True,'recoveredCenterError':error}
