// Private test build: all 30 stages with their art. build.sh copies this
// into a throwaway copy of app/; it must never move into app/ itself.
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:stage_contract/stage_contract.dart';

import 'main.dart' show YeLahzeApp;
import 'src/build_info.dart';
import 'src/pack.dart';
import 'src/progress.dart';
import 'src/sprites.dart';

const sampleStages = [
  'home-snowy-tv',
  'home-ice-cream',
  'home-remote',
  'home-dad-sleeping',
  'home-close-the-shir',
  'home-cockroach',
  'school-absent',
  'school-missing-letter',
  'school-last-bell',
  'school-five-lines',
  'school-heavy-bag',
  'school-line-up',
  'alley-ring-and-run',
  'alley-small-goal',
  'alley-double-ball',
  'alley-kite',
  'alley-push-car',
  'alley-bread-queue',
  'party-taarof',
  'party-tea',
  'party-shoes',
  'party-sofreh',
  'party-birthday-candle',
  'party-photo-frame',
  'travel-picnic',
  'travel-roof-rack',
  'travel-phone',
  'travel-sun-in-eyes',
  'travel-folding-map',
  'travel-souvenir-photo',
];

const chapterNames = {
  'home': 'خانه',
  'school': 'مدرسه',
  'alley': 'کوچه',
  'party': 'مهمانی',
  'travel': 'سفر',
};

const _root = 'assets/private';

/// Hash of the list of pack files, set by build.sh and checked in the APK.
const packSha = String.fromEnvironment('PACK_SHA', defaultValue: 'unmarked');

Future<(Pack, Map<String, String>)> loadSamplePack(AssetBundle bundle) async {
  Future<List<int>> read(String name) async {
    final data = await bundle.load('$_root/$name');
    return data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes);
  }

  final full = loadPackInfo(await read('pack.json'));
  final stages = [for (final id in sampleStages) loadStage(await read('$id.json'))];
  // Only chapters the sample uses, so no empty heading is shown.
  final info = PackInfo(
    chapters: [
      for (final c in full.chapters)
        if (stages.any((s) => s.chapter == c)) c,
    ],
    mechanics: full.mechanics,
  );
  final manifestBytes = await read('sprites.json');
  final ready = loadManifest(manifestBytes);
  final manifest = decodeStrict(manifestBytes) as Map<String, Object?>;
  final art = <String, String>{
    for (final e in ready.entries)
      if (e.value) e.key: (manifest[e.key] as Map)['path'] as String,
  };
  final drawn = {
    for (final s in stages)
      for (final o in s.objects.values)
        // The app draws the prompt card itself.
        if (o.role != ObjectRole.prompt)
          for (final st in o.states.values)
            if (st.sprite case final name?) (s.id, name),
  };
  final errors = [
    ...validatePack(info, stages),
    for (final s in stages)
      for (final e in validateStage(s, knownSprites: ready.keys.toSet()))
        '${s.id}: $e',
    for (final (id, name) in drawn)
      if (!art.containsKey(name)) '$id: no art for $name',
  ];
  if (errors.isNotEmpty) throw StateError(errors.join('\n'));
  stages.sort((a, b) {
    final c = info.chapters
        .indexOf(a.chapter)
        .compareTo(info.chapters.indexOf(b.chapter));
    return c != 0 ? c : a.order.compareTo(b.order);
  });
  return (Pack(info, stages), art);
}

SpriteBuilder artBuilder(Map<String, String> art) =>
    (sprite) => Image.asset(
      '$_root/${art[sprite]}',
      fit: BoxFit.contain,
      filterQuality: FilterQuality.medium,
      gaplessPlayback: true,
    );

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  LicenseRegistry.addLicense(() async* {
    yield LicenseEntryWithLineBreaks([
      'Vazirmatn',
    ], await rootBundle.loadString('assets/fonts/OFL.txt'));
  });
  // Also keeps both markers in the compiled code, where verify.py looks.
  debugPrint('pack $packSha source $sourceSha');
  final (pack, art) = await loadSamplePack(rootBundle);
  runApp(
    YeLahzeApp(
      pack: pack,
      chapterNames: chapterNames,
      spriteBuilder: artBuilder(art),
      progress: await loadProgress(),
    ),
  );
}
