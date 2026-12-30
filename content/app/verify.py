#!/usr/bin/env python3
"""Checks a finished APK against the commit and pack it claims to be.

    verify.py APK ABI SOURCE_SHA LISTING TREE

Fails unless: both markers are in the compiled code; the game assets inside are
exactly the listed files with the listed bytes; no left-out stage's id, title or
drawing appears in any entry; and no stage's explanation text appears outside the
listed pack files (a second copy of an answer).
"""
import collections
import hashlib
import json
import pathlib
import sys
import zipfile

PREFIX = "assets/flutter_assets/assets/"
# The only other files under the game's asset folder. All three must be there,
# byte for byte as committed in app/.
FONTS = ("fonts/OFL.txt", "fonts/Vazirmatn-Regular.ttf", "fonts/Vazirmatn-Bold.ttf")


def forbidden_words(tree, listed):
    """Ids, titles and drawing names that belong only to stages left out."""
    inside, outside = set(), set()
    for f in sorted((tree / "content/pack/stages").glob("*.json")):
        s = json.loads(f.read_bytes())
        words = {s["id"], s["title"]} | {
            st["sprite"] for o in s["objects"] for st in o["states"].values() if "sprite" in st}
        (inside if f.name in listed else outside).update(words)
    return outside - inside


def explanations(tree):
    return {json.loads(f.read_bytes())["why"] for f in (tree / "content/pack/stages").glob("*.json")}


def problems(apk, abi, source_sha, listing, tree):
    lines = listing.read_text("utf-8").splitlines()
    want = {name: digest for digest, name in (line.split("  ", 1) for line in lines)}
    pack_sha = hashlib.sha256(listing.read_bytes()).hexdigest()
    found = []
    with zipfile.ZipFile(apk) as z:
        # Two entries with one name would let a checker read one and a phone
        # another, so stop before any lookup by name.
        repeated = sorted(n for n, c in collections.Counter(z.namelist()).items() if c > 1)
        if repeated:
            return [f"duplicate entry {n}" for n in repeated]
        code = z.read(f"lib/{abi}/libapp.so")
        for label, marker in (("source", source_sha), ("pack", pack_sha)):
            if marker.encode() not in code:
                found.append(f"no {label} marker {marker[:12]}")
        assets = {n[len(PREFIX):]: z.read(n) for n in z.namelist() if n.startswith(PREFIX)}
        private = {n[len("private/"):]: d for n, d in assets.items() if n.startswith("private/")}
        found += [f"unexpected asset {n}" for n in assets if not n.startswith("private/") and n not in FONTS]
        for n in FONTS:
            if n not in assets:
                found.append(f"missing font file {n}")
            elif assets[n] != (tree / "app/assets" / n).read_bytes():
                found.append(f"changed font file {n}")
        found += [f"unexpected pack file {n}" for n in sorted(private.keys() - want.keys())]
        found += [f"missing pack file {n}" for n in sorted(want.keys() - private.keys())]
        found += [f"changed pack file {n}" for n in sorted(want.keys() & private.keys())
                  if hashlib.sha256(private[n]).hexdigest() != want[n]]
        words = forbidden_words(tree, {n for n in want if n.endswith(".json")})
        for name in z.namelist():
            data = z.read(name)
            for w in words:
                # Dart keeps non-Latin text as UTF-16.
                if w.encode() in data or w.encode("utf-16-le") in data or w in name:
                    found.append(f"left-out content in {name}")
                    break
        allowed = {PREFIX + "private/" + n for n in want}
        answers = explanations(tree)
        for name in z.namelist():
            if name in allowed:
                continue
            data = z.read(name)
            if any(a.encode() in data or a.encode("utf-16-le") in data for a in answers):
                found.append(f"stage text outside the pack in {name}")
    return found


def main():
    apk, abi, source_sha, listing, tree = sys.argv[1:6]
    found = problems(apk, abi, source_sha, pathlib.Path(listing), pathlib.Path(tree))
    for p in found:
        print("ERROR", pathlib.Path(apk).name, p)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
