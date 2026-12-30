#!/usr/bin/env bash
# Private test APK with the 8 sample stages.
#   content/app/build.sh OUT_DIR             build the APKs
#   content/app/build.sh OUT_DIR --screens   render screenshots only
# Needs flutter 3.50.4 on PATH and ANDROID_HOME. The APK holds real puzzles and
# answers and is signed with the debug key: share it with the owner only.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
mkdir -p "$1"
out="$(cd "$1" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

git -C "$repo" ls-files app packages | (cd "$repo" && xargs -I{} cp --parents {} "$work")
app="$work/app"
assets="$app/assets/private"
mkdir -p "$assets/sprites"
cp "$repo/content/pack/pack.json" "$repo/content/pack/sprites.json" "$repo"/content/pack/stages/*.json "$assets/"
cp "$repo"/content/pack/sprites/*.webp "$assets/sprites/"
# Ship only the sample stages; the other answers stay out of the APK.
keep=$(sed -n "/^const sampleStages/,/^];/s/^  '\(.*\)',$/\1/p" "$repo/content/app/main_private.dart")
for f in "$assets"/*.json; do
  name=$(basename "$f" .json)
  [[ $name == pack || $name == sprites ]] || grep -qx "$name" <<<"$keep" || rm "$f"
done
cp "$repo/content/app/main_private.dart" "$app/lib/"
sed -i 's#^    - assets/demo/$#    - assets/demo/\n    - assets/private/\n    - assets/private/sprites/#' "$app/pubspec.yaml"
grep -q 'assets/private/sprites/' "$app/pubspec.yaml"

cd "$app"
flutter pub get --enforce-lockfile
if [[ ${2:-} == --screens ]]; then
  mkdir -p tool
  cp "$repo/content/app/screens_test.dart" tool/
  flutter test --update-goldens tool/screens_test.dart
  cp build/screenshots/*.png "$out/"
else
  flutter build apk --release --split-per-abi --target-platform android-arm64,android-arm -t lib/main_private.dart
  cp build/app/outputs/flutter-apk/app-*-release.apk "$out/"
fi
