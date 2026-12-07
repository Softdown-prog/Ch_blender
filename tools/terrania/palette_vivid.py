"""Optional vivid color candidates for Terrania scene-linear material recipes.

This does not modify the canonical studio, render jobs or approved recipes.
Colors are edited in display (sRGB) space and converted back to scene-linear RGB.
Only explicitly selected, non-emissive material roles are affected.
"""
import argparse
import colorsys
import copy
import json
import math
from pathlib import Path

from material_library import display_hex, linear_to_srgb, srgb_to_linear, validate_spec

CONTRACT = "CH_TERRANIA_PALETTE_CANDIDATE_V1"
PROFILES = {
    "vivo-natural": {"chroma": 0.26, "lift": 0.035},
    "vivo-fantasia": {"chroma": 0.40, "lift": 0.06},
}
COLOR_FIELDS = {
    "plain": ("color",),
    "fur": ("base", "tip"),
    "feather": ("base", "sheen"),
    "crystal": ("color",),
}


def _intensity(value):
    if type(value) not in (float, int) or not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError("Intensity must be a finite number in [0,1]")
    return float(value)


def vivid_rgb(color, profile="vivo-natural", intensity=1):
    """Preserve hue and near-neutral/dark colors; brighten without clipping white."""
    if profile not in PROFILES:
        raise ValueError("Unknown palette profile")
    _intensity(intensity)
    if not isinstance(color, list) or len(color) != 3:
        raise ValueError("Expected three scene-linear RGB channels")
    channels = []
    for value in color:
        if type(value) not in (float, int) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("Invalid scene-linear RGB channel")
        channels.append(float(value))
    if intensity == 0:
        return list(color)
    display = [linear_to_srgb(x) for x in channels]
    hue, saturation, value = colorsys.rgb_to_hsv(*display)
    # Neutral stones, bone and cloth, near-black outlines, pale snow/white:
    # preserve their tonal identity rather than tinting everything.
    if saturation < 0.12 or value < 0.09:
        return list(color)
    settings = PROFILES[profile]
    gain = settings["chroma"] * intensity
    new_s = min(0.985, saturation + (1.0 - saturation) * gain)
    # Headroom instead of multiplying channels: no blown-out bright flowers.
    new_v = value + (1.0 - value) * settings["lift"] * intensity
    enhanced = colorsys.hsv_to_rgb(hue, new_s, new_v)
    return [round(srgb_to_linear(min(1.0, max(0.0, x))), 8) for x in enhanced]


def tune_recipe(recipe, roles, profile="vivo-natural", intensity=1):
    """Return separate candidate recipe and compact before/after input swatches."""
    if profile not in PROFILES:
        raise ValueError("Unknown palette profile")
    _intensity(intensity)
    if not isinstance(recipe, dict) or not isinstance(recipe.get("materials"), dict):
        raise ValueError("Recipe requires a materials object")
    if not isinstance(roles, (list, tuple)) or not roles or len(set(roles)) != len(roles) or any(
        not isinstance(role, str) or not role for role in roles
    ):
        raise ValueError("Select unique, explicit material roles")
    materials = recipe["materials"]
    unknown = [role for role in roles if role not in materials]
    if unknown:
        raise ValueError("Unknown material roles: " + ", ".join(unknown))
    candidate = copy.deepcopy(recipe)
    changed = []
    for role in roles:
        spec = candidate["materials"][role]
        if not isinstance(spec, dict):
            raise ValueError("Invalid material spec")
        validate_spec(spec)
        kind = spec["kind"]
        if kind not in COLOR_FIELDS:
            raise ValueError("Emissive/unsupported material role is excluded: " + role)
        for field in COLOR_FIELDS[kind]:
            before = list(spec[field])
            after = vivid_rgb(before, profile, intensity)
            spec[field] = after
            changed.append({
                "role": role, "field": field, "beforeSRGB": display_hex(before),
                "afterSRGB": display_hex(after), "changed": before != after
            })
        validate_spec(spec)
    report = {
        "contract": CONTRACT, "status": "candidate-not-approved",
        "assetId": recipe.get("assetId"), "profile": profile,
        "intensity": float(intensity), "roles": list(roles), "swatches": changed,
        "note": "Input sRGB only. Not a prediction of Blender AgX render appearance."
    }
    return candidate, report


def _fresh_destination(path, forbidden):
    resolved = path.resolve()
    if resolved in forbidden:
        raise ValueError("Refusing to overwrite inputs or another output")
    if path.exists():
        raise ValueError("Refusing to overwrite an existing file")
    if not path.parent.is_dir():
        raise ValueError("Output parent directory must exist")
    return resolved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--roles", required=True, help="Comma-separated material role names")
    parser.add_argument("--profile", choices=sorted(PROFILES), default="vivo-natural")
    parser.add_argument("--intensity", type=float, default=1.0)
    args = parser.parse_args()
    try:
        roles = [x.strip() for x in args.roles.split(",")]
        forbidden = {args.input.resolve()}
        output = _fresh_destination(args.output, forbidden)
        _fresh_destination(args.report, forbidden | {output})
        recipe = json.loads(args.input.read_text(encoding="utf-8"))
        candidate, report = tune_recipe(recipe, roles, args.profile, args.intensity)
        # Successful validation precedes either file write.
        args.output.write_text(json.dumps(candidate, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"contract": CONTRACT, "status": report["status"],
                          "candidate": str(args.output), "report": str(args.report),
                          "swatches": len(report["swatches"])}, separators=(",", ":")))
    except (ValueError, OSError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(json.dumps({"contract": CONTRACT, "status": "error", "message": str(exc)[:200]}))
        return 11
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
