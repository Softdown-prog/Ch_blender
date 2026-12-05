"""Isolated Terrania actor studio; candidate values, no City Horizon changes."""
import hashlib
import json
from math import isfinite
from pathlib import Path

from camera import configure_camera


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, low, high):
    return type(value) in (int, float) and isfinite(value) and low <= value <= high


def vector(value, low, high):
    return isinstance(value, list) and len(value) == 3 and all(number(v, low, high) for v in value)


def validate(config):
    require(config.get("contract") == "CH_TERRANIA_STUDIO_CANDIDATE_V1", "Wrong studio contract")
    render = config["render"]
    require(render["engine"] == "CYCLES" and render["device"] == "CPU", "Expected CPU Cycles")
    require(type(render["samples"]) is int and 1 <= render["samples"] <= 256, "Invalid samples")
    require(type(render["seed"]) is int and 0 <= render["seed"] <= 2147483647, "Invalid seed")
    require(type(render["denoising"]) is bool, "Invalid denoising flag")
    require(render["viewTransform"] == "Standard" and number(render["exposure"], -5, 5) and number(render["gamma"], 0.1, 5), "Invalid color settings")
    world = config["world"]
    require(vector(world["color"], 0, 1) and number(world["strength"], 0, 2), "Invalid world")
    require([light["name"] for light in config["lights"]] == ["key", "fill", "rim"], "Invalid light roles/order")
    for light in config["lights"]:
        require(vector(light["location"], -100, 100) and light["location"][2] > 0, "Invalid light position")
        require(vector(light["color"], 0, 1) and number(light["energy"], 1, 2000) and number(light["size"], 0.1, 20), "Invalid light settings")
    require(set(config["materials"]) == {"skin", "shell", "stone", "metal", "cloth"}, "Invalid material roles")
    for material in config["materials"].values():
        require(number(material["roughness"], 0, 1) and number(material["metallic"], 0, 1), "Invalid material settings")
    return config


def load_studio():
    return validate(json.loads(Path(__file__).with_name("studio.json").read_text(encoding="utf-8")))


def fingerprint(config):
    validate(config)
    return hashlib.sha256(json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def configure_studio(scene, spec, config):
    """Use only a fresh, dedicated scene; no floor or baked ground shadow."""
    import bpy
    from mathutils import Vector

    validate(config)
    require(not scene.objects and scene.camera is None, "Studio requires a fresh scene")
    render = config["render"]
    scene.render.engine = render["engine"]
    scene.cycles.device = render["device"]
    scene.cycles.samples = render["samples"]
    scene.cycles.seed = render["seed"]
    scene.cycles.use_animated_seed = False
    scene.cycles.use_denoising = render["denoising"]
    scene.view_settings.view_transform = render["viewTransform"]
    scene.view_settings.look = "None"
    scene.view_settings.exposure = render["exposure"]
    scene.view_settings.gamma = render["gamma"]
    world = bpy.data.worlds.new("TerraniaWorld")
    world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (*config["world"]["color"], 1.0)
    background.inputs["Strength"].default_value = config["world"]["strength"]
    scene.world = world
    camera = configure_camera(scene, spec)
    for item in config["lights"]:
        light = bpy.data.lights.new("Terrania_" + item["name"], "AREA")
        light.energy = item["energy"]
        light.color = item["color"]
        light.shape = "DISK"
        light.size = item["size"]
        obj = bpy.data.objects.new(light.name, light)
        scene.collection.objects.link(obj)
        obj.location = item["location"]
        obj.rotation_euler = (-Vector(obj.location)).to_track_quat("-Z", "Y").to_euler()
    scene["terrania.studioFingerprint"] = fingerprint(config)
    return camera
