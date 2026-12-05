"""Read-only, profile-scoped discovery for agents. No Blender or network required."""
from __future__ import annotations

import json
from pathlib import Path

CATALOG = "tools/ch_blender/agent_profiles.json"
MANIFEST = "tools/ch_blender/ch_blender_manifest.json"
CONTRACT = "CH_AGENT_CAPABILITIES_V1"


class CapabilityError(ValueError):
    pass


def load_catalog(root: Path) -> dict:
    data = json.loads((root / CATALOG).read_text(encoding="utf-8"))
    if data.get("contract") != "CH_AGENT_PROFILE_CATALOG_V1":
        raise CapabilityError("Invalid profile catalog contract")
    profiles = data.get("profiles", {})
    if not isinstance(profiles, dict) or not profiles:
        raise CapabilityError("Empty profile catalog")
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    if manifest.get("agentProfileCatalog") != CATALOG:
        raise CapabilityError("Manifest does not reference the profile catalog")
    allowed = set(manifest["agentInterface"]["operations"])
    for name, profile in profiles.items():
        if not isinstance(profile, dict) or not profile.get("status") or not profile.get("blender"):
            raise CapabilityError(f"Incomplete profile: {name}")
        if not set(profile["operations"]) <= allowed:
            raise CapabilityError(f"Unknown CLI operation in {name}")
        for key, value in profile["paths"].items():
            path = (root / value).resolve()
            if not path.is_relative_to(root.resolve()) or Path(value).is_absolute() or not path.is_file():
                raise CapabilityError(f"Invalid profile path: {name}.{key}")
    if profiles["city-horizon"]["blender"] != manifest["upstream"]["tag"].removeprefix("v"):
        raise CapabilityError("City Horizon version differs from manifest")
    return profiles


def capabilities(root: Path, profile: str | None = None) -> dict:
    profiles = load_catalog(root)
    result = {"contract": CONTRACT, "status": "ok", "scope": "declared capabilities, not live health"}
    if profile is None:
        result["profiles"] = [
            {"id": name, "status": item["status"], "blender": item["blender"]}
            for name, item in profiles.items()
        ]
        result["next"] = "capabilities --profile <id>"
    elif profile in profiles:
        result["profile"] = {"id": profile, **profiles[profile]}
    else:
        raise CapabilityError("Unknown profile; use capabilities without --profile")
    return result
