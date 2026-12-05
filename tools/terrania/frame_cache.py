"""Conservative per-frame checkpoints. Cached pixels are candidates, never approvals."""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
from pathlib import Path

CONTRACT = "CH_TERRANIA_FRAME_CACHE_V1"
NAMES = tuple(f"{view}_{i}.png" for view in ("front", "back", "side") for i in range(8))
SHA = re.compile(r"[0-9a-f]{64}", re.ASCII)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprint(src, image, kit, host):
    files = []
    for p in sorted(src.rglob("*")):
        if p.is_symlink():
            raise ValueError("Symlink in staged source")
        if p.is_file():
            files.append([p.relative_to(src).as_posix(), digest(p)])
    if not files or not re.fullmatch(r"[0-9a-f]{40}", kit) or not re.fullmatch(r".+@sha256:[0-9a-f]{64}", image):
        raise ValueError("Invalid cache inputs")
    value = {"contract": CONTRACT, "files": files, "image": image, "kit": kit, "host": host,
             "threads": 2, "device": "CPU"}
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def host_identity():
    # Do not reuse CPU-dependent Cycles/OIDN results on a different CPU family.
    cpu = Path("/proc/cpuinfo").read_text()
    rows = sorted(set(line.strip() for line in cpu.splitlines()
                      if line.split(":", 1)[0].strip() in {"vendor_id", "model name", "cpu family", "model", "stepping", "flags", "microcode"}))
    if not rows or not any(row.startswith("flags") for row in rows):
        raise ValueError("CPU identity unavailable")
    return {"architecture": platform.machine(), "kernel": platform.release(), "cpu": rows}


def load_checkpoint(root, key):
    try:
        path = root / "checkpoint.json"
        if root.is_symlink() or path.is_symlink() or not path.is_file():
            return {}
        data = json.loads(path.read_text())
        if data.get("contract") != CONTRACT or data.get("fingerprint") != key:
            return {}
        frames = data["frames"]
        if not isinstance(frames, dict) or any(n not in NAMES or not isinstance(h, str) or not SHA.fullmatch(h) for n, h in frames.items()):
            return {}
        return frames
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def atomic_checkpoint(root, key, hashes):
    tmp = root / "checkpoint.json.tmp"
    with tmp.open("w", encoding="utf-8") as f:
        json.dump({"contract": CONTRACT, "fingerprint": key, "frames": hashes}, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, root / "checkpoint.json")


def frame_info(path, resolution):
    from PIL import Image
    with Image.open(path) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.size != (resolution, resolution):
            raise ValueError("Invalid frame format or size")
        box = im.getchannel("A").getbbox()
        if not box or min(box[:2]) < 2 or max(box[2:]) > resolution - 2:
            raise ValueError("Empty or cropped frame")
    return digest(path), list(box)


def verified_file(root, name, expected):
    folder = root / "frames"
    path = folder / name
    return (not root.is_symlink() and not folder.is_symlink() and not path.is_symlink()
            and path.is_file() and digest(path) == expected)


class Checkpoint:
    def __init__(self, output, cached, key, resolution):
        if not SHA.fullmatch(key):
            raise ValueError("Invalid render fingerprint")
        self.output, self.cached, self.key, self.resolution = output, cached, key, resolution
        self.previous = load_checkpoint(cached, key)
        self.hashes = {}
        self.reused = 0
        self.rendered = 0

    def restore(self, name):
        expected = self.previous.get(name)
        if expected is None:
            return False
        source = self.cached / "frames" / name
        try:
            if not verified_file(self.cached, name, expected) or frame_info(source, self.resolution)[0] != expected:
                return False
            dest = self.output / "frames" / name
            shutil.copyfile(source, dest)
            self.record(name)
            self.reused += 1
            return True
        except (OSError, ValueError):
            return False

    def record(self, name):
        if name not in NAMES:
            raise ValueError("Unknown frame")
        sha, _ = frame_info(self.output / "frames" / name, self.resolution)
        self.hashes[name] = sha
        atomic_checkpoint(self.output, self.key, self.hashes)


def export_checkpoint(source, target, key):
    # Only copy completed and hash-verified frames, never unjournaled partial writes.
    if (not SHA.fullmatch(key) or source.resolve() == target.resolve()
            or source.resolve().is_relative_to(target.resolve()) or target.resolve().is_relative_to(source.resolve())):
        raise ValueError("Unsafe checkpoint export")
    hashes = load_checkpoint(source, key)
    good = {n: h for n, h in hashes.items() if verified_file(source, n, h)}
    if not good:
        return 0
    if target.is_symlink():
        raise ValueError("Unsafe cache directory")
    if target.exists():
        shutil.rmtree(target)
    (target / "frames").mkdir(parents=True)
    for name in sorted(good):
        shutil.copyfile(source / "frames" / name, target / "frames" / name)
    atomic_checkpoint(target, key, good)
    return len(good)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    fp = sub.add_parser("fingerprint")
    fp.add_argument("--src", type=Path, required=True)
    fp.add_argument("--image", required=True)
    fp.add_argument("--kit", required=True)
    ex = sub.add_parser("export")
    ex.add_argument("--source", type=Path, required=True)
    ex.add_argument("--target", type=Path, required=True)
    ex.add_argument("--key", required=True)
    args = p.parse_args()
    if args.command == "fingerprint":
        print(fingerprint(args.src, args.image, args.kit, host_identity()))
    else:
        print(export_checkpoint(args.source, args.target, args.key))


if __name__ == "__main__":
    main()
