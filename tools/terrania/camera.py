"""Terrania actor camera: provisional orthographic calibration, independent of CH_CAMERA_V1."""
from dataclasses import dataclass
from math import cos, sin, radians, isfinite


@dataclass(frozen=True)
class CameraSpec:
    width: int
    height: int
    pivot_x: int
    pivot_y: int
    pixels_per_unit: float = 32.0
    elevation: float = 60.0

    def __post_init__(self):
        if not all(type(v) is int and 1 <= v <= 4096 for v in (self.width, self.height)):
            raise ValueError("Invalid canvas size")
        if not (type(self.pivot_x) is int and type(self.pivot_y) is int and
                0 <= self.pivot_x < self.width and 0 <= self.pivot_y < self.height):
            raise ValueError("Pivot outside canvas")
        if not (isfinite(self.pixels_per_unit) and self.pixels_per_unit > 0 and
                isfinite(self.elevation) and 0 < self.elevation <= 90):
            raise ValueError("Invalid scale or elevation")

    @property
    def ortho_scale(self):
        return self.width / self.pixels_per_unit

    @property
    def up(self):
        angle = radians(self.elevation)
        return (0.0, sin(angle), cos(angle))

    @property
    def target(self):
        dx = (self.width / 2 - self.pivot_x) / self.pixels_per_unit
        dy = (self.pivot_y - self.height / 2) / self.pixels_per_unit
        return (dx, dy * self.up[1], dy * self.up[2])

    def project(self, point):
        x, y, z = point
        return (self.pivot_x + x * self.pixels_per_unit,
                self.pivot_y - (y * self.up[1] + z * self.up[2]) * self.pixels_per_unit)


def configure_camera(scene, spec, distance=20.0):
    """Create a dedicated camera in a Blender scene; never alter the CH studio."""
    import bpy
    from mathutils import Vector
    if not isfinite(distance) or distance <= 0:
        raise ValueError("Invalid camera distance")
    data = bpy.data.cameras.new("TerraniaCamera")
    data.type = "ORTHO"
    data.sensor_fit = "HORIZONTAL"
    data.ortho_scale = spec.ortho_scale
    data.clip_end = max(1000.0, distance * 4)
    camera = bpy.data.objects.new("TerraniaCamera", data)
    scene.collection.objects.link(camera)
    angle = radians(spec.elevation)
    target = Vector(spec.target)
    camera.location = target + Vector((0.0, -cos(angle), sin(angle))) * distance
    # Explicit Euler preserves +X as screen-right, including at 90 degrees.
    camera.rotation_euler = (radians(90 - spec.elevation), 0.0, 0.0)
    scene.camera = camera
    scene.render.resolution_x = spec.width
    scene.render.resolution_y = spec.height
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1.0
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    return camera
