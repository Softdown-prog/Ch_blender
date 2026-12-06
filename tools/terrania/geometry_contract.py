"""Pure orthographic projection checks; independent of Blender for unit tests."""
import math
from runtime_contract import sheet_layout, VIEWS_V1

CONTRACT = "CH_TERRANIA_GEOMETRY_PREFLIGHT_V1"
VIEWS = VIEWS_V1  # historical API
FRAMES = tuple(f"{v}_{i}.png" for v in VIEWS for i in range(8))


def geometry_contract(version):
    sheet_layout(version)
    return f"CH_TERRANIA_GEOMETRY_PREFLIGHT_V{version}"


def frame_names(version):
    views,_ = sheet_layout(version)
    return tuple(f"{v}_{i}.png" for v in views for i in range(8))


def pose_plan(views, version):
    """Verify independent canonical root rotations before any pose evaluation."""
    names,_ = sheet_layout(version)
    expected = tuple(zip(names,(0,180,90,-90)))
    actual = tuple(views)
    if len(actual)!=len(expected):
        raise ValueError("Canonical view count changed")
    for (name,yaw),(expected_name,degrees) in zip(actual,expected):
        if name!=expected_name or not math.isfinite(yaw) or not math.isclose(yaw,math.radians(degrees),abs_tol=1e-9):
            raise ValueError("Canonical view rotation changed")
    return tuple((f"{name}_{f}.png",yaw,2*math.pi*f/6 if f<6 else 0.0,
                  0.0 if f<6 else .5 if f==6 else 1.0)
                 for name,yaw in actual for f in range(8))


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
