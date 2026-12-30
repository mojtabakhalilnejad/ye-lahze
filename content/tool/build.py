#!/usr/bin/env python3
"""Writes content/pack/stages/*.json and content/pack/sprites.json.

    python3 content/tool/build.py           # regenerate
    python3 content/tool/build.py --check   # fail if the files are stale

Stages listed in HAND_WRITTEN are edited as JSON directly and never touched.
"""
import hashlib
import importlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
PACK = ROOT.parent / "pack"
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import dsl  # noqa: E402

HAND_WRITTEN = ["home-snowy-tv", "home-close-the-shir"]
MODULES = ["sample", "home_school", "alley_party", "travel"]
# DESIGN.md: the game never ranks or insults the player.
BANNED = ["باهوش", "IQ", "خنگ", "درصد مردم", "٪ مردم"]


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def sprite_entry(name):
    """`ready` once the drawing is in pack/sprites, with the hash of its bytes."""
    art = PACK / "sprites" / f"{name}.webp"
    if not art.exists():
        return {"status": "planned"}
    return {"status": "ready", "path": f"sprites/{art.name}",
            "sha256": hashlib.sha256(art.read_bytes()).hexdigest(),
            "author": "Ye Lahze (drawn by Claude)", "license": "All rights reserved"}


def outputs():
    for name in MODULES:
        if (ROOT / f"{name}.py").exists():
            importlib.import_module(name)
    stages = {s.head["id"]: s.json() for s in dsl.STAGES}
    assert len(stages) == len(dsl.STAGES), "duplicate stage id"
    files = {PACK / "stages" / f"{i}.json": dump(s) for i, s in stages.items()}
    for i in HAND_WRITTEN:
        stages[i] = json.loads((PACK / "stages" / f"{i}.json").read_text("utf-8"))
    sprites = sorted({st["sprite"] for s in stages.values() for o in s["objects"]
                      for st in o["states"].values() if "sprite" in st})
    # One compact line per drawing: the engine refuses a manifest over 64 KiB.
    lines = [json.dumps({i: sprite_entry(i)}, ensure_ascii=False, separators=(",", ":"))[1:-1] for i in sprites]
    files[PACK / "sprites.json"] = "{\n" + ",\n".join(lines) + "\n}\n"
    return stages, files


def lint(stages):
    errors = []
    for i, s in stages.items():
        text = json.dumps(s, ensure_ascii=False)
        errors += [f"{i}: banned word {w}" for w in BANNED if w in text]
        # The accessible action list must not be a list of only right moves.
        if all(a["id"] in s["solution"] for a in s["actions"]):
            errors.append(f"{i}: every action is part of the solution")
        errors += [f"{i}: harmless move {a['id']} has no feedback"
                   for a in s["actions"] if not a.get("set") and not a.get("feedback")]
    return errors


def main():
    stages, files = outputs()
    errors = lint(stages)
    used = {st["sprite"] for s in stages.values() for o in s["objects"]
            for st in o["states"].values() if "sprite" in st}
    errors += [f"unused drawing: {p.name}" for p in (PACK / "sprites").glob("*") if p.stem not in used]
    on_disk = set((PACK / "stages").glob("*.json"))
    expected = set(files) | {PACK / "stages" / f"{i}.json" for i in HAND_WRITTEN}
    if "--check" in sys.argv:
        errors += [f"stale: {p.name}" for p, t in files.items()
                   if not p.exists() or p.read_text("utf-8") != t]
        errors += [f"unexpected: {p.name}" for p in on_disk - expected]
    else:
        for p, t in files.items():
            p.write_text(t, "utf-8")
        for p in on_disk - expected:
            p.unlink()
    for e in errors:
        print("ERROR", e)
    print(f"{len(stages)} stages")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
