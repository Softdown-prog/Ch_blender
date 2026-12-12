"""Verify a canonical candidate package and report bounded, machine-readable status."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from bake_request import ASSET, JOB, request_layout, safe_id
from runtime_contract import sheet_layout
from geometry_contract import frame_names

CONTRACT = "CH_TERRANIA_BAKE_RESULT_V1"
MANIFEST = "CH_TERRANIA_ARTIFACT_V1"
SHA = re.compile(r"[0-9a-f]{64}", re.ASCII)
FRAMES = {f"frames/{view}_{i}.png" for view in ("front", "back", "side") for i in range(8)}
STAGES = (
    ("plan", "CH_BAKE_REQUEST_INVALID"),
    ("kit", "CH_BAKE_KIT_CHECKOUT"),
    ("prepare", "CH_BAKE_INPUT_PREPARE"),
    ("image", "CH_BAKE_IMAGE"),
    ("host", "CH_BAKE_HOST_CAPACITY"),
    ("fingerprint", "CH_BAKE_CACHE_FINGERPRINT"),
    ("preflight", "CH_BAKE_GEOMETRY"),
    ("render", "CH_BAKE_RENDER"),
    ("verify", "CH_BAKE_INTEGRITY"),
    ("references", "CH_BAKE_REFERENCES"),
    ("upload", "CH_BAKE_UPLOAD"),
    ("cleanup", "CH_BAKE_CLEANUP"),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


# Existing canonical candidate workflow envelope, not a new VPS admission policy.
V2_CGROUP_LIMIT_BYTES = 1536 * 1024 * 1024
V2_RENDER_TIMEOUT_SECONDS = 1200 + 15


def v2_resources(report):
    seconds = report.get("seconds")
    rss = report.get("processPeakRSSMiB")
    peak = report.get("cgroupPeakBytes")
    require(type(seconds) in (int, float) and 0 < seconds <= V2_RENDER_TIMEOUT_SECONDS,
            "Missing or excessive V2 render duration")
    require(type(rss) in (int, float) and 0 < rss < float("inf"),
            "Invalid V2 process RSS")
    require(type(peak) is int and 0 < peak <= V2_CGROUP_LIMIT_BYTES,
            "Missing or excessive V2 cgroup peak")
    require(type(report.get("threads")) is int and report["threads"] == 2
            and type(report.get("samples")) is int and report["samples"] == 64,
            "Unexpected V2 render settings")
    return {"cgroupPeakBytes": peak, "processPeakRSSMiB": rss,
            "threads": report["threads"], "samples": report["samples"]}


def read_json(root, name):
    return json.loads(safe_file(root, name).read_text(encoding="utf-8"))


def safe_file(root, name):
    root = root.resolve()
    path = root / name
    require(not Path(name).is_absolute() and path.resolve().is_relative_to(root)
            and not path.is_symlink() and path.is_file(), f"Missing or unsafe file: {name}")
    return path


def record(root, name, sha=None, size=None):
    path = safe_file(root, name)
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(sha is None or (isinstance(sha, str) and SHA.fullmatch(sha) and digest == sha),
            f"SHA256 mismatch: {name}")
    require(size is None or (type(size) is int and size == len(raw)), f"Size mismatch: {name}")
    require(len(raw) > 0, f"Empty file: {name}")
    return {"path": name, "bytes": len(raw), "sha256": digest}


def verify(root, expected_job=None, expected_asset=None):
    req = read_json(root, "request.json")
    job = safe_id(req["jobId"], JOB)
    asset = safe_id(req["assetId"], ASSET)
    version = request_layout(req)
    views,budget = sheet_layout(version)
    count = len(views)*8
    frames = {"frames/"+name for name in frame_names(version)}
    require(expected_job is None or job == expected_job, "Job mismatch")
    require(expected_asset is None or asset == expected_asset, "Asset mismatch")
    kit = safe_file(root, "kit-commit.txt").read_text().strip()
    image = safe_file(root, "image.txt").read_text().strip()
    require(kit == req["kitCommit"], "Kit mismatch")
    require(re.fullmatch(r"ghcr\.io/softdown-prog/ch_blender-terrania-probe@sha256:[0-9a-f]{64}", image), "Unpinned image")
    state = read_json(root, "state.json")
    require(state.get("ExitCode") == 0 and state.get("OOMKilled") is False, "Container did not exit cleanly")
    report = read_json(root, "report.json")
    require(report.get("contract") == f"CH_TERRANIA_CANDIDATE_SHEET_V{version}"
            and report.get("status") == "pass" and report.get("assetId") == asset
            and report.get("promotion") == "candidate-not-approved", "Invalid render report")
    require(report.get("layoutVersion",1)==version,"Render layout mismatch")
    sheet = report["sheet"]
    require(sheet["status"] == "candidate" and sheet["poses"] == count
            and type(sheet["bytes"]) is int and 0 < sheet["bytes"] <= budget
            and isinstance(sheet["sha256"], str) and SHA.fullmatch(sheet["sha256"]), "Invalid sheet evidence")
    require(set(report["frameSha256"]) == {p.split("/")[1] for p in frames}
            and all(isinstance(x, str) and SHA.fullmatch(x) for x in report["frameSha256"].values()),
            f"Expected exactly {count} frame hashes")
    require({f"frames/{p.name}" for p in (root / "frames").iterdir()} == frames, "Unexpected frame inventory")
    files = [record(root, f"{asset}.png", sheet["sha256"], sheet["bytes"])]
    # Historical V2 packages have neither the report entry nor this file.
    gif = root/"walk-preview.gif"
    if "walkingPreview" in report or gif.exists() or gif.is_symlink():
        walk = report.get("walkingPreview")
        require(version==2 and isinstance(walk,dict)
                and walk.get("path")==gif.name and walk.get("sourceSheetSha256")==sheet["sha256"]
                and walk.get("views")==list(views) and walk.get("frames")==6
                and walk.get("durationMs")==100 and walk.get("status")=="review-only"
                and type(walk.get("bytes")) is int and walk["bytes"]>0
                and isinstance(walk.get("sha256"),str) and SHA.fullmatch(walk["sha256"]),
                "Invalid walking preview evidence")
        files.append(record(root,gif.name,walk["sha256"],walk["bytes"]))
    files += [record(root, p, report["frameSha256"][p.split("/")[1]]) for p in sorted(frames)]
    files += [record(root, p) for p in ("request.json", "report.json", "state.json",
                                       "kit-commit.txt", "image.txt", "inputs.sha256")]
    if version==2:
        v2_resources(report)
        require(state.get("Status") == "exited" and type(state.get("ExitCode")) is int,
                "V2 render container did not exit cleanly")
        cell=report["registryCandidate"]["cell"]
        require(type(cell) is int and 64<=cell<=256 and sheet.get("size")==[8*cell,4*cell]
                and sheet.get("layoutVersion")==2 and sheet.get("rows")==4
                and sheet.get("views")==list(views) and sheet.get("maxBytes")==budget
                and sheet.get("budgetStatus")=="provisional" and report.get("rows")==list(views)
                and report.get("frameResolution")==[3*cell,3*cell], "Invalid V2 sheet layout evidence")
        require("cache" in report and "reviewEvidence" in report,"V2 requires checkpoint and review evidence")
        prestate=read_json(root,"preflight-state.json")
        require(type(prestate.get("ExitCode")) is int and prestate["ExitCode"]==0
                and prestate.get("OOMKilled") is False and prestate.get("Status")=="exited",
                "Preflight did not exit cleanly")
        files.append(record(root,"preflight-state.json"))
    if "cache" in report:
        cache = report["cache"]
        require(isinstance(cache["fingerprint"], str) and SHA.fullmatch(cache["fingerprint"])
                and all(type(cache[k]) is int and 0 <= cache[k] <= count for k in ("reused", "rendered"))
                and cache["reused"] + cache["rendered"] == count, "Invalid cache counts")
        checkpoint = read_json(root, "checkpoint.json")
        require(checkpoint == {"contract": f"CH_TERRANIA_FRAME_CACHE_V{version}", "fingerprint": cache["fingerprint"],
                               "frames": report["frameSha256"]}, "Checkpoint does not match report")
        files.append(record(root, "checkpoint.json"))
    if "reviewEvidence" in report:
        review = report["reviewEvidence"]
        for name, key in (("geometry-preflight.json","geometrySha256"),("visual-audit.json","visualSha256")):
            require(isinstance(review[key], str) and SHA.fullmatch(review[key]), "Invalid review hash")
            files.append(record(root,name,review[key]))
        geometry = read_json(root,"geometry-preflight.json")
        visual = read_json(root,"visual-audit.json")
        require(geometry["contract"] == f"CH_TERRANIA_GEOMETRY_PREFLIGHT_V{version}" and geometry["status"]=="pass"
                and geometry["assetId"]==asset and set(geometry["poses"])=={x.split("/")[1] for x in frames}
                and geometry["promotion"]=="candidate-not-approved", "Invalid geometry evidence")
        require(visual["contract"]==f"CH_TERRANIA_VISUAL_AUDIT_V{version}" and visual["assetId"]==asset
                and visual["sheet"]["sha256"]==sheet["sha256"] and visual["status"]=="review-required"
                and visual["promotion"]=="candidate-not-approved", "Invalid visual evidence")
        if version==2:
            require(geometry.get("layoutVersion")==2 and geometry.get("resolution")==3*cell
                    and visual["sheet"]==sheet and set(visual["views"])==set(views)
                    and all(len(v["frames"])==8 for v in visual["views"].values()),"Incomplete V2 review evidence")
    manifest={"contract":f"CH_TERRANIA_ARTIFACT_V{version}","jobId":job,"assetId":asset,"kitCommit":kit,
              "image":image,"promotion":"candidate-not-approved","files":files}
    if version==2:
        manifest["layoutVersion"]=2
    return manifest


def compact_result(root, outcomes, artifact_id="", artifact_url="", job="", asset="", layout_version=None):
    # The trusted workflow plan is available even if prepare/render never ran.
    # Before resolution no layout is known; retain the legacy error envelope.
    result = {"contract": CONTRACT, "status": "error", "jobId": job or None, "assetId": asset or None}
    if layout_version is not None:
        if type(layout_version) is not int or layout_version not in (1, 2):
            return {**result, "stage": "plan", "code": "CH_BAKE_REQUEST_INVALID",
                    "message": "Invalid resolved layout version"}
        if layout_version == 2:
            result.update(contract="CH_TERRANIA_BAKE_RESULT_V2", layoutVersion=2)
    for stage, code in STAGES:
        if outcomes.get(stage) != "success":
            result.update(stage=stage, code=code, outcome=outcomes.get(stage) or "unknown")
            if stage == "render":
                try:
                    state = read_json(root, "state.json")
                    if state.get("OOMKilled") is True:
                        result["code"] = "CH_BAKE_OOM"
                    elif state.get("ExitCode") == 124:
                        result["code"] = "CH_BAKE_TIMEOUT"
                    elif type(state.get("ExitCode")) is int:
                        result["exitCode"] = state["ExitCode"]
                except (OSError, ValueError, KeyError, TypeError):
                    pass
            return result
    try:
        manifest = verify(root, job, asset)
        require(read_json(root, "artifact-manifest.json") == manifest, "Artifact manifest mismatch")
        require(re.fullmatch(r"[1-9][0-9]*", artifact_id), "Missing artifact ID")
        require(re.fullmatch(r"https://github\.com/Softdown-prog/Ch_blender/actions/runs/[0-9]+/artifacts/" + artifact_id, artifact_url),
                "Invalid artifact URL")
        report = read_json(root, "report.json")
        version=manifest.get("layoutVersion",1)
        require(layout_version is None or layout_version == version, "Resolved layout differs from artifact")
        count=report["sheet"]["poses"]
        result["contract"]=f"CH_TERRANIA_BAKE_RESULT_V{version}"
        if version==2:
            result["layoutVersion"]=2
        result.update(status="pass", stage="complete", code="OK", sheet=manifest["files"][0],
                      frames=count, seconds=report["seconds"], artifact={"id": artifact_id, "url": artifact_url},
                      promotion="candidate-not-approved")
        if version==2:
            result["resources"] = v2_resources(report)
        if "cache" in report:
            result["cache"] = report["cache"]
        if "reviewEvidence" in report:
            result["review"] = {"geometryPoses":count,"visualWarnings":len(read_json(root,"visual-audit.json")["flags"]),"status":"review-required"}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result.update(stage="verify", code="CH_BAKE_INTEGRITY", message=str(exc)[:200])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("verify", "check", "summary"))
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--job", default="")
    p.add_argument("--asset", default="")
    p.add_argument("--artifact-id", default="")
    p.add_argument("--artifact-url", default="")
    p.add_argument("--layout-version", choices=("", "1", "2"), default="")
    for stage, _ in STAGES:
        p.add_argument("--" + stage, default="")
    a = p.parse_args()
    if a.mode in ("verify", "check"):
        try:
            manifest = verify(a.root, a.job or None, a.asset or None)
            if a.mode == "check":
                require(read_json(a.root, "artifact-manifest.json") == manifest, "Artifact manifest mismatch")
            else:
                (a.root / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            result = {"contract": manifest["contract"], "status": "pass", "files": len(manifest["files"]), "sheet": manifest["files"][0]}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            result = {"contract": MANIFEST, "status": "error", "code": "CH_BAKE_INTEGRITY", "message": str(exc)[:200]}
    else:
        result = compact_result(a.root, {stage: getattr(a, stage) for stage, _ in STAGES},
                                a.artifact_id, a.artifact_url, a.job, a.asset,
                                int(a.layout_version) if a.layout_version else None)
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
