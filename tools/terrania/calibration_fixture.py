"""Simple geometric calibration fixture, not a production monster."""


def build(scene, config):
    import bpy
    from material import create_material

    root = bpy.data.objects.new("TerraniaActorRoot", None)
    scene.collection.objects.link(root)
    # Box for measuring framing and ground contact.
    vertices = [(-.3,-.25,0),(.3,-.25,0),(.3,.25,0),(-.3,.25,0),
                (-.3,-.25,.65),(.3,-.25,.65),(.3,.25,.65),(-.3,.25,.65)]
    mesh = bpy.data.meshes.new("FixtureBody")
    mesh.from_pydata(vertices, [], [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
    mesh.update()
    body = bpy.data.objects.new("FixtureBody", mesh)
    scene.collection.objects.link(body)
    body.parent = root
    body["terrania.role"] = "body"
    body.data.materials.append(create_material("FixtureStone", "stone", [.35,.48,.28], config))
    return root
