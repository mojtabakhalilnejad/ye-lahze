#!/usr/bin/env bash
# Builds release APKs from the files of one commit, marks them with its SHA and
# records their SHA-256. The result is the directory OUT_DIR/yelahze-<sha12>,
# holding both APKs and BUILD_INFO.txt. One rename creates it, so it is either
# complete or not there, and an older build is never left in OUT_DIR.
#
#   tool/build_apk.sh OUT_DIR [APP_DIR]
#
# APP_DIR is a Flutter app inside the repository; the default is app/ itself.
# The build runs in a fresh export of HEAD, so untracked and ignored files can
# not get into an APK. Two optional variables serve an app with its own pack:
#   PREPARE  script, relative to the repository root, run at the root of the
#            export to assemble generated inputs from committed files
#   TARGET   entry point relative to APP_DIR (default lib/main.dart)
# Both must be relative paths that stay inside the export.
set -euo pipefail

[ $# -ge 1 ] || { echo "usage: $0 OUT_DIR [APP_DIR]" >&2; exit 2; }
mkdir -p "$1"
out=$(cd "$1" && pwd)
rm -rf "$out"/yelahze-* "$out/BUILD_INFO.txt" "$out"/.staging.*

refuse() {
  echo "refusing to build: $1" >&2
  exit 1
}
for path in "${PREPARE:-}" "${TARGET:-}"; do
  case "/$path/" in
    //) ;;
    //* | */../*) refuse "PREPARE and TARGET must be relative, without '..'" ;;
  esac
done

app=$(cd "${2:-$(dirname "$0")/..}" && pwd)
repo=$(git -C "$app" rev-parse --show-toplevel)
dir=$(git -C "$app" rev-parse --show-prefix)
if [ -n "$(git -C "$repo" status --porcelain)" ]; then
  # They would not be in the APK, which is easy to mistake for a tested change.
  refuse "the working tree has uncommitted changes"
fi
sha=$(git -C "$repo" rev-parse HEAD)

work=$(realpath "$(mktemp -d)")
# Staged inside OUT_DIR so that publishing is a rename on one file system.
stage=$(mktemp -d "$out/.staging.XXXXXX")
trap 'rm -rf "$work" "$stage"' EXIT
mkdir "$work/src"
git -C "$repo" archive "$sha" | tar -x -C "$work/src"

if [ -n "${PREPARE:-}" ]; then
  # A regular file of the commit, so that no link can lead to another script.
  case "$(git -C "$repo" ls-tree "$sha" -- "$PREPARE")" in
    100*) ;;
    *) refuse "PREPARE is not a file of this commit" ;;
  esac
  (cd "$work/src" && bash "./$PREPARE")
fi
# PREPARE may have written the entry point, so it is checked in the export.
case "$(realpath -e -- "$work/src/$dir${TARGET:-lib/main.dart}" 2>/dev/null)" in
  "$work/src"/*) ;;
  *) refuse "TARGET is not a file inside the export" ;;
esac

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
  cp "$apk" "$stage/$name"
  info+=$'\n'"apk $(cd "$stage" && sha256sum "$name")"
done

# What the app's own assets are inside the file, to check which pack shipped.
apk="$stage/yelahze-${sha:0:12}-arm64-v8a.apk"
prefix=assets/flutter_assets/assets/
while IFS= read -r entry; do
  digest=$(unzip -p "$apk" "$entry" | sha256sum)
  info+=$'\n'"asset ${digest%% *}  ${entry#"$prefix"}"
done < <(unzip -Z1 "$apk" "$prefix*" | LC_ALL=C sort)

echo "$info" >"$stage/BUILD_INFO.txt"
chmod 755 "$stage"
sync
mv -T "$stage" "$out/yelahze-${sha:0:12}"
cat "$out/yelahze-${sha:0:12}/BUILD_INFO.txt"
