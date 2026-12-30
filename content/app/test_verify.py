#!/usr/bin/env python3
"""Negative checks: a tampered copy of a good APK must be refused.

    test_verify.py APK ABI SOURCE_SHA LISTING TREE
"""
import pathlib
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from verify import PREFIX, problems  # noqa: E402


def variant(apk, out, extra=(), drop=None, change=None):
    with zipfile.ZipFile(apk) as src, zipfile.ZipFile(out, "w") as dst:
        for n in src.namelist():
            if n != drop:
                dst.writestr(n, src.read(n) + (b" " if n == change else b""))
        for n, data in extra:
            dst.writestr(n, data)


def main():
    apk, abi, sha, listing, tree = sys.argv[1:6]
    listing, tree = pathlib.Path(listing), pathlib.Path(tree)
    assert not problems(apk, abi, sha, listing, tree), "the good APK must pass"
    included = {line.split("  ", 1)[1] for line in listing.read_text().splitlines()}
    other = next(f for f in sorted((tree / "content/pack/stages").glob("*.json")) if f.name not in included)
    stage_file = PREFIX + "private/pack.json"
    cases = {
        "another commit's marker": dict(sha="0" * 40),
        "a left-out stage file": dict(extra=[(PREFIX + "private/" + other.name, other.read_bytes())]),
        "a left-out stage hidden elsewhere": dict(extra=[("assets/notes.bin", other.read_bytes())]),
        "an extra asset": dict(extra=[(PREFIX + "demo/x.json", b"{}")]),
        "a missing pack file": dict(drop=stage_file),
        "a changed pack file": dict(change=stage_file),
    }
    with tempfile.TemporaryDirectory() as d:
        for label, case in cases.items():
            expected_sha = case.pop("sha", sha)
            out = pathlib.Path(d, "t.apk")
            variant(apk, out, **case)
            assert problems(out, abi, expected_sha, listing, tree), f"accepted {label}"
    print(f"negative checks: {len(cases)} of {len(cases)} refused")


if __name__ == "__main__":
    main()
