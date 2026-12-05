"""Terrania material roles; each asset supplies its own linear RGB palette."""
from studio import require, validate, vector


def create_material(name, role, color, config):
    import bpy

    validate(config)
    require(role in config["materials"], "Unknown material role")
    require(isinstance(name, str) and bool(name.strip()), "Missing material name")
    require(vector(color, 0, 1), "Expected linear RGB color")
    values = config["materials"][role]
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = values["roughness"]
    shader.inputs["Metallic"].default_value = values["metallic"]
    material.diffuse_color = (*color, 1.0)
    material["terrania.role"] = role
    return material
