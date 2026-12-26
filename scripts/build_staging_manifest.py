#!/usr/bin/env python3
"""Build a standalone manifest for repo-owned, test-only release assets."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

def digest_file(path):
    md5 = hashlib.md5()
    sha = hashlib.sha256()
    size = 0
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(4 * 1024 * 1024), b""):
            size += len(chunk)
            md5.update(chunk)
            sha.update(chunk)
    return size, md5.hexdigest(), sha.hexdigest()

def build(repo, tag, source, output):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository owner/name")
    if not re.fullmatch(r"dev-[A-Za-z0-9_.-]+", tag):
        raise ValueError("Tag must begin with dev-")
    root = source.resolve()
    if not root.is_dir():
        raise FileNotFoundError(root)
    seen = set()
    assets = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if not path.resolve().is_relative_to(root):
            raise ValueError("File escapes staging directory")
        if path.name in seen:
            raise ValueError("Duplicate filename; Release assets require unique names: " + path.name)
        seen.add(path.name)
        size, md5, sha = digest_file(path)
        if size >= 2_000_000_000:
            raise ValueError("Release asset too large: " + str(path))
        assets.append({
            "name": path.name,
            "target": "dev/" + path.relative_to(root).as_posix(),
            "url": f"https://github.com/{repo}/releases/download/{tag}/{path.name}",
            "size": size,
            "md5": md5,
            "sha256": sha,
        })
    if not assets:
        raise ValueError("At least one test asset is required")
    manifest = {
        "schema": 1,
        "channel": "development",
        "patch_version": 0,
        "version_name": "dev-only",
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "notes": "Test Server — development-only files; not a production ROS Eternal update.",
        "features": ["Test Server"],
        "assets": assets,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {len(assets)} owned test assets: {output}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True)
    p.add_argument("--tag", default="dev-test-v1")
    p.add_argument("--assets", type=Path, default=Path("staging/assets"))
    p.add_argument("--output", type=Path, default=Path("staging/patch_manifest.json"))
    a = p.parse_args()
    build(a.repo, a.tag, a.assets, a.output)
