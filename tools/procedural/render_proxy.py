"""Experimental terrain preview; never a production asset or a full-world render."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from planner import build_plan

ROOT = Path("/out")


def load(name):
    return json.loads((ROOT / name).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def material(name, color=None, image=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    if image:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.interpolation = "Linear"
        shader = nodes.new("ShaderNodeEmission")
        mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Color"])
    else:
        shader = nodes.new("ShaderNodeBsdfPrincipled")
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = .85
    mat.node_tree.links.new(shader.outputs[0], out.inputs["Surface"])
    return mat


def ground(cx, cy, ox, oy, image):
    verts = [(ox+x, oy-y, 0) for y in range(17) for x in range(17)]
    faces = [(y*17+x, (y+1)*17+x, (y+1)*17+x+1, y*17+x+1)
             for y in range(16) for x in range(16)]
    mesh = bpy.data.meshes.new(f"terrain_{cx}_{cy}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="source")
    for poly in mesh.polygons:
        for idx in poly.loop_indices:
            vertex = mesh.vertices[mesh.loops[idx].vertex_index].co
            uv.data[idx].uv = ((vertex.x-ox)/16, 1+(vertex.y-oy)/16)
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material(mesh.name, image=image))
    return obj


def prototypes():
    specs = {"tree": (0.12, .28, .075), "rock": (.28, .26, .23), "glacier": (.46, .72, .82)}
    meshes = {}
    for role, color in specs.items():
        if role == "tree":
            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=.42, depth=1.5)
        elif role == "rock":
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.39)
        else:
            bpy.ops.mesh.primitive_cube_add(size=.65)
        obj = bpy.context.object
        mesh = obj.data
        mesh.materials.append(material(role, color))
        mesh.use_fake_user = True
        meshes[role] = mesh
        bpy.data.objects.remove(obj, do_unlink=True)
    return meshes


def verify_and_build(observations, plan, reference):
    if build_plan(observations) != plan:
        raise ValueError("plan does not match observations")
    if reference["revision"] != plan["source"]["revision"] or reference["seed"] != plan["seed"]:
        raise ValueError("source reference identity mismatch")
    expected_keys = {(c["cx"], c["cy"]) for c in observations["chunks"]}
    refs = {(c["cx"], c["cy"]): c for c in reference["chunks"]}
    if set(refs) != expected_keys or len(reference["chunks"]) != len(refs):
        raise ValueError("reference coverage mismatch")
    meshes = prototypes()
    expected, actual = Counter(), Counter()
    layout = []
    for i, (sample, section) in enumerate(zip(observations["chunks"], plan["chunks"], strict=True)):
        cx, cy = sample["cx"], sample["cy"]
        ox, oy = (i % 4)*19, -(i//4)*19
        ref = refs[(cx,cy)]
        path = ROOT / "reference" / f"{cx}_{cy}.png"
        if ref["file"] != f"reference/{cx}_{cy}.png" or digest(path) != ref["sha256"]:
            raise ValueError("reference image hash mismatch")
        image = bpy.data.images.load(str(path), check_existing=True)
        if tuple(image.size) != (512,512):
            raise ValueError("reference dimensions mismatch")
        obj = ground(cx,cy,ox,oy,image)
        for poly in obj.data.polygons:
            center = sum((obj.data.vertices[j].co for j in poly.vertices), Vector()) / 4
            actual[("ground", cx*16+math.floor(center.x-ox), cy*16+math.floor(oy-center.y))] += 1
        for j, tile in enumerate(sample["tiles"]):
            x, y = cx*16+j%16, cy*16+j//16
            expected[("ground",x,y)] += 1
            if tile["tree"]:
                expected[("tree",x,y)] += 1
            if tile["glacier"]:
                expected[("glacier",x,y)] += 1
            elif tile["rock"]:
                expected[("rock",x,y)] += 1
        for asset, instances in section["instances"].items():
            role = asset.split("/",1)[1]
            if role.startswith("ground:"):
                continue
            for x,y,detail in instances:
                obj = bpy.data.objects.new(role, meshes[role])
                bpy.context.collection.objects.link(obj)
                size = .8 + .4*detail
                obj.scale = (size,size,size)
                height = {"tree": .75,"rock": .39,"glacier": .325}[role]
                obj.location = (ox+x-cx*16+.5, oy-(y-cy*16)-.5, height*size)
                actual[(role,cx*16+math.floor(obj.location.x-ox),cy*16+math.floor(oy-obj.location.y))] += 1
        layout.append({"cx":cx,"cy":cy,"displayOrigin":[ox,oy]})
    if actual != expected:
        raise ValueError("scene placement mismatch")
    return {"groundFaces":sum(v for k,v in actual.items() if k[0]=="ground"),
            "props":sum(v for k,v in actual.items() if k[0]!="ground"),
            "placementMismatches":0,"layout":layout}


def render(layout):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x = 1536
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    # Empty factory settings do not create a World datablock.
    world = bpy.data.worlds.new("Procedural preview world")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (.25, .25, .25, 1)
    background.inputs["Strength"].default_value = .5
    bpy.ops.object.light_add(type="SUN", location=(20,-10,30))
    bpy.context.object.rotation_euler = (.4,-.4,-.2)
    bpy.context.object.data.energy = 2
    bpy.ops.object.camera_add()
    camera = bpy.context.object
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 80
    target = Vector((36.5,-17.5,0))
    files = []
    for name, offset in [("top",Vector((0,0,90))),("oblique",Vector((0,-45,80)))]:
        camera.location = target + offset
        camera.rotation_euler = (0,0,0) if name == "top" else (target-camera.location).to_track_quat("-Z","Y").to_euler()
        bpy.context.view_layer.update()
        if name == "top":
            for patch in layout:
                ox, oy = patch["displayOrigin"]
                corners = [world_to_camera_view(scene, camera, Vector(p))
                           for p in ((ox,oy,0),(ox+16,oy-16,0))]
                patch["topBoundsPx"] = [corners[0].x*1536, (1-corners[0].y)*1024,
                                        corners[1].x*1536, (1-corners[1].y)*1024]
        path = ROOT / f"proxy-{name}.png"
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        if not path.is_file() or not path.stat().st_size:
            raise RuntimeError("render missing")
        files.append({"file":path.name,"sha256":digest(path),"bytes":path.stat().st_size})
    return files


def main():
    if tuple(bpy.app.version) != (5,3,0):
        raise RuntimeError("unexpected Blender version")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    observations, plan, reference = (load(n) for n in ("observations.json","plan.json","reference.json"))
    report = verify_and_build(observations,plan,reference)
    report.update(contract="CH_PROCEDURAL_PROXY_V1",status="candidate-not-approved",
                  inputSha256=plan["inputSha256"],revision=plan["source"]["revision"],
                  seed=plan["seed"],blender=bpy.app.version_string,
                  ground="original terrain painter texture on flat mesh",
                  unresolved=["true height","building geometry","prop shape and materials","full game composition","artistic fidelity"],
                  renders=render(report["layout"]))
    (ROOT/"proxy-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print("CH_PROCEDURAL_PROXY "+json.dumps(report,separators=(",",":")))


if __name__ == "__main__":
    main()
