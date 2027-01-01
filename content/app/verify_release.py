#!/usr/bin/env python3
"""Checks that a store APK is the app it claims to be and is safe to hand over.

    verify_release.py APK VERSION [--negative]

Package, name, version, target, permissions, debuggable flag, 16 KB alignment of
the file and of every 64-bit library, and the signature: valid, v2 or later, by
exactly one certificate, which is the one in the release keystore (and the one
in release_cert.txt next to this file, once that exists). --negative also proves
that altered copies are refused. Needs ANDROID_HOME, YELAHZE_KEYSTORE and
YELAHZE_KEYSTORE_PASSWORD. Prints the lines for BUILD_INFO.txt.
"""
import hashlib
import os
import pathlib
import re
import struct
import subprocess
import sys
import tempfile
import zipfile

PACKAGE, LABEL, TARGET, PAGE = "ir.yelahze.game", "یه لحظه!", "36", 16384
# Declared by androidx.core for the app itself (signature level) and granted to
# nobody else. Android shows no prompt for it. Anything else is refused.
OWN_PERMISSION = f"{PACKAGE}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"


def tool(name):
    found = pathlib.Path(os.environ["ANDROID_HOME"], "build-tools").glob(f"*/{name}")
    return str(max(found, key=lambda p: [int(n) for n in re.findall(r"\d+", p.parent.name)]))


def run(*args):
    return subprocess.run(args, capture_output=True, text=True)


def badging_problems(text, version):
    name, code = version.split("+")
    found = [f"lacks {want}" for want in (
        f"package: name='{PACKAGE}' versionCode='{code}' versionName='{name}'",
        f"application-label:'{LABEL}'",
        f"targetSdkVersion:'{TARGET}'",
    ) if want not in text]
    if re.search(r"^application-debuggable", text, re.M):
        found.append("debuggable")
    for line in re.findall(r"^uses-permission.*", text, re.M):
        if line != f"uses-permission: name='{OWN_PERMISSION}'":
            found.append(f"asks for a permission: {line}")
    return found


def elf_problems(name, data):
    """Every LOAD segment needs 16 KB alignment, and offset and address must agree."""
    if data[:5] != b"\x7fELF\x02":
        return [f"{name} is not a 64-bit library"]
    start = struct.unpack_from("<Q", data, 32)[0]
    size, count = struct.unpack_from("<HH", data, 54)
    loads = [p for p in (struct.unpack_from("<IIQQQQQQ", data, start + i * size)
                         for i in range(count)) if p[0] == 1]
    found = [] if loads else [f"{name} has no LOAD segment"]
    for _, _, offset, vaddr, _, _, _, align in loads:
        if align < PAGE or align % PAGE:
            found.append(f"{name}: segment aligned to {align}")
        elif (offset - vaddr) % align:
            found.append(f"{name}: offset and address disagree")
    return found


def signature_problems(apk, expected):
    result = run(tool("apksigner"), "verify", "--verbose", "--print-certs", apk)
    if result.returncode:
        return ["signature does not verify"]
    text = result.stdout
    found = []
    if not re.search(r"^Verified using v(2|3|3\.1) scheme .*: true$", text, re.M):
        found.append("no v2 or v3 signature")
    if "Number of signers: 1\n" not in text:
        found.append("not exactly one signer")
    certs = set(re.findall(r"certificate SHA-256 digest: ([0-9a-f]{64})", text))
    if certs != {expected}:
        found.append("not signed by the release key alone")
    return found


def problems(apk, version, expected):
    apk = str(apk)
    badging = run(tool("aapt2"), "dump", "badging", apk)
    found = ["unreadable manifest"] if badging.returncode else badging_problems(badging.stdout, version)
    if run(tool("zipalign"), "-c", "-P", "16", "4", apk).returncode:
        found.append("zipalign -P 16 fails")
    with zipfile.ZipFile(apk) as z:
        libs = [n for n in z.namelist() if re.fullmatch(r"lib/(arm64-v8a|x86_64)/[^/]+\.so", n)]
        if not libs:
            found.append("no 64-bit library")
        for n in libs:
            found += elf_problems(n, z.read(n))
    return found + signature_problems(apk, expected)


def certificate(keystore, password_env):
    der = subprocess.run(["keytool", "-exportcert", "-alias", "yelahze", "-keystore", keystore,
                          "-storepass:env", password_env], capture_output=True)
    if der.returncode:
        sys.exit("ERROR cannot read the certificate: wrong password or alias?")
    return hashlib.sha256(der.stdout).hexdigest()


def negative(apk, version, expected):
    data = pathlib.Path(apk).read_bytes()
    with zipfile.ZipFile(apk) as z:
        lib = z.read("lib/arm64-v8a/libapp.so")
        entry = z.getinfo("lib/arm64-v8a/libapp.so")
    badging = run(tool("aapt2"), "dump", "badging", str(apk)).stdout
    start = struct.unpack_from("<Q", lib, 32)[0]
    size, count = struct.unpack_from("<HH", lib, 54)
    load = next(start + i * size for i in range(count)
                if struct.unpack_from("<I", lib, start + i * size)[0] == 1)

    def patched(at, value):
        return lib[:at] + struct.pack("<Q", value) + lib[at + 8:]

    vaddr = struct.unpack_from("<Q", lib, load + 16)[0]
    checks = {
        "an internet permission": badging_problems(
            badging + "uses-permission: name='android.permission.INTERNET'\n", version),
        "a permission of another app": badging_problems(
            badging + "uses-permission: name='com.example.ads.READ'\n", version),
        "a permission for some versions only": badging_problems(
            badging + "uses-permission-sdk-23: name='android.permission.CAMERA'\n", version),
        "a debuggable app": badging_problems(badging + "application-debuggable\n", version),
        "another version": badging_problems(badging, "9.9.9+99"),
        "a 4 KB library": elf_problems("x", patched(load + 48, 4096)),
        "a shifted library": elf_problems("x", patched(load + 16, vaddr + 4096)),
    }
    with tempfile.TemporaryDirectory() as d:
        os.environ["YELAHZE_TEST_PASSWORD"] = "throwaway"
        keys = [str(pathlib.Path(d, f"{n}.p12")) for n in "ab"]
        for key in keys:
            subprocess.run(["keytool", "-genkeypair", "-alias", "yelahze", "-keyalg", "RSA", "-keysize", "2048",
                            "-storetype", "PKCS12", "-dname", "CN=Test", "-keystore", key,
                            "-storepass:env", "YELAHZE_TEST_PASSWORD"], check=True, capture_output=True)

        def signed(name, used):
            out = str(pathlib.Path(d, name))
            args = [tool("apksigner"), "sign", "--out", out]
            for i, key in enumerate(used):
                args += (["--next-signer"] if i else []) + [
                    "--ks", key, "--ks-key-alias", "yelahze", "--ks-pass", "env:YELAHZE_TEST_PASSWORD",
                    "--v1-signer-name", f"S{i}"]
            if len(used) > 1:
                args += ["--v3-signing-enabled", "false"]
            subprocess.run([*args, str(apk)], check=True, capture_output=True)
            return out

        changed = pathlib.Path(d, "changed.apk")
        at = entry.header_offset + 200
        changed.write_bytes(data[:at] + bytes([data[at] ^ 1]) + data[at + 1:])
        checks["a changed file"] = signature_problems(str(changed), expected)
        checks["another signer"] = problems(signed("other.apk", keys[:1]), version, expected)
        own = certificate(keys[0], "YELAHZE_TEST_PASSWORD")
        assert not signature_problems(signed("same.apk", keys[:1]), own), "a good signature must pass"
        checks["a second signer"] = signature_problems(signed("two.apk", keys), own)
        shifted = pathlib.Path(d, "shifted.apk")
        with zipfile.ZipFile(shifted, "w", zipfile.ZIP_STORED) as z:
            z.writestr("a", b"1")
            z.writestr("lib/arm64-v8a/libapp.so", lib)
        aligned = run(tool("zipalign"), "-c", "-P", "16", "4", str(shifted)).returncode
        checks["an unaligned file"] = ["zipalign"] if aligned else []
    for label, found in checks.items():
        assert found, f"accepted {label}"
    return len(checks)


def main():
    apk, version = sys.argv[1:3]
    expected = certificate(os.environ["YELAHZE_KEYSTORE"], "YELAHZE_KEYSTORE_PASSWORD")
    pinned = pathlib.Path(__file__).resolve().parent / "release_cert.txt"
    if pinned.exists() and pinned.read_text().strip() != expected:
        sys.exit("ERROR this is not the key that earlier releases were signed with")
    found = problems(apk, version, expected)
    for p in found:
        print("ERROR", p, file=sys.stderr)
    if found:
        sys.exit(1)
    if "--negative" in sys.argv:
        print(f"release negative checks: {negative(apk, version, expected)} refused", file=sys.stderr)
    print(f"version {version}\nsigner_sha256 {expected}")


if __name__ == "__main__":
    main()
