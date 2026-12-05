"""Measure evaluated Blender meshes in every requested pose; no render or promotion."""
from math import radians, isfinite

from geometry_gate import DIRECTIONS, Pose, validate_poses


def preflight(scene, root, spec, frames, *, required_roles=(), grounded=False, margin=2.0):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    frames = tuple(frames)
    if not 1 <= len(frames) <= 32 or any(type(f) is not int for f in frames) or any(a >= b for a, b in zip(frames, frames[1:])):
        raise ValueError("Frames must be strictly increasing integers (1..32 samples)")
    if root.type != "EMPTY" or root.parent is not None or root.name not in scene.objects:
        raise ValueError("Expected an unparented actor root in scene")
    if scene.camera is None or scene.camera.data.type != "ORTHO":
        raise ValueError("Expected orthographic camera")
    if len(scene.view_layers) != 1:
        raise ValueError("Use one dedicated view layer")
    camera = scene.camera
    original_frame, original_subframe = scene.frame_current, scene.frame_subframe
    original_mode, original_rotation = root.rotation_mode, root.rotation_euler.copy()
    if original_mode != "XYZ":
        raise ValueError("Actor direction root must use XYZ Euler rotation")
    poses = []

    def project(point):
        p = world_to_camera_view(scene, camera, point)
        if not all(isfinite(v) for v in p) or not camera.data.clip_start < p.z < camera.data.clip_end:
            raise ValueError("Geometry outside camera depth range")
        return (p.x * spec.width, (1 - p.y) * spec.height)

    def belongs(obj):
        parent = obj.parent
        while parent is not None:
            if parent == root:
                return True
            parent = parent.parent
        return False

    try:
        with bpy.context.temp_override(scene=scene, view_layer=scene.view_layers[0]):
            for direction_index, direction in enumerate(DIRECTIONS):
                for index, frame in enumerate(frames):
                    scene.frame_set(frame)
                    root.rotation_euler = (0, 0, radians(-45 * direction_index))
                    bpy.context.view_layer.update()
                    dg = bpy.context.evaluated_depsgraph_get()
                    evaluated_root = root.evaluated_get(dg)
                    if evaluated_root.matrix_world.translation.length > 0.0001 or any(abs(v-1) > 0.0001 for v in evaluated_root.matrix_world.to_scale()):
                        raise ValueError("Actor root translated or scaled")
                    render = scene.render
                    if (scene.camera != camera or camera.data.type != "ORTHO" or
                            (render.resolution_x, render.resolution_y, render.resolution_percentage) != (spec.width, spec.height, 100) or
                            render.pixel_aspect_x != render.pixel_aspect_y or not render.film_transparent):
                        raise ValueError("Camera or render settings changed")
                    for point in [(0,0,0), (1,0,0), (0,1,0), (0,0,1)]:
                        actual = project(Vector(point))
                        if max(abs(a-b) for a,b in zip(actual,spec.project(point))) > 0.01:
                            raise ValueError("Camera projection drift")
                    bounds = [float("inf"), float("inf"), -float("inf"), -float("inf")]
                    min_z, count, roles = float("inf"), 0, set()
                    for instance in dg.object_instances:
                        if instance.is_instance:
                            raise ValueError("Instanced geometry is not supported by this preflight")
                    for obj in scene.objects:
                        if obj.hide_render or obj.type in {"EMPTY", "ARMATURE", "CAMERA", "LIGHT"}:
                            continue
                        if obj.type != "MESH" or not belongs(obj):
                            raise ValueError("Unexpected renderable object outside actor mesh contract")
                        if obj.name not in bpy.context.view_layer.objects or obj.hide_get():
                            raise ValueError("Render-visible mesh missing from evaluated view")
                        if any(m.show_render != m.show_viewport for m in obj.modifiers):
                            raise ValueError("Render/viewport modifier visibility differs")
                        evaluated = obj.evaluated_get(dg)
                        mesh = evaluated.to_mesh()
                        try:
                            if not mesh or not mesh.polygons:
                                raise ValueError("Empty evaluated mesh: " + obj.name)
                            for vertex in mesh.vertices:
                                point = evaluated.matrix_world @ vertex.co
                                x, y = project(point)
                                bounds = [min(bounds[0],x), min(bounds[1],y), max(bounds[2],x), max(bounds[3],y)]
                                min_z = min(min_z, point.z)
                                count += 1
                            role = obj.get("terrania.role")
                            if isinstance(role, str) and role:
                                roles.add(role)
                        finally:
                            evaluated.to_mesh_clear()
                    poses.append(Pose(direction, index, project(evaluated_root.matrix_world.translation), tuple(bounds), min_z, count, tuple(sorted(roles))))
    finally:
        scene.frame_set(original_frame, subframe=original_subframe)
        root.rotation_euler = original_rotation
    return validate_poses(spec, poses, len(frames), required_roles=required_roles, grounded=grounded, margin=margin)
