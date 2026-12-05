"""Read-only material discovery and explicit color conversion for the canonical kit."""
import argparse
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "materials"
ID = re.compile(r"[a-z][a-z0-9-]*\.[a-z][a-z0-9-]*", re.ASCII)
# Match actual canonical kit kwargs, not Principled socket names.
FIELDS = {
    "plain": ({"color"}, {"rough", "trans", "ior", "sss", "sss_col", "emit", "emit_s",
                          "metal", "spec", "bump", "sheen", "coat"}),
    "fur": ({"base", "tip"}, {"scale", "patch", "bump", "sss", "sheen"}),
    "feather": ({"base", "sheen"}, {"rough", "coat"}),
    "glow": ({"color"}, {"strength"}),
    "crystal": ({"color"}, {"glow"}),
}
CONTRACT = "CH_TERRANIA_MATERIAL_QUERY_V1"


def number(v, low, high):
    if type(v) not in (int, float) or not math.isfinite(v) or not low <= v <= high:
        raise ValueError("Invalid material numeric value")
    return v


def rgb(v):
    if not isinstance(v, list) or len(v) != 3:
        raise ValueError("Expected three scene-linear RGB channels")
    return [number(x, 0, 1) for x in v]


def validate_spec(spec):
    kind = spec.get("kind")
    if kind not in FIELDS:
        raise ValueError("Unknown canonical material kind")
    required, optional = FIELDS[kind]
    keys = set(spec) - {"kind"}
    if not required <= keys <= required | optional:
        raise ValueError("Missing or unsupported canonical material fields")
    for k, v in spec.items():
        if k == "kind":
            continue
        if k in {"color", "base", "tip", "emit"} or (k == "sheen" and kind == "feather"):
            rgb(v)
        elif k == "sss_col":
            if not isinstance(v, list) or len(v) != 3:
                raise ValueError("Invalid subsurface radius")
            for x in v:
                number(x, 0, 10)
        elif k == "bump":
            if not isinstance(v, list) or len(v) != 2:
                raise ValueError("Invalid bump pair")
            number(v[0], .001, 1000)
            number(v[1], 0, 1)
        elif k == "ior":
            number(v, 1, 3)
        elif k in {"scale", "patch"}:
            number(v, .001, 1000)
        elif k in {"emit_s", "strength", "glow"}:
            number(v, 0, 32)
        else:
            number(v, 0, 1)
    return spec


def srgb_to_linear(x):
    number(x, 0, 1)
    return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4


def linear_to_srgb(x):
    number(x, 0, 1)
    return 12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055


def hex_to_linear(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError("Expected #RRGGBB")
    return [round(srgb_to_linear(int(value[i:i+2], 16) / 255), 8) for i in (1, 3, 5)]


def display_hex(value):
    return "#" + "".join(f"{round(linear_to_srgb(x)*255):02X}" for x in rgb(value))


def catalog(root=ROOT):
    data = json.loads((root / "index.json").read_text())
    if data.get("contract") != "CH_TERRANIA_MATERIAL_LIBRARY_V1" or data.get("profile") != "terrania":
        raise ValueError("Wrong material library profile")
    ids = [item["id"] for item in data["entries"]]
    if len(ids) != len(set(ids)) or any(not ID.fullmatch(i) for i in ids):
        raise ValueError("Invalid material index")
    return data


def describe(material_id, root=ROOT):
    if not isinstance(material_id, str) or not ID.fullmatch(material_id):
        raise ValueError("Invalid material ID")
    entries = {x["id"]: x for x in catalog(root)["entries"]}
    if material_id not in entries:
        raise ValueError("Unknown material; list catalog first")
    path = root / (material_id + ".json")
    if path.is_symlink():
        raise ValueError("Unsafe material path")
    data = json.loads(path.read_text())
    entry = entries[material_id]
    if (data.get("id") != material_id or data.get("contract") != "CH_TERRANIA_MATERIAL_V1"
            or data.get("profile") != "terrania" or data.get("colorSpace") != "scene-linear RGB"
            or data.get("status") != entry["status"] or data["spec"]["kind"] != entry["kind"]):
        raise ValueError("Material/index mismatch")
    validate_spec(data["spec"])
    spec = data["spec"]
    colors = {k: display_hex(v) for k, v in spec.items()
              if k in {"color", "base", "tip", "emit"} or (k == "sheen" and spec["kind"] == "feather")}
    return {**data, "inputSwatchSRGB": colors, "swatchMeaning": "unlit input; NOT AgX-rendered color"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    ls = sub.add_parser("list")
    ls.add_argument("--kind", choices=sorted(FIELDS))
    show = sub.add_parser("describe")
    show.add_argument("material_id")
    color = sub.add_parser("linearize")
    color.add_argument("hex")
    args = parser.parse_args()
    try:
        if args.command == "list":
            entries = catalog()["entries"]
            result = {"materials": [x for x in entries if args.kind is None or x["kind"] == args.kind]}
        elif args.command == "describe":
            result = {"material": describe(args.material_id)}
        else:
            result = {"inputSRGB": args.hex, "sceneLinearRGB": hex_to_linear(args.hex),
                      "note": "Encoding conversion only; not inverse AgX or lighting compensation"}
        result = {"contract": CONTRACT, "status": "ok", **result}
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        result = {"contract": CONTRACT, "status": "error", "code": "CH_MATERIAL_INVALID",
                  "message": str(exc)[:160]}
    print(json.dumps(result, separators=(",", ":")))
    return 0 if result["status"] == "ok" else 11


if __name__ == "__main__":
    raise SystemExit(main())
