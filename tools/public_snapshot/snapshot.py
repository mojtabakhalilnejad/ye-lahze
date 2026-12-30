#!/usr/bin/env python3
"""Builds the public engine snapshot from one private commit. Pushes nothing.

    python3 tools/public_snapshot/snapshot.py --ref <commit> --out <new dir>

Every byte comes from that commit (never from the working tree), only paths in
allowlist.txt are copied, and the result is scanned before it is committed. The
output is a new git repository with a single commit and no private history.
The commit SHA depends only on file contents and the source commit's date.
"""
import argparse
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ALLOWLIST = "tools/public_snapshot/allowlist.txt"
# Private material the snapshot is compared against. A path that ends in "/"
# means every file under it. Add new private level folders here or --private.
PRIVATE = [
    "docs/DESIGN.md",
    "docs/LEVELS.md",
    "docs/PROJECT_BRIEF.md",
    "docs/ROADMAP.md",
    "content/",
]
AUTHOR = ("Ye Lahze", "noreply@example.invalid")
MESSAGE = "Initial public snapshot of the stage contract engine\n"
UPDATE_MESSAGE = "Update the public snapshot\n"

FORBIDDEN = {
    "token": r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|xox[abposr]-[\w-]{10,}"
    r"|AKIA[0-9A-Z]{16}|AIza[\w-]{35}|sk-[\w-]{20,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    # example.invalid is reserved for made-up addresses in tests.
    "email address": r"[\w.+-]+@(?!example\.invalid\b)[\w-]+\.[A-Za-z]{2,}",
    "Slack or chat reference": r"(?i:slack\.com|#ye-lahze|claude\.ai)|\b[CU]0[A-Z0-9]{8,}\b"
    r"|\b(?:session|chan|cmsg)_[A-Za-z0-9]{10,}",
    "private repository name": r"mojtabakhalilnejad/ye-lahze(?!-engine)",
    "pull request link": r"/pull/\d+",
}
# Whole URLs, compared exactly. Each one was read in the file that holds it.
URLS = {
    "https://pub.dev",
    "https://dart.dev/tools/pub/glossary#lockfile",
    "https://dart.dev/tools#ides-and-editors",
    "https://dart.dev/lints.",
    "https://dart.dev/guides/language/analysis-options",
    "https://flutter.dev/to/reference-keystore",
    "https://flutter.dev/to/review-gradle-config.",
    "https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions",
    "https://developer.android.com/training/package-visibility",
    "https://developer.android.com/reference/android/content/Intent#ACTION_PROCESS_TEXT.",
    "http://schemas.android.com/apk/res/android",
    "https://github.com/rastikerdar/vazirmatn",
    "http://scripts.sil.org/OFL",
    "https://storage.googleapis.com/dart-archive/channels/stable/release/3.14.4/sdk/dartsdk-linux-x64-release.zip",
    "https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.50.4-stable.tar.xz",
}
# Four-word runs that private text and public code may share: button names only.
SHARED_OK = {"راهنما کارها رد کردن"}
# Engine and app files that are deliberately left out.
SKIPPED = ("app/.metadata", "app/README.md", "app/tool/screenshots_test.dart")


class Refused(Exception):
    pass


def git(repo, *args, env=None, data=None):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        env=env,
        input=data,
    ).stdout


def tree(repo, ref):
    """path -> mode for every file in the commit."""
    out = git(repo, "ls-tree", "-r", "-z", "--full-tree", ref).decode()
    return {
        line.split("\t", 1)[1]: line.split()[0] for line in out.split("\0") if line
    }


def blob(repo, ref, path):
    return git(repo, "cat-file", "blob", f"{ref}:{path}")


def read_allowlist(text, pins=None):
    """dest -> source. `pins` collects dest -> sha256 of the binary files."""
    entries = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        line, _, pin = line.partition(" sha256=")
        dest, _, src = (p.strip() for p in line.partition("<-"))
        if pin and pins is not None:
            pins[dest] = pin.strip()
        src = src or dest
        for p in (dest, src):
            if not plain_path(p):
                raise Refused(f"allowlist: not a plain file path: {p!r}")
        if dest in entries:
            raise Refused(f"allowlist: {dest} is listed twice")
        entries[dest] = src
    # Compared without case, as some file systems would merge the two.
    seen = {d.casefold() for d in entries}
    if len(seen) != len(entries):
        raise Refused("allowlist: two destinations differ only in case")
    for d in seen:
        parts = d.split("/")
        if any("/".join(parts[:i]) in seen for i in range(1, len(parts))):
            raise Refused(f"allowlist: {d} is inside another destination file")
    return entries


def plain_path(p):
    """A normal relative path with no .git, backslash, colon or wildcard."""
    return (
        p.isprintable()
        and not set("\\:*?[") & set(p)
        and not p.startswith("/")
        and p == posixpath.normpath(p)
        and not {".", "..", ".git"} & {c.casefold() for c in p.split("/")}
    )


def words(text):
    """Persian words with spelling variants folded together."""
    text = re.sub("[\u064b-\u065f\u0670\u200c]", "", text)
    text = text.translate(str.maketrans("يكىۀة", "یکیهه"))
    return re.findall("[\u0621-\u063a\u0641-\u064a\u0671-\u06d3\u06f0-\u06f9]+", text)


def grams(w, n=4):
    return {" ".join(w[i : i + n]) for i in range(len(w) - n + 1)}


def strings_in(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings_in(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings_in(v)


def secrets_of(files):
    """What must not appear: phrases, ids and whole files of private content."""
    phrases, ids, four, hashes = set(), set(), set(), set()
    for path, data in files.items():
        hashes.add(hashlib.sha256(data).hexdigest())
        text = data.decode("utf-8", "replace")
        four |= grams(words(text))
        if path.endswith(".md"):
            # Stage names are bold, on-screen lines are in guillemets.
            if path.endswith("LEVELS.md"):
                for m in re.findall(r"\*\*(.+?)\*\*|«(.+?)»", text):
                    w = words(m[0] or m[1])
                    if len(w) > 1 or (m[0] and w and len(w[0]) > 4):
                        phrases.add(" ".join(w))
        elif path.endswith(".json"):
            doc = json.loads(data)
            if "/stages/" in path:
                ids.add(doc["id"])
                for s in strings_in(doc):
                    if len(words(s)) > 1:
                        phrases.add(" ".join(words(s)))
            elif isinstance(doc, dict):
                ids |= {k for k in doc if "-" in k}
    # Mechanic names are public: they are an enum in the engine.
    return phrases, ids, four, hashes


def scan(files, secrets, pins=None):
    """Returns a list of problems; empty means clean."""
    phrases, ids, four, hashes = secrets
    problems = []
    for path, data in sorted(files.items()):
        if hashlib.sha256(data).hexdigest() in hashes:
            problems.append(f"{path}: is identical to a private file")
        if path in (pins or {}):  # A reviewed binary: these exact bytes only.
            if hashlib.sha256(data).hexdigest() != pins[path]:
                problems.append(f"{path}: differs from the pinned sha256")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            problems.append(f"{path}: binary file")
            continue
        if "\0" in text:
            problems.append(f"{path}: binary file")
        for name, pattern in FORBIDDEN.items():
            if re.search(pattern, text):
                problems.append(f"{path}: contains a {name}")
        urls = re.findall(r"(?i)https?://[^\s\"'<>)`]+", text)
        bad = sum(u not in URLS for u in urls)
        if bad:  # The URL itself may be private, so it is not repeated.
            problems.append(f"{path}: {bad} URL(s) not on the allowed list")
        w = words(text)
        joined = f" {' '.join(w)} "
        # Report where, not what: the report itself may be shared.
        hit = sum(f" {p} " in joined for p in phrases)
        if hit:
            problems.append(f"{path}: {hit} phrase(s) from private stage content")
        hit = sum(
            bool(re.search(rf"(?<![\w-]){re.escape(i)}(?![\w-])", text + "\n" + path))
            for i in ids
        )
        if hit:
            problems.append(f"{path}: {hit} private stage or sprite id(s)")
        hit = len(grams(w) & four - grams(words(" ".join(SHARED_OK))))
        if hit:
            problems.append(f"{path}: {hit} four-word run(s) shared with private text")
    return problems


def collect(repo, ref, extra_private=(), pins=None, modes=None):
    """`modes` collects dest -> git file mode (plain or executable)."""
    listing = tree(repo, ref)
    if ALLOWLIST not in listing:
        raise Refused(f"{ALLOWLIST} is not in {ref}")
    files = {}
    listed = read_allowlist(blob(repo, ref, ALLOWLIST).decode(), pins)
    for dest, src in listed.items():
        if listing.get(src) not in ("100644", "100755"):  # no links, submodules
            raise Refused(f"{src}: missing, or not a plain file (mode {listing.get(src)})")
        files[dest] = blob(repo, ref, src)
        if modes is not None:
            modes[dest] = listing[src]
    # New code must be reviewed into the allowlist, not dropped silently.
    for path in listing:
        if (
            path.startswith(("packages/stage_contract/", "app/"))
            and not path.startswith(SKIPPED)
            and path not in files
        ):
            raise Refused(f"{path}: code file that the allowlist does not mention")
    private = {}
    for entry in [*PRIVATE, *extra_private]:
        found = [p for p in listing if p == entry or (entry.endswith("/") and p.startswith(entry))]
        if not found:
            raise Refused(f"private source {entry} is not in {ref}; the scan would be blind")
        for p in found:
            private[p] = blob(repo, ref, p)
    return files, private


def private_from(repo, ref):
    """content/ and docs/ of another private commit, e.g. the level branch."""
    return {
        f"{ref}:{p}": blob(repo, ref, p)
        for p in tree(repo, ref)
        if p.startswith(("content/", "docs/"))
        and p != "docs/STAGE_CONTRACT.md"
    }


def build(repo, ref, out, extra_private=(), private_refs=(), parent=None):
    """`parent` = (repository, sha) of the published commit to build on."""
    ref = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()
    pins, modes = {}, {}
    files, private = collect(repo, ref, extra_private, pins, modes)
    for other in private_refs:
        private.update(private_from(repo, other))
    problems = scan(files, secrets_of(private), pins)
    if problems:
        raise Refused("scan failed:\n  " + "\n  ".join(problems))

    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise Refused(f"{out} is not empty")
    out.mkdir(parents=True, exist_ok=True)
    date = git(repo, "show", "-s", "--format=%cI", ref).decode().strip()
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(out),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_AUTHOR_NAME": AUTHOR[0],
        "GIT_AUTHOR_EMAIL": AUTHOR[1],
        "GIT_COMMITTER_NAME": AUTHOR[0],
        "GIT_COMMITTER_EMAIL": AUTHOR[1],
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_DATE": date,
    }
    git(out, "init", "-q", "-b", "main", "--template=", env=env)
    if parent:  # A child of the published commit, so the push is a fast-forward.
        git(out, "fetch", "-q", "--no-tags", str(parent[0]), parent[1], env=env)
        git(out, "update-ref", "refs/heads/main", parent[1], env=env)
    for path, data in files.items():
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        target.chmod(int(modes[path][-3:], 8))
        oid = git(out, "hash-object", "-w", "--no-filters", "--stdin", env=env, data=data)
        git(out, "update-index", "--add", "--cacheinfo", f"{modes[path]},{oid.decode().strip()},{path}", env=env)
    message = UPDATE_MESSAGE if parent else MESSAGE
    empty = ["--allow-empty"] if parent else []
    git(out, "commit", "-q", *empty, "-F", "-", env=env, data=message.encode())
    commit = git(out, "rev-parse", "HEAD", env=env).decode().strip()
    manifest = [
        (p, len(d), hashlib.sha256(d).hexdigest()) for p, d in sorted(files.items())
    ]
    return ref, commit, manifest


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--out", required=True)
    ap.add_argument("--private", action="append", default=[], help="extra private path")
    ap.add_argument(
        "--private-ref", action="append", default=[], help="also compare with this commit"
    )
    ap.add_argument("--parent", help="published commit the new one builds on")
    ap.add_argument("--parent-repo", help="repository or bundle that holds --parent")
    a = ap.parse_args()
    if bool(a.parent) != bool(a.parent_repo):
        ap.error("--parent and --parent-repo go together")
    try:
        ref, commit, manifest = build(
            a.repo, a.ref, a.out, a.private, a.private_ref,
            (a.parent_repo, a.parent) if a.parent else None,
        )
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 1
    print(f"source commit   {ref}\nsnapshot commit {commit}\n")
    print("| file | bytes | sha256 |\n|---|---|---|")
    for p, n, h in manifest:
        print(f"| {p} | {n} | {h} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
