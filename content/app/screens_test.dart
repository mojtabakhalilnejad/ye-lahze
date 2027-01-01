// Renders the private build to PNG for review (build.sh --screens).
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:stage_contract/stage_contract.dart';
import 'package:yelahze_app/main.dart' show YeLahzeApp;
import 'package:yelahze_app/main_private.dart';
import 'package:yelahze_app/src/game_screen.dart';
import 'package:yelahze_app/src/progress.dart';
import 'package:yelahze_app/src/theme.dart';

Future<void> loadFont(String family, List<String> files) async {
  final loader = FontLoader(family);
  for (final f in files) {
    loader.addFont(
      Future.value(ByteData.sublistView(File(f).readAsBytesSync())),
    );
  }
  await loader.load();
}

/// Image assets decode outside the fake clock.
Future<void> settle(WidgetTester tester) async {
  await tester.runAsync(() async {
    for (final e in find.byType(Image).evaluate()) {
      await precacheImage((e.widget as Image).image, e);
    }
  });
  await tester.pumpAndSettle();
}

void main() {
  setUpAll(() async {
    final flutter = Platform.environment['FLUTTER_ROOT']!;
    await loadFont('Vazirmatn', [
      'assets/fonts/Vazirmatn-Regular.ttf',
      'assets/fonts/Vazirmatn-Bold.ttf',
    ]);
    await loadFont('MaterialIcons', [
      '$flutter/bin/cache/artifacts/material_fonts/MaterialIcons-Regular.otf',
    ]);
  });

  testWidgets('sample screens', (tester) async {
    tester.view.devicePixelRatio = 3;
    tester.view.physicalSize = const Size(1080, 2160);
    addTearDown(tester.view.reset);
    final (pack, art) = (await tester.runAsync(
      () => loadSamplePack(rootBundle),
    ))!;
    Future<void> shot(String name) => expectLater(
      find.byType(MaterialApp),
      matchesGoldenFile('../build/screenshots/$name.png'),
    );
    await tester.pumpWidget(
      YeLahzeApp(
        pack: pack,
        chapterNames: chapterNames,
        spriteBuilder: artBuilder(art),
      ),
    );
    await tester.pumpAndSettle();
    await shot('home');
    for (final s in pack.stages) {
      var world = s.initialWorld;
      for (final end in [false, true]) {
        if (end) {
          for (final id in s.solution) {
            world = perform(s, world, s.actions.firstWhere((a) => a.id == id));
          }
        }
        await tester.pumpWidget(
          MaterialApp(
            key: UniqueKey(),
            debugShowCheckedModeBanner: false,
            theme: buildTheme(),
            builder: (context, child) => Directionality(
              textDirection: TextDirection.rtl,
              child: child!,
            ),
            home: GameScreen(
              stage: s,
              progress: Progress(),
              initialWorld: world,
              spriteBuilder: artBuilder(art),
            ),
          ),
        );
        await settle(tester);
        await shot('${s.id}-${end ? 'won' : 'start'}');
      }
    }
  });
}
