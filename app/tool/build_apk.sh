#!/usr/bin/env bash
# Builds release APKs that carry the exact source commit, and records their
# SHA-256. Fails rather than leave an older APK looking like a new one.
#
#   tool/build_apk.sh OUT_DIR [APP_DIR]
#
# APP_DIR is a Flutter app using this package; the default is app/ itself.
set -euo pipefail

[ $# -ge 1 ] || { echo "usage: $0 OUT_DIR [APP_DIR]" >&2; exit 2; }
mkdir -p "$1"
out=$(cd "$1" && pwd)
app=$(cd "${2:-$(dirname "$0")/..}" && pwd)

if [ -n "$(git -C "$app" status --porcelain)" ]; then
  echo "refusing to build: the working tree has uncommitted changes" >&2
  exit 1
fi
sha=$(git -C "$app" rev-parse HEAD)

built="$app/build/app/outputs/flutter-apk"
rm -rf "$built"
rm -f "$out"/yelahze-*.apk "$out/BUILD_INFO.txt"

(cd "$app" && flutter build apk --release --split-per-abi \
  --target-platform android-arm64,android-arm --dart-define=SOURCE_SHA="$sha")

info="source_sha $sha"
for abi in arm64-v8a armeabi-v7a; do
  apk="$built/app-$abi-release.apk"
  # The marker must be inside the compiled code of this very file.
  marked=$(unzip -p "$apk" "lib/$abi/libapp.so" | grep -a -c -- "$sha" || true)
  [ "$marked" != 0 ] || { echo "no source marker in $apk" >&2; exit 1; }
  name="yelahze-${sha:0:12}-$abi.apk"
  cp "$apk" "$out/$name"
  info+=$'\n'"$(cd "$out" && sha256sum "$name")"
done
echo "$info" | tee "$out/BUILD_INFO.txt"
