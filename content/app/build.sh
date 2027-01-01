#!/usr/bin/env bash
# Private test APK with all 30 stages.
#   content/app/build.sh OUT_DIR             build, verify and release the APKs
#                                            as OUT_DIR/yelahze-<sha12>/
#   content/app/build.sh OUT_DIR --screens   render screenshots only
#   content/app/build.sh OUT_DIR --release   one APK for stores, as
#                                            OUT_DIR/yelahze-VERSION-<sha12>/
# Every input comes from `git archive HEAD`, so what is on disk but not
# committed cannot get in. Needs flutter 3.50.4 on PATH and ANDROID_HOME.
# A test APK holds real puzzles and answers and is signed with the debug key:
# share it with the owner only. --release signs with the owner's key, given as
# YELAHZE_KEYSTORE (a path outside the repository) and YELAHZE_KEYSTORE_PASSWORD,
# and takes its version from release_version.txt. Raise both parts of it for
# every update: stores refuse a build number they have seen.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$1"
out="$(cd "$1" && pwd)"
if [[ -n $(git -C "$repo" status --porcelain) ]]; then
  echo "refusing to build: the working tree has uncommitted changes" >&2
  exit 1
fi
sha="$(git -C "$repo" rev-parse HEAD)"
work="$(mktemp -d)"
# Staging sits inside OUT_DIR so that the release is a rename, not a copy.
staging=""
trap 'rm -rf "$work" ${staging:+"$staging"}' EXIT
if [[ ${2:-} != --screens ]]; then
  label="yelahze-${sha:0:12}"
  if [[ ${2:-} == --release ]]; then
    : "${YELAHZE_KEYSTORE:?}" "${YELAHZE_KEYSTORE_PASSWORD:?}"
    YELAHZE_KEYSTORE="$(realpath -e "$YELAHZE_KEYSTORE")"
    case "$YELAHZE_KEYSTORE" in "$repo"/*) echo "the key must not be inside the repository" >&2; exit 1 ;; esac
    export YELAHZE_KEYSTORE YELAHZE_KEYSTORE_PASSWORD
    version="$(git -C "$repo" show "$sha:content/app/release_version.txt")"
    [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+\+[1-9][0-9]*$ ]] || { echo "bad release_version.txt" >&2; exit 1; }
    label="yelahze-${version%+*}-${sha:0:12}"
  else
    unset YELAHZE_KEYSTORE
  fi
  release="$out/$label"
  staging="$(mktemp -d "$out/.staging-XXXXXX")"
fi
tree="$work/tree" listing="$work/PACK_MANIFEST.txt"
mkdir -p "$tree"
git -C "$repo" archive "$sha" app packages content | tar -x -C "$tree"

app="$tree/app"
pack_sha="$(python3 -B "$tree/content/app/pack.py" "$tree" "$app/assets/private" "$listing")"
cp "$tree/content/app/main_private.dart" "$app/lib/"
# The synthetic demo stages are not part of this build.
sed -i 's#^    - assets/demo/$#    - assets/private/\n    - assets/private/sprites/#' "$app/pubspec.yaml"
grep -q 'assets/private/sprites/' "$app/pubspec.yaml"

cd "$app"
flutter pub get --enforce-lockfile
if [[ ${2:-} == --screens ]]; then
  mkdir -p tool
  cp "$tree/content/app/screens_test.dart" tool/
  flutter test --update-goldens tool/screens_test.dart
  cp build/screenshots/*.png "$out/"
  exit
fi
defines=(--dart-define=SOURCE_SHA="$sha" --dart-define=PACK_SHA="$pack_sha")
if [[ -n ${version:-} ]]; then
  # One file for both ABIs: nobody has to pick the right one for their phone.
  flutter build apk --release --target-platform android-arm64,android-arm \
    --build-name "${version%+*}" --build-number "${version#*+}" \
    -t lib/main_private.dart "${defines[@]}" --dart-define=APP_VERSION="${version%+*}"
else
  flutter build apk --release --split-per-abi --target-platform android-arm64,android-arm \
    -t lib/main_private.dart "${defines[@]}"
fi
info="source_sha $sha
engine_tree $(git -C "$repo" rev-parse "$sha:packages/stage_contract")
content_tree $(git -C "$repo" rev-parse "$sha:content")
pack_sha256 $pack_sha"
# Both ABIs are checked in staging; nothing is released unless both pass.
for abi in arm64-v8a armeabi-v7a; do
  apk="build/app/outputs/flutter-apk/app-$abi-release.apk"
  name="$label-$abi.apk"
  if [[ -n ${version:-} ]]; then
    apk="build/app/outputs/flutter-apk/app-release.apk"
    name="$label.apk"
  fi
  cp "$apk" "$staging/$name"
  python3 -B "$tree/content/app/verify.py" "$staging/$name" "$abi" "$sha" "$listing" "$tree"
  python3 -B "$tree/content/app/test_verify.py" "$staging/$name" "$abi" "$sha" "$listing" "$tree"
  line="$(cd "$staging" && sha256sum "$name")"
  [[ $info == *"$line"* ]] || info+=$'\n'"$line"
done
if [[ -n ${version:-} ]]; then
  identity="$(python3 -B "$tree/content/app/verify_release.py" "$staging/$name" "$version" --negative)"
  info+=$'\n'"$identity"
fi
echo "$info" >"$staging/BUILD_INFO.txt"
cp "$listing" "$staging/"
chmod 755 "$staging"
# Nothing else in OUT_DIR is ours to delete: only an earlier build of this very
# commit, and only once the new one has passed. Then one rename: the whole
# release appears, or nothing does.
sync
rm -rf "$release"
mv -T "$staging" "$release"
cat "$release/BUILD_INFO.txt"
