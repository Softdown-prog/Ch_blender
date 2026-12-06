"""Candidate static Terrania tree; procedural geometry from the A7 recipe."""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

root = Path(__file__).resolve().parent
recipe = json.loads((root / "ipe-amarelo.recipe.json").read_text())
source = recipe["source"]["recipe"]
g = recipe["geometry"]
s = recipe["studio"]
p = recipe["preview"]
rng = random.Random(source["seed"])
out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, hexcode):
    def linear(c):
        c = c / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055)**2.4
    rgb = tuple(linear(int(hexcode[i:i+2], 16)) for i in (1, 3, 5))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = .92
    return m

palette = source["palette"]
wood = [material(k, palette[k]) for k in ("trunk_bottom","trunk_top","trunk_light")]
flowers = [material(k, palette[k]) for k in ("back_bottom","mid_top","front_top","highlight","front_bottom")]
verts, faces, indices = [], [], []
def tube(points, radii):
    start = len(verts)
    for i, (point, radius) in enumerate(zip(points, radii)):
        axis = (points[min(i+1,len(points)-1)] - points[max(i-1,0)]).normalized()
        ref = Vector((1,0,0)) if abs(axis.x)<.85 else Vector((0,1,0))
        u = axis.cross(ref).normalized()
        v = axis.cross(u)
        for j in range(12):
            a = j*math.tau/12
            rad = radius*(1+.045*math.sin(j*3+i))
            verts.append(point+rad*(u*math.cos(a)+v*math.sin(a)))
    for i in range(len(points)-1):
        for j in range(12):
            a=start+i*12+j
            b=start+i*12+(j+1)%12
            faces.append((a,b,b+12,a+12))
            indices.append(1 if j in (1,2,3,4,5,6) else 0)
    faces.append(tuple(start+12*(len(points)-1)+j for j in range(12)))
    indices.append(0)

def mesh(name, vs, fs, mats, ids):
    m=bpy.data.meshes.new(name)
    m.from_pydata(vs, [], fs)
    m.update()
    o=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(o)
    for mat in mats: m.materials.append(mat)
    for f,idx in zip(m.polygons,ids):
        f.material_index=idx
        f.use_smooth=True
    return o

V=Vector
base=V((0,0,0))
fork=V((.035,0,g["trunkHeight"]))
tube([base,V((-.035,.015,.35)),V((.015,0,.78)),fork],[.18,.13,.10,.085])
for i in range(6):
    a=i*math.tau/6+.14
    d=V((math.cos(a),math.sin(a),0))
    tube([base+V((0,0,.12)),d*.16+V((0,0,.065)),d*.29+V((0,0,.015))],[.07,.045,.012])

structure=source["broadleafStructure"]
assert structure["primaryForks"]==4 and structure["secondaryForks"]==10 and structure["macroMasses"]==12
centers=[]
for i in range(4):
    a=.38+i*math.tau/4
    d=V((math.cos(a),math.sin(a)*.78,0))
    joint=fork+d*.38+V((0,0,.52))
    tip=fork+d*.85+V((0,0,.92+rng.uniform(-.08,.30)))
    tube([fork,joint,tip],[.061,.043,.018])
    count=3 if i<2 else 2
    for j in range(count):
        angle=a+(j-(count-1)/2)*.73
        radial=V((math.cos(angle),math.sin(angle)*.76,0))
        end=tip+radial*rng.uniform(.15,.42)+V((0,0,rng.uniform(.31,.62)))
        mid=joint.lerp(end,.58)
        tube([joint,mid,end],[.036,.024,.009])
        centers.append(end)
    if count==2:
        centers.append(tip+V((0,0,.64)))
assert len(centers)==12
mesh("ipe trunk roots and branches",verts,faces,wood,indices)
# Individual five-petal flowers, not textured billboards or spherical crowns.
fv,ff,fi=[],[],[]
for idx,c in enumerate(centers):
    for j in range(g["flowersPerMass"]):
        az=rng.uniform(0,math.tau)
        z=rng.uniform(-1,1)
        h=math.sqrt(1-z*z)
        normal=V((h*math.cos(az),h*math.sin(az),z))
        rad=rng.uniform(.62,1)**(1/3)
        pos=c+V((normal.x*.38,normal.y*.34,normal.z*.28))*rad
        if normal.length<.001: continue
        ref=V((0,0,1)) if abs(normal.z)<.9 else V((1,0,0))
        u=normal.cross(ref).normalized()
        v=normal.cross(u).normalized()
        radius=rng.uniform(.035,.068)
        phase=rng.uniform(0,math.tau)
        shade=2 if normal.z>.25 else 1 if normal.z>-.35 else 0
        if rng.random()<.20: shade=3 if normal.z>0 else 4
        for k in range(5):
            a=phase+k*math.tau/5
            d=u*math.cos(a)+v*math.sin(a)
            side=normal.cross(d)
            start=len(fv)
            fv.extend([pos,pos+d*radius*.57+side*radius*.35+normal*radius*.10,
                       pos+d*radius+normal*radius*.23,
                       pos+d*radius*.57-side*radius*.35+normal*radius*.10,
                       pos+d*radius*.53+normal*radius*.36])
            ff.extend([(start,start+1,start+4),(start+1,start+2,start+4),
                       (start+2,start+3,start+4),(start+3,start,start+4)])
            fi.extend([shade]*4)
mesh("ipe individual flower petals",fv,ff,flowers,fi)

scene=bpy.context.scene
world=scene.world or bpy.data.worlds.new("Terrania world")
scene.world=world
world.use_nodes=True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(*s["worldColor"],1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=s["worldStrength"]
for key in ("key","fill"):
    light=s[key]
    bpy.ops.object.light_add(type="AREA", location=light["position"])
    o=bpy.context.object
    o.data.energy=light["energy"]
    o.data.size=light["size"]
    if key=="key": o.data.shape="DISK"
bpy.ops.object.camera_add(location=s["camera"])
cam=bpy.context.object
cam.rotation_euler=(V(s["target"])-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"
cam.data.ortho_scale=s["orthoScale"]
scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.samples=p["samples"]
scene.cycles.use_denoising=False
scene.render.resolution_x=scene.render.resolution_y=p["resolution"]
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
scene.render.film_transparent=True
scene.view_settings.view_transform=s["viewTransform"]
try: scene.view_settings.look="None"
except (TypeError,ValueError): pass
bpy.context.view_layer.update()
pts=[world_to_camera_view(scene,cam,o.matrix_world@v.co)
     for o in scene.objects if o.type=="MESH" for v in o.data.vertices]
bounds=[min(v.x for v in pts),min(v.y for v in pts),max(v.x for v in pts),max(v.y for v in pts)]
assert all(.015 < q < .985 for q in bounds), ("camera crop",bounds)
foot=world_to_camera_view(scene,cam,base)
report={"status":"preflight-pass","asset":"ipe-amarelo","approval":False,
        "projectedBounds":bounds,"foot":[foot.x,foot.y],
        "primaryForks":4,"secondaryForks":10,"flowerMasses":len(centers),
        "flowerCount":len(centers)*g["flowersPerMass"],
        "blenderVersion":bpy.app.version_string,
        "recipeSha256":hashlib.sha256((root/"ipe-amarelo.recipe.json").read_bytes()).hexdigest()}
(out/"preflight.json").write_text(json.dumps(report,indent=2))
scene.render.filepath=str(out/"raw.png")
bpy.ops.render.render(write_still=True)
print("IPE_CANDIDATE_RENDER",out/"raw.png")
