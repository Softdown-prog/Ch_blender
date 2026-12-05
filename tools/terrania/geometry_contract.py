"""Pure orthographic projection checks; independent of Blender for unit tests."""
import math

CONTRACT = "CH_TERRANIA_GEOMETRY_PREFLIGHT_V1"
VIEWS = ("front", "back", "side")
FRAMES = tuple(f"{v}_{i}.png" for v in VIEWS for i in range(8))


def projected_bounds(points, frame, resolution, clip, margin=2):
    """Points in camera-local coordinates, camera looking along -Z."""
    left, right, bottom, top = frame
    near, far = clip
    if not all(math.isfinite(x) for x in (*frame, *clip)) or not (
            right > left and top > bottom and 0 < near < far and resolution > 2 * margin >= 0):
        raise ValueError("Invalid orthographic camera")
    lo = [math.inf] * 3
    hi = [-math.inf] * 3
    count = 0
    for x, y, z in points:
        if not all(math.isfinite(v) for v in (x,y,z)):
            raise ValueError("Nonfinite geometry")
        v = ((x-left)/(right-left)*resolution, (top-y)/(top-bottom)*resolution, -z)
        for i in range(3):
            lo[i] = min(lo[i], v[i])
            hi[i] = max(hi[i], v[i])
        count += 1
    if not count:
        raise ValueError("No renderable geometry")
    if lo[2] < near or hi[2] > far:
        raise ValueError("Geometry intersects camera depth clip")
    clearance = min(lo[0], lo[1], resolution-hi[0], resolution-hi[1])
    if clearance < margin:
        raise ValueError(f"Camera margin {clearance:.2f}px below {margin}px")
    return {"boundsPx":[round(lo[0],4),round(lo[1],4),round(hi[0],4),round(hi[1],4)],
            "clearancePx":round(clearance,4),"vertices":count}
