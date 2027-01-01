#!/usr/bin/env bash
# Checks the identity of a store APK: package, name, version, no permissions,
# not debuggable, 16 KB page alignment, and signed by the owner's key.
#   verify_release.sh APK VERSION
# Needs ANDROID_HOME, YELAHZE_KEYSTORE and YELAHZE_KEYSTORE_PASSWORD.
set -euo pipefail
apk="$1" version="$2"
tools="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)"
fail() { echo "ERROR $1" >&2; exit 1; }
badging="$("$tools/aapt2" dump badging "$apk")"
has() { grep -qF -- "$1" <<<"$badging" || fail "APK lacks: $1"; }
has "package: name='ir.yelahze.game' versionCode='${version#*+}' versionName='${version%+*}'"
has "application-label:'یه لحظه!'"
has "targetSdkVersion:'36'"
! grep -q "^application-debuggable" <<<"$badging" || fail "debuggable"
! grep -q "^uses-permission.*'android\.permission\." <<<"$badging" || fail "asks for a permission"
signer="$("$tools/apksigner" verify --print-certs "$apk" | sed -n 's/^Signer #1 certificate SHA-256 digest: //p')"
owner="$(keytool -exportcert -alias yelahze -keystore "$YELAHZE_KEYSTORE" \
  -storepass:env YELAHZE_KEYSTORE_PASSWORD 2>/dev/null | sha256sum | cut -d' ' -f1)"
[[ -n $signer && $signer == "$owner" ]] || fail "not signed by the release key"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
unzip -q "$apk" 'lib/arm64-v8a/*' -d "$work"
for so in "$work"/lib/arm64-v8a/*.so; do
  python3 - "$so" <<'PY' || fail "$(basename "$so") is not 16 KB aligned"
import struct, sys
d = open(sys.argv[1], "rb").read()
off, size, n = struct.unpack_from("<Q", d, 32)[0], *struct.unpack_from("<HH", d, 54)
loads = [struct.unpack_from("<IIQQQQQQ", d, off + i * size) for i in range(n)]
sys.exit(any(p[0] == 1 and p[7] < 16384 for p in loads))
PY
done
echo "version $version"
echo "signer_sha256 $signer"
