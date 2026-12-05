"""Pure preflight for measured actor poses, before expensive render passes."""
from math import isfinite
from dataclasses import dataclass

DIRECTIONS = ("south", "southwest", "west", "northwest", "north", "northeast", "east", "southeast")


@dataclass(frozen=True)
class Pose:
    direction: str
    frame: int
    pivot: tuple
    bounds: tuple  # left, top, right, bottom in final pixels
    min_z: float
    vertices: int
    roles: tuple = ()


def validate_poses(spec, poses, frame_count, *, required_roles=(), grounded=False, margin=2.0):
    """Reject incomplete, cropped, empty or drifting measured poses; no artistic approval."""
    if type(frame_count) is not int or not 1 <= frame_count <= 32:
        raise ValueError("Invalid frame count")
    if not isfinite(margin) or margin < 1 or 2 * margin >= min(spec.width, spec.height):
        raise ValueError("Invalid margin")
    expected = [(d, f) for d in DIRECTIONS for f in range(frame_count)]
    poses = list(poses)
    if [(p.direction, p.frame) for p in poses] != expected or any(type(p.frame) is not int for p in poses):
        raise ValueError("Missing, duplicate or unordered poses")
    errors = []
    for p in poses:
        label = f"{p.direction}:{p.frame}"
        def fail(code):
            errors.append({"pose": label, "code": code})
        if type(p.vertices) is not int or p.vertices <= 0:
            fail("EMPTY_GEOMETRY")
        if len(p.pivot) != 2 or not all(isfinite(v) for v in p.pivot) or max(abs(p.pivot[0]-spec.pivot_x), abs(p.pivot[1]-spec.pivot_y)) > 0.01:
            fail("PIVOT_DRIFT")
        if len(p.bounds) != 4 or not all(isfinite(v) for v in p.bounds):
            fail("INVALID_BOUNDS")
        else:
            x0, y0, x1, y1 = p.bounds
            if x1 <= x0 or y1 <= y0:
                fail("EMPTY_BOUNDS")
            elif x0 < margin or y0 < margin or x1 > spec.width-margin or y1 > spec.height-margin:
                fail("CAMERA_CROP")
        if not isfinite(p.min_z) or p.min_z < -0.05:
            fail("BELOW_GROUND")
        elif grounded and p.min_z > 0.05:
            fail("NO_GROUND_CONTACT")
        if not set(required_roles).issubset(p.roles):
            fail("MISSING_ROLE")
    return {"contract": "CH_TERRANIA_PREFLIGHT_V1", "status": "fail" if errors else "pass",
            "poseCount": len(poses), "errors": errors, "promotion": "candidate-not-approved"}
