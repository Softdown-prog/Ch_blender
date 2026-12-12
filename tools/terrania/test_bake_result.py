"""Package integrity and compact results, without Blender or network."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bake_result import FRAMES, STAGES, verify, compact_result, V2_CGROUP_LIMIT_BYTES, V2_RENDER_TIMEOUT_SECONDS
from bake_request import KIT_REFS, KIT_REFS_V2, CONTRACT, CONTRACT_V2


class BakeResultTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.job = "crab.test.001"
        self.asset = "coral-crab"
        kit = sorted(KIT_REFS)[0]
        self.json("request.json", {"contract": CONTRACT, "profile": "terrania", "jobId": self.job,
                                   "assetId": self.asset, "kitCommit": kit})
        self.json("state.json", {"ExitCode": 0, "OOMKilled": False})
        (self.root / "kit-commit.txt").write_text(kit)
        (self.root / "image.txt").write_text("ghcr.io/softdown-prog/ch_blender-terrania-probe@sha256:" + "a"*64)
        (self.root / "inputs.sha256").write_text("test input hashes")
        (self.root / "frames").mkdir()
        frames = {}
        for f in sorted(FRAMES):
            raw = f.encode()
            (self.root / f).write_bytes(raw)
            frames[f.split("/")[1]] = hashlib.sha256(raw).hexdigest()
        data = b"synthetic sheet bytes, not a real render"
        (self.root / (self.asset + ".png")).write_bytes(data)
        self.report = {"contract": "CH_TERRANIA_CANDIDATE_SHEET_V1", "status": "pass",
                       "assetId": self.asset, "promotion": "candidate-not-approved",
                       "sheet": {"status": "candidate", "poses": 24, "bytes": len(data),
                                 "sha256": hashlib.sha256(data).hexdigest()},
                       "frameSha256": frames, "seconds": 1.2}
        self.json("report.json", self.report)
        self.json("artifact-manifest.json", verify(self.root, self.job, self.asset))
        self.outcomes = {k: "success" for k, _ in STAGES}

    def json(self, file, value):
        (self.root / file).write_text(json.dumps(value))

    def summary(self, artifact="123"):
        return compact_result(self.root, self.outcomes, artifact,
                              "https://github.com/Softdown-prog/Ch_blender/actions/runs/456/artifacts/" + artifact,
                              self.job, self.asset)

    def test_success_bounded_and_artifact_link(self):
        result = self.summary()
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["frames"], 24)
        self.assertEqual(result["artifact"]["id"], "123")
        self.assertLess(len(json.dumps(result).encode()), 900)
        self.assertEqual(len(verify(self.root)["files"]), 31)

    def test_sheet_tamper(self):
        (self.root / (self.asset + ".png")).write_bytes(b"corrupt")
        self.assertEqual(self.summary()["code"], "CH_BAKE_INTEGRITY")

    def test_frame_tamper(self):
        (self.root / sorted(FRAMES)[0]).write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "SHA256"):
            verify(self.root)

    def test_missing_frame(self):
        (self.root / sorted(FRAMES)[0]).unlink()
        with self.assertRaisesRegex(ValueError, "inventory"):
            verify(self.root)

    def test_wrong_job(self):
        with self.assertRaisesRegex(ValueError, "Job mismatch"):
            verify(self.root, "different")

    def test_oom(self):
        self.outcomes["render"] = "failure"
        self.json("state.json", {"ExitCode": 137, "OOMKilled": True})
        self.assertEqual(self.summary()["code"], "CH_BAKE_OOM")

    def test_timeout(self):
        self.outcomes["render"] = "failure"
        self.json("state.json", {"ExitCode": 124, "OOMKilled": False})
        self.assertEqual(self.summary()["code"], "CH_BAKE_TIMEOUT")

    def test_first_failed_stage(self):
        self.outcomes.update(plan="failure", render="skipped")
        self.assertEqual(self.summary()["code"], "CH_BAKE_REQUEST_INVALID")

    def test_upload_failure(self):
        self.outcomes["upload"] = "failure"
        self.assertEqual(self.summary()["code"], "CH_BAKE_UPLOAD")

    def test_no_artifact_no_success(self):
        self.assertEqual(self.summary("")["code"], "CH_BAKE_INTEGRITY")

    def test_manifest_mismatch(self):
        self.json("artifact-manifest.json", {})
        self.assertEqual(self.summary()["code"], "CH_BAKE_INTEGRITY")

    def test_download_check_does_not_overwrite_manifest(self):
        path = self.root / "artifact-manifest.json"
        path.write_text("{}")
        run = subprocess.run([sys.executable, str(Path(__file__).with_name("bake_result.py")),
                              "check", "--root", str(self.root)], capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout)["code"], "CH_BAKE_INTEGRITY")
        self.assertEqual(path.read_text(), "{}")

    def test_checkpoint_manifest_and_counts(self):
        self.report["cache"] = {"fingerprint": "a"*64, "rendered": 1, "reused": 23}
        self.json("report.json", self.report)
        self.json("checkpoint.json", {"contract": "CH_TERRANIA_FRAME_CACHE_V1", "fingerprint": "a"*64,
                                      "frames": self.report["frameSha256"]})
        manifest = verify(self.root)
        self.assertEqual(len(manifest["files"]), 32)
        self.json("artifact-manifest.json", manifest)
        self.assertEqual(self.summary()["cache"]["reused"], 23)
        self.report["cache"]["rendered"] = 2
        self.json("report.json", self.report)
        self.assertEqual(self.summary()["code"], "CH_BAKE_INTEGRITY")

    def test_review_evidence_bound_to_sheet(self):
        self.json("geometry-preflight.json",{"contract":"CH_TERRANIA_GEOMETRY_PREFLIGHT_V1","status":"pass",
                  "assetId":self.asset,"poses":{p.split("/")[1]:{} for p in FRAMES},"promotion":"candidate-not-approved"})
        self.json("visual-audit.json",{"contract":"CH_TERRANIA_VISUAL_AUDIT_V1","assetId":self.asset,
                  "sheet":{"sha256":self.report["sheet"]["sha256"]},"status":"review-required",
                  "promotion":"candidate-not-approved","flags":[]})
        self.report["reviewEvidence"] = {key:hashlib.sha256((self.root/name).read_bytes()).hexdigest()
                for name,key in (("geometry-preflight.json","geometrySha256"),("visual-audit.json","visualSha256"))}
        self.json("report.json",self.report)
        manifest=verify(self.root)
        self.assertEqual(len(manifest["files"]),33)
        self.json("artifact-manifest.json",manifest)
        self.assertEqual(self.summary()["review"]["geometryPoses"],24)
        self.json("visual-audit.json",{})
        self.assertEqual(self.summary()["code"],"CH_BAKE_INTEGRITY")

    def v2_package(self):
        kit=next(iter(KIT_REFS_V2))
        self.json("request.json",{"contract":CONTRACT_V2,"profile":"terrania","jobId":self.job,"assetId":self.asset,"kitCommit":kit})
        (self.root/"kit-commit.txt").write_text(kit)
        views=["front","back","side","west"]
        for n in range(8):
            name=f"west_{n}.png"
            raw=name.encode()
            (self.root/"frames"/name).write_bytes(raw)
            self.report["frameSha256"][name]=hashlib.sha256(raw).hexdigest()
        self.report.update(contract="CH_TERRANIA_CANDIDATE_SHEET_V2",layoutVersion=2,rows=views,
                           registryCandidate={"cell":160},frameResolution=[480,480],
                           threads=2,samples=64,cgroupPeakBytes=475648000,processPeakRSSMiB=672.59)
        self.json("state.json",{"ExitCode":0,"OOMKilled":False,"Status":"exited"})
        self.report["sheet"].update(poses=32,size=[1280,640],layoutVersion=2,rows=4,views=views,maxBytes=350000,budgetStatus="provisional")
        self.report["cache"]={"fingerprint":"a"*64,"rendered":32,"reused":0}
        self.json("checkpoint.json",{"contract":"CH_TERRANIA_FRAME_CACHE_V2","fingerprint":"a"*64,"frames":self.report["frameSha256"]})
        self.json("preflight-state.json",{"ExitCode":0,"OOMKilled":False,"Status":"exited"})
        self.json("geometry-preflight.json",{"contract":"CH_TERRANIA_GEOMETRY_PREFLIGHT_V2","status":"pass",
                  "layoutVersion":2,"resolution":480,"assetId":self.asset,"poses":{name:{} for name in self.report["frameSha256"]},"promotion":"candidate-not-approved"})
        self.json("visual-audit.json",{"contract":"CH_TERRANIA_VISUAL_AUDIT_V2","assetId":self.asset,
                  "sheet":self.report["sheet"],"views":{view:{"frames":[{}]*8} for view in views},
                  "status":"review-required","promotion":"candidate-not-approved","flags":[]})
        self.report["reviewEvidence"]={key:hashlib.sha256((self.root/name).read_bytes()).hexdigest()
                for name,key in (("geometry-preflight.json","geometrySha256"),("visual-audit.json","visualSha256"))}
        self.json("report.json",self.report)

    def test_v2_walking_preview_in_manifest_and_bound_to_sheet(self):
        self.v2_package()
        gif = self.root/"walk-preview.gif"
        gif.write_bytes(b"test GIF contents")
        record={"path":gif.name,"sha256":hashlib.sha256(gif.read_bytes()).hexdigest(),
                "bytes":gif.stat().st_size,"sourceSheetSha256":self.report["sheet"]["sha256"],
                "views":self.report["rows"],"frames":6,"durationMs":100,"status":"review-only"}
        with self.assertRaisesRegex(ValueError,"walking preview"):
            verify(self.root)
        self.report["walkingPreview"]=record
        self.json("report.json",self.report)
        self.assertIn(gif.name,{f["path"] for f in verify(self.root)["files"]})
        gif.write_bytes(b"tampered bytes")
        with self.assertRaisesRegex(ValueError,"SHA256 mismatch"):
            verify(self.root)
        record["sourceSheetSha256"]="0"*64
        self.json("report.json",self.report)
        with self.assertRaisesRegex(ValueError,"walking preview"):
            verify(self.root)

    def test_v2_manifest_and_summary(self):
        self.v2_package()
        manifest=verify(self.root)
        self.assertEqual(manifest["contract"],"CH_TERRANIA_ARTIFACT_V2")
        self.assertEqual(len(manifest["files"]),43)
        self.json("artifact-manifest.json",manifest)
        result=self.summary()
        self.assertEqual(result["status"],"pass")
        self.assertEqual(result["contract"],"CH_TERRANIA_BAKE_RESULT_V2")
        self.assertEqual(result["frames"],32)
        self.assertEqual(result["review"]["geometryPoses"],32)
        self.assertEqual(result["resources"],{"cgroupPeakBytes":475648000,"processPeakRSSMiB":672.59,
                                              "threads":2,"samples":64})
        self.assertLess(len(json.dumps(result)),1200)

    def test_v2_requires_valid_resource_metrics(self):
        self.v2_package()
        original = self.report.copy()
        for field, values in {
            "seconds": [None, True, 0, float("nan"), float("inf"), V2_RENDER_TIMEOUT_SECONDS+1],
            "processPeakRSSMiB": [None, False, 0, float("nan"), float("inf")],
            "cgroupPeakBytes": [None, True, 0, 1.5, V2_CGROUP_LIMIT_BYTES+1],
            "samples": [None, 8, 64.0],
            "threads": [None, 4, 2.0],
        }.items():
            for value in values:
                with self.subTest(field=field,value=value):
                    self.json("report.json",{**original,field:value})
                    with self.assertRaises(ValueError):
                        verify(self.root)
            missing = original.copy()
            missing.pop(field)
            self.json("report.json",missing)
            with self.assertRaises(ValueError):
                verify(self.root)
        self.json("report.json",{**original,"seconds":V2_RENDER_TIMEOUT_SECONDS,
                                "cgroupPeakBytes":V2_CGROUP_LIMIT_BYTES})
        self.assertEqual(verify(self.root)["layoutVersion"],2)

    def test_v2_requires_exited_containers(self):
        self.v2_package()
        for name in ("state.json","preflight-state.json"):
            for state in ({"ExitCode":0,"OOMKilled":False,"Status":"running"},
                          {"ExitCode":False,"OOMKilled":False,"Status":"exited"},
                          {"ExitCode":0,"OOMKilled":True,"Status":"exited"}):
                with self.subTest(name=name,state=state):
                    self.json(name,state)
                    with self.assertRaisesRegex(ValueError,"exit cleanly"):
                        verify(self.root)
            self.json(name,{"ExitCode":0,"OOMKilled":False,"Status":"exited"})

    def test_v2_rejects_missing_west_or_legacy_cache(self):
        self.v2_package()
        target=self.root/"frames/west_7.png"
        raw=target.read_bytes()
        target.unlink()
        with self.assertRaisesRegex(ValueError,"inventory"):
            verify(self.root)
        target.write_bytes(raw)
        self.json("checkpoint.json",{"contract":"CH_TERRANIA_FRAME_CACHE_V1","fingerprint":"a"*64,"frames":self.report["frameSha256"]})
        with self.assertRaisesRegex(ValueError,"Checkpoint"):
            verify(self.root)

    def test_v2_requires_review_and_correct_layout(self):
        self.v2_package()
        self.report["sheet"]["size"]=[1280,480]
        self.json("report.json",self.report)
        with self.assertRaisesRegex(ValueError,"layout"):
            verify(self.root)
        self.report["sheet"]["size"]=[1280,640]
        self.report.pop("reviewEvidence")
        self.json("report.json",self.report)
        with self.assertRaisesRegex(ValueError,"review"):
            verify(self.root)

    def test_preflight_failure(self):
        self.outcomes["preflight"]="failure"
        self.assertEqual(self.summary()["code"],"CH_BAKE_GEOMETRY")

    def test_v2_failure_preserves_resolved_layout(self):
        for stage, code in STAGES:
            if stage == "plan":
                continue
            with self.subTest(stage=stage):
                outcomes = {**self.outcomes, stage: "failure"}
                result = compact_result(self.root/"absent", outcomes, job=self.job,
                                        asset=self.asset, layout_version=2)
                self.assertEqual(result["contract"],"CH_TERRANIA_BAKE_RESULT_V2")
                self.assertEqual(result["layoutVersion"],2)
                self.assertEqual(result["code"],code)

    def test_v2_oom_preserves_contract(self):
        self.json("state.json", {"ExitCode":137,"OOMKilled":True})
        result = compact_result(self.root, {**self.outcomes,"render":"failure"}, layout_version=2)
        self.assertEqual(result["code"],"CH_BAKE_OOM")
        self.assertEqual(result["layoutVersion"],2)

    def test_unresolved_plan_keeps_legacy_envelope(self):
        result = compact_result(self.root/"absent", {**self.outcomes,"plan":"failure"})
        self.assertEqual(result["contract"],"CH_TERRANIA_BAKE_RESULT_V1")
        self.assertNotIn("layoutVersion",result)

    def test_resolved_layout_must_match_artifact(self):
        url="https://github.com/Softdown-prog/Ch_blender/actions/runs/456/artifacts/123"
        result=compact_result(self.root,self.outcomes,"123",url,self.job,self.asset,2)
        self.assertEqual(result["code"],"CH_BAKE_INTEGRITY")
        self.assertEqual(result["layoutVersion"],2)
        self.v2_package()
        self.json("artifact-manifest.json",verify(self.root))
        result=compact_result(self.root,self.outcomes,"123",url,self.job,self.asset,2)
        self.assertEqual(result["status"],"pass")
        result=compact_result(self.root,self.outcomes,"123",url,self.job,self.asset,1)
        self.assertEqual(result["code"],"CH_BAKE_INTEGRITY")

    def test_v2_failure_cli(self):
        run = subprocess.run([sys.executable, str(Path(__file__).with_name("bake_result.py")),
                              "summary", "--root", str(self.root/"absent"), "--layout-version", "2",
                              "--plan", "success", "--kit", "failure"], capture_output=True, text=True)
        self.assertEqual(run.returncode,1)
        self.assertEqual(json.loads(run.stdout)["contract"],"CH_TERRANIA_BAKE_RESULT_V2")

    def test_host_rejection(self):
        self.outcomes["host"] = "failure"
        self.assertEqual(self.summary()["code"], "CH_BAKE_HOST_CAPACITY")


if __name__ == "__main__":
    unittest.main()
