#!/usr/bin/env python3
"""Writes exactly what the sample build may ship, and nothing else.

    pack.py TREE DEST

TREE is a `git archive` of one commit, so ignored or untracked files cannot get
in. The allowlist is derived from the sample stage ids in main_private.dart:
those stage files, the drawings their states use, and a manifest and pack.json
cut down to them. DEST also gets the list of files with their SHA-256, whose own
hash (printed) identifies the pack.
"""
import hashlib
import json
import pathlib
import re
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sample_ids(tree):
    source = (tree / "content/app/main_private.dart").read_text("utf-8")
    block = re.search(r"^const sampleStages = \[(.*?)^\];", source, re.S | re.M)
    ids = re.findall(r"'([a-z0-9-]+)'", block[1])
    if len(ids) != 30 or len(set(ids)) != 30:
        sys.exit(f"expected 30 stages, found {len(ids)}")
    return ids


def build(tree, dest):
    source = tree / "content/pack"
    manifest = json.loads((source / "sprites.json").read_bytes())
    files, stages, used, drawn = {}, [], set(), set()
    for i in sample_ids(tree):
        data = (source / "stages" / f"{i}.json").read_bytes()
        files[f"{i}.json"] = data
        stages.append(json.loads(data))
    for stage in stages:
        for obj in stage["objects"]:
            for state in obj["states"].values():
                if "sprite" in state:
                    used.add(state["sprite"])
                    # The app draws the prompt card itself: no file needed.
                    if obj.get("role") != "prompt":
                        drawn.add(state["sprite"])
    cut = {}
    for name in sorted(used):
        if name not in drawn:
            cut[name] = {"status": "planned"}
            continue
        entry = manifest[name]
        if entry.get("status") != "ready" or entry.get("path") != f"sprites/{name}.webp":
            sys.exit(f"no drawing for {name}")
        data = (source / entry["path"]).read_bytes()
        if sha(data) != entry["sha256"]:
            sys.exit(f"hash of {name} does not match the manifest")
        cut[name] = entry
        files[entry["path"]] = data
    info = json.loads((source / "pack.json").read_bytes())
    for key, field in (("chapters", "chapter"), ("mechanics", "mechanic")):
        info[key] = [v for v in info[key] if any(s[field] == v for s in stages)]
    files["pack.json"] = (json.dumps(info, ensure_ascii=False, indent=2) + "\n").encode()
    # One compact line per drawing: the app refuses a manifest over 64 KiB.
    lines = [json.dumps({k: v}, ensure_ascii=False, separators=(",", ":"))[1:-1] for k, v in cut.items()]
    files["sprites.json"] = ("{\n" + ",\n".join(lines) + "\n}\n").encode()
    for name, data in files.items():
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_bytes(data)
    listing = "".join(f"{sha(d)}  {n}\n" for n, d in sorted(files.items()))
    return listing


def main():
    tree, dest, listing_path = map(pathlib.Path, sys.argv[1:4])
    listing = build(tree, dest)
    listing_path.write_text(listing, "utf-8")
    print(sha(listing.encode()))


if __name__ == "__main__":
    main()
