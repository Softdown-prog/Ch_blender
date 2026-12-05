#!/usr/bin/env python3
"""Pull only the tested main image for the stopped CH Blender worker."""
import fcntl
import json
import re
import shutil
import subprocess
import sys
import urllib.request

REPO = "Softdown-prog/Ch_blender"
IMAGE = "ghcr.io/softdown-prog/ch_blender-terrania-probe"
WORKFLOW = "terrania-cpu-probe.yml"
SOURCE = "https://github.com/" + REPO
API = "https://api.github.com/repos/" + REPO
NAME = "ch-blender-render"
CANDIDATE = NAME + "-next"
BACKUP = NAME + "-previous"
VOLUME = NAME + "-jobs"
MEM = 1536 * 1024 * 1024
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(re.escape(IMAGE) + r"@sha256:[0-9a-f]{64}")


def github(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json",
                                                       "User-Agent": "ch-blender-vps-update"})
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.load(res)


def approved_revision():
    head = github("/branches/main")["commit"]["sha"]
    if not SHA.fullmatch(head):
        raise ValueError("invalid main SHA")
    runs = github("/actions/workflows/" + WORKFLOW + "/runs?branch=main&head_sha=" + head + "&per_page=10")
    for run in runs["workflow_runs"]:
        if (run["head_sha"] == head and run["head_branch"] == "main"
                and run["head_repository"]["full_name"].lower() == REPO.lower()
                and run["path"] == ".github/workflows/" + WORKFLOW
                and run["event"] in ("push", "workflow_dispatch")
                and run["status"] == "completed" and run["conclusion"] == "success"):
            run_id = run.get("id")
            if type(run_id) is not int or run_id < 1:
                continue
            jobs = github("/actions/runs/" + str(run_id) + "/jobs?per_page=30")
            for job in jobs["jobs"]:
                if (job["name"] == "capacity" and job["conclusion"] == "success"
                        and any(step["name"] == "Publish only the tested candidate image by digest"
                                and step["conclusion"] == "success" for step in job["steps"])):
                    return head
    return None


def docker(*args, quiet=False):
    return subprocess.run(["/usr/bin/docker", *args], check=True, text=True,
                          stdout=subprocess.PIPE if quiet else None, timeout=360).stdout


def inspect(name):
    ids = docker("container", "ls", "-a", "--filter", "name=^/" + name + "$", "-q", quiet=True).strip()
    if not ids:
        return None
    return json.loads(docker("container", "inspect", name, quiet=True))[0]


def compatible(c):
    conf, host = c["Config"], c["HostConfig"]
    mounts = {(m["Type"], m["Name"], m["Destination"], m["RW"]) for m in c["Mounts"]}
    return (DIGEST.fullmatch(conf["Image"]) and conf["User"] == "61110:61110"
            and conf.get("Labels", {}).get("project") == "ch-blender"
            and host["NetworkMode"] == "none" and host["RestartPolicy"]["Name"] == "no"
            and host["ReadonlyRootfs"] and not host["Privileged"] and not host["PortBindings"]
            and host["Memory"] == MEM and host["MemorySwap"] == MEM
            and host["NanoCpus"] == 2_000_000_000 and host["PidsLimit"] == 128
            and "ALL" in host["CapDrop"] and not host.get("CapAdd")
            and any(x.startswith("no-new-privileges") for x in host["SecurityOpt"])
            and set(host["Tmpfs"]) == {"/tmp"} and mounts == {("volume", VOLUME, "/jobs", True)})


def stopped(c):
    return c is not None and c["State"]["Status"] in ("exited", "created")


def swap(backup, candidate):
    # Never force-remove or stop any container. Recheck after rename to catch
    # a manual start racing with the initial stopped-state check.
    if backup:
        docker("container", "rm", BACKUP)
    docker("container", "rename", NAME, BACKUP)
    try:
        if not stopped(inspect(BACKUP)):
            raise RuntimeError("manual render started; deferring replacement")
        docker("container", "rename", candidate, NAME)
    except Exception:
        docker("container", "rename", BACKUP, NAME)
        raise
    if not stopped(inspect(NAME)):
        raise RuntimeError("new worker state unexpectedly changed")


def update(check_only):
    current = inspect(NAME)
    if not current or not compatible(current):
        raise RuntimeError("worker missing or configuration diverged; no changes")
    if not stopped(current):
        print("DEFERRED: render in progress")
        return
    revision = approved_revision()
    if revision is None:
        print("DEFERRED: main has no approved image")
        return
    current_image = json.loads(docker("image", "inspect", current["Image"], quiet=True))[0]
    if (current_image["Config"].get("Labels") or {}).get("org.opencontainers.image.revision") == revision:
        print("UP_TO_DATE:", revision)
        return
    if shutil.disk_usage(docker("info", "--format", "{{.DockerRootDir}}", quiet=True).strip()).free < 5 * 1024**3:
        print("DEFERRED: insufficient free disk")
        return
    if check_only:
        print("ELIGIBLE:", revision)
        return
    backup = inspect(BACKUP)
    if inspect(CANDIDATE) or (backup and (not stopped(backup) or not compatible(backup))):
        raise RuntimeError("existing backup or candidate needs review; no changes")
    tag = IMAGE + ":sha-" + revision
    docker("pull", tag)
    image = json.loads(docker("image", "inspect", tag, quiet=True))[0]
    labels = image["Config"].get("Labels") or {}
    matches = [d for d in image["RepoDigests"] if DIGEST.fullmatch(d)]
    if (len(matches) != 1 or image["Architecture"] != "amd64" or image["Config"]["User"] != "61110:61110"
            or labels.get("org.opencontainers.image.source") != SOURCE
            or labels.get("org.opencontainers.image.revision") != revision or approved_revision() != revision):
        raise RuntimeError("image digest, metadata or approved main no longer matches")
    if not stopped(inspect(NAME)):
        print("DEFERRED: render started while downloading")
        return
    docker("create", "--name", CANDIDATE, "--label", "project=ch-blender", "--pull", "never",
           "--restart=no", "--network=none", "--cap-drop=ALL", "--security-opt=no-new-privileges",
           "--read-only", "--tmpfs", "/tmp:rw,nosuid,nodev,size=256m,mode=1777",
           "--env", "HOME=/tmp", "--env", "PYTHONDONTWRITEBYTECODE=1", "--memory=1536m",
           "--memory-swap=1536m", "--cpus=2", "--pids-limit=128",
           "--mount", "type=volume,src=" + VOLUME + ",dst=/jobs,volume-nocopy",
           "--entrypoint", "/bin/sh", matches[0], "-c",
           'set -eu; cd /jobs; job=/jobs/render.py; if [ ! -f "$job" ]; then job=/opt/ch-probe/smoke.py; fi; '
           'exec timeout --kill-after=15s 600s python -u "$job"')
    created = inspect(CANDIDATE)
    # Keep recovery manual on surprises. Do not retry a potentially partial swap.
    if not created or not compatible(created) or not stopped(created):
        raise RuntimeError("candidate configuration failed verification")
    if not stopped(inspect(NAME)):
        docker("container", "rm", CANDIDATE)
        print("DEFERRED: render started before promotion")
        return
    swap(backup, CANDIDATE)
    print("DEPLOYED_STOPPED:", revision, matches[0])


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--check"]):
        raise SystemExit("usage: update_worker.py [--check]")
    with open("/run/lock/ch-blender-render-update.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        update(bool(sys.argv[1:]))
