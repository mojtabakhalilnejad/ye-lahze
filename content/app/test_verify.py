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
    stage = min((tree / "content/pack/stages").glob("*.json"))
    stage_file = PREFIX + "private/pack.json"
    # Same files listed in another order: every asset still matches, so only
    # the compiled pack marker can give it away.
    with zipfile.ZipFile(apk) as z:
        assert z.testzip() is None
    lines = listing.read_text().splitlines(keepends=True)
    cases = {
        "another pack's marker": dict(listing="".join(reversed(lines))),
        "a duplicate entry": dict(extra=[(stage_file, b"{}")]),
        "a missing font": dict(drop=PREFIX + "fonts/Vazirmatn-Bold.ttf"),
        "a changed font": dict(change=PREFIX + "fonts/OFL.txt"),
        "another commit's marker": dict(sha="0" * 40),
        "an extra stage file": dict(extra=[(PREFIX + "private/extra.json", stage.read_bytes())]),
        "a stage copied elsewhere": dict(extra=[("assets/notes.bin", stage.read_bytes())]),
        "an extra asset": dict(extra=[(PREFIX + "demo/x.json", b"{}")]),
        "a missing pack file": dict(drop=stage_file),
        "a changed pack file": dict(change=stage_file),
    }
    with tempfile.TemporaryDirectory() as d:
        for label, case in cases.items():
            expected_sha = case.pop("sha", sha)
            expected = listing
            if "listing" in case:
                expected = pathlib.Path(d, "listing")
                expected.write_text(case.pop("listing"))
            out = pathlib.Path(d, "t.apk")
            variant(apk, out, **case)
            found = problems(out, abi, expected_sha, expected, tree)
            assert found, f"accepted {label}"
            if label == "another pack's marker":
                assert all(p.startswith("no pack marker") for p in found), found
    print(f"negative checks: {len(cases)} of {len(cases)} refused")


if __name__ == "__main__":
    main()
