#!/usr/bin/env bash
# Builds release APKs from the files of one commit, marks them with its SHA and
# records their SHA-256. Both APKs and BUILD_INFO.txt appear together or not at
# all, and an older build is never left in OUT_DIR.
#
#   tool/build_apk.sh OUT_DIR [APP_DIR]
#
# APP_DIR is a Flutter app inside the repository; the default is app/ itself.
# The build runs in a fresh export of HEAD, so untracked and ignored files can
# not get into an APK. Two optional variables serve an app with its own pack:
#   PREPARE  script, relative to the repository root, run at the root of the
#            export to assemble generated inputs from committed files
#   TARGET   entry point relative to APP_DIR (default lib/main.dart)
set -euo pipefail

[ $# -ge 1 ] || { echo "usage: $0 OUT_DIR [APP_DIR]" >&2; exit 2; }
mkdir -p "$1"
out=$(cd "$1" && pwd)
rm -f "$out"/yelahze-*.apk "$out/BUILD_INFO.txt"

app=$(cd "${2:-$(dirname "$0")/..}" && pwd)
repo=$(git -C "$app" rev-parse --show-toplevel)
dir=$(git -C "$app" rev-parse --show-prefix)
if [ -n "$(git -C "$repo" status --porcelain)" ]; then
  # They would not be in the APK, which is easy to mistake for a tested change.
  echo "refusing to build: the working tree has uncommitted changes" >&2
  exit 1
fi
sha=$(git -C "$repo" rev-parse HEAD)

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/src" "$work/out"
git -C "$repo" archive "$sha" | tar -x -C "$work/src"
if [ -n "${PREPARE:-}" ]; then
  (cd "$work/src" && bash "$PREPARE")
fi

(cd "$work/src/$dir" &&
  flutter pub get --enforce-lockfile &&
  flutter build apk --release --split-per-abi --no-pub \
    --target-platform android-arm64,android-arm \
    --target "${TARGET:-lib/main.dart}" --dart-define=SOURCE_SHA="$sha")

info="source_sha $sha"
for abi in arm64-v8a armeabi-v7a; do
  apk="$work/src/${dir}build/app/outputs/flutter-apk/app-$abi-release.apk"
  # The marker must be inside the compiled code of this very file.
  marked=$(unzip -p "$apk" "lib/$abi/libapp.so" | grep -a -c -- "$sha" || true)
  [ "$marked" != 0 ] || { echo "no source marker in $apk" >&2; exit 1; }
  name="yelahze-${sha:0:12}-$abi.apk"
  cp "$apk" "$work/out/$name"
  info+=$'\n'"apk $(cd "$work/out" && sha256sum "$name")"
done

# What the app's own assets are inside the file, to check which pack shipped.
apk="$work/out/yelahze-${sha:0:12}-arm64-v8a.apk"
prefix=assets/flutter_assets/assets/
while IFS= read -r entry; do
  digest=$(unzip -p "$apk" "$entry" | sha256sum)
  info+=$'\n'"asset ${digest%% *}  ${entry#"$prefix"}"
done < <(unzip -Z1 "$apk" "$prefix*" | LC_ALL=C sort)

echo "$info" >"$work/out/BUILD_INFO.txt"
mv "$work/out"/*.apk "$out/"
mv "$work/out/BUILD_INFO.txt" "$out/"
cat "$out/BUILD_INFO.txt"
