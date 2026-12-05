"""Discover queued jobs and distinguish content changes from pure relocation."""
import argparse
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

PREFIX = "tools/ch_blender/jobs/"
PART = re.compile(r"[A-Za-z0-9_.-]+", re.ASCII)
ROOT = Path(__file__).resolve().parents[2]


def valid_path(path):
    if not isinstance(path, str) or not path.startswith(PREFIX) or not path.endswith(".job.json"):
        return False
    parts = path[len(PREFIX):].split("/")
    return all(p not in ("", ".", "..") and PART.fullmatch(p) for p in parts)


def discover(root):
    return sorted(p for p in root.rglob("*.job.json") if p.is_file() and not p.is_symlink())


def resolve_job_path(root, value):
    if not value:
        return None
    path = Path(value)
    path = path.resolve() if path.is_absolute() else (root / path).resolve()
    if path.exists() or path.parent != root / PREFIX.rstrip("/") or not path.name.endswith(".job.json"):
        return path
    matches = [p for p in discover(path.parent) if p.name == path.name]
    # Ambiguous or nonexistent aliases remain unresolved and fail normal validation.
    return matches[0] if len(matches) == 1 else path


def read_tree(root, ref):
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("Expected full commit SHA; never fall back to the entire queue")
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", "--full-tree", ref, "--", PREFIX],
                                  cwd=root)
    result, names = {}, set()
    for record in raw.split(b"\0"):
        if not record:
            continue
        header, name = record.split(b"\t",1)
        path = name.decode("utf-8")
        if not path.endswith(".job.json"):
            continue
        mode, kind, sha = header.decode("ascii").split()
        if not valid_path(path) or kind != "blob" or mode not in {"100644","100755"}:
            raise ValueError(f"Invalid queue entry: {path}")
        base = PurePosixPath(path).name
        if base in names:
            raise ValueError(f"Duplicate job filename: {base}")
        names.add(base)
        result[path] = sha
    return result


def select_changed(before, after):
    """A byte-identical file relocated out of its old path is not a new render."""
    removed = {(PurePosixPath(p).name,sha) for p,sha in before.items() if p not in after}
    return sorted(p for p,sha in after.items()
                  if before.get(p) != sha and (PurePosixPath(p).name,sha) not in removed)


def select_manual(root, path):
    if not path:
        return []
    if not valid_path(path):
        raise ValueError("Expected repository-relative active queue job path")
    resolved = resolve_job_path(root,path)
    if not resolved.is_relative_to(root) or not resolved.is_file() or resolved.is_symlink():
        raise ValueError("Requested job not found")
    relative = resolved.relative_to(root).as_posix()
    if not valid_path(relative):
        raise ValueError("Requested job outside active queue")
    return [relative]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before")
    parser.add_argument("--head")
    parser.add_argument("--manual")
    parser.add_argument("--github-output", type=Path)
    args = parser.parse_args()
    try:
        if args.manual is not None:
            if args.before or args.head:
                raise ValueError("Manual and diff selection are exclusive")
            paths = select_manual(ROOT,args.manual)
        else:
            paths = select_changed(read_tree(ROOT,args.before or ""),read_tree(ROOT,args.head or ""))
        payload = json.dumps(paths,separators=(",",":"))
        if args.github_output:
            with args.github_output.open("a",encoding="utf-8") as out:
                out.write("paths="+payload+"\n")
                out.write("has-jobs="+("true" if paths else "false")+"\n")
        print(json.dumps({"contract":"CH_JOB_SELECTION_V1","status":"ok","count":len(paths)},separators=(",",":")))
        return 0
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        print(json.dumps({"contract":"CH_JOB_SELECTION_V1","status":"error","message":str(exc)[:200]}))
        return 11


if __name__ == "__main__":
    raise SystemExit(main())
