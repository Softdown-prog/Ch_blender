"""Dispatch only Terrania actor jobs; leave existing City Horizon operations unchanged."""
import sys

import agent_worker as worker

ROOT = worker.REPO_ROOT / "tools/terrania"
sys.path.insert(0, str(ROOT))
from queue_contract import resolve_job, validate_recipe


def validate_terrania_job(job):
    try:
        return resolve_job(job, worker.REPO_ROOT)
    except (ValueError, TypeError, KeyError, OSError) as exc:
        raise worker.WorkerError("JOB_INVALID", str(exc)) from exc


def run_terrania_job(job, blender_exe, started_ns):
    recipe_path, output, recipe = validate_terrania_job(job)
    stage = job["qualityStage"]
    spec = validate_recipe(recipe)
    script = ROOT / "actor_job.py"
    # Include all authored modules/configs, including the dynamically loaded builder.
    paths = {recipe_path, *(p for p in ROOT.glob("*.py") if not p.name.startswith("test_")),
             *ROOT.glob("*.json"), worker.REPO_ROOT / "tools/ch_blender/terrania_queue.py"}
    inputs = [{"path": p.relative_to(worker.REPO_ROOT).as_posix(), "sha256": worker._sha256(p)}
              for p in sorted(paths)]
    source_fingerprint = worker._source_fingerprint(inputs)
    if output.exists() and any(output.iterdir()):
        raise worker.WorkerError("JOB_INVALID", "Terrania job requires a fresh output directory")
    output.mkdir(parents=True, exist_ok=True)
    command = [*worker._command_prefix(blender_exe), "--background", "--factory-startup",
               "--python-exit-code", "1", "--python", str(script), "--",
               "--recipe", str(recipe_path), "--output", str(output), "--stage", stage]
    worker._run(command, error_code="BLENDER_FAILED", env={"PYTHONPATH": str(ROOT)})
    relative = output.relative_to(worker.REPO_ROOT).as_posix()
    expected = [f"{relative}/preflight_report.json"]
    if stage == "proxy":
        expected.extend([f"{relative}/proxy_south.png", f"{relative}/proxy_report.json"])
    worker._validate_expected_outputs(job, started_ns, expected)
    report = worker._load_json(output / "preflight_report.json")
    if (report.get("contract") != "CH_TERRANIA_PREFLIGHT_V1" or report.get("status") != "pass"
            or report.get("assetId") != recipe["assetId"] or report.get("poseCount") != 8*len(recipe["frames"])
            or report.get("errors") != [] or report.get("promotion") != "candidate-not-approved"):
        raise worker.WorkerError("BLENDER_FAILED", "Invalid Terrania preflight report")
    quality = {"stage": stage, "profile": "CH_TERRANIA_PROFILE_V1",
               "preflightContract": report["contract"], "preflightStatus": report["status"],
               "sourceFingerprint": source_fingerprint, "promotion": "candidate-not-approved"}
    if stage == "proxy":
        path = output / "proxy_south.png"
        proxy = worker._load_json(output / "proxy_report.json")
        digest = worker._sha256(path)
        if (proxy.get("contract") != "CH_TERRANIA_PROXY_V1" or proxy.get("status") != "ok"
                or proxy.get("assetId") != recipe["assetId"] or proxy.get("direction") != "south"
                or proxy.get("frame") != recipe["frames"][0] or proxy.get("sha256") != digest
                or proxy.get("size") != [spec.width, spec.height]
                or proxy.get("studioFingerprint") != report.get("studioFingerprint")
                or proxy.get("promotion") != "candidate-not-approved"):
            raise worker.WorkerError("PACKAGE_INVALID", "Terrania proxy does not match preflight/PNG")
        try:
            from PIL import Image
            with Image.open(path) as image:
                if image.format != "PNG" or image.mode != "RGBA" or image.size != (spec.width, spec.height):
                    raise ValueError("Proxy must be a fixed-size RGBA PNG")
                bounds = image.getchannel("A").getbbox()
                if bounds is None or bounds[0] == 0 or bounds[1] == 0 or bounds[2] == spec.width or bounds[3] == spec.height:
                    raise ValueError("Empty or cropped proxy")
        except (ImportError, OSError, ValueError) as exc:
            raise worker.WorkerError("PACKAGE_INVALID", str(exc)) from exc
        quality["proxySha256"] = digest
        quality["proxyDirection"] = "south"
    return output, inputs, quality
