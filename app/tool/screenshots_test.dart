// Renders screens to PNG for review. Not part of the test suite:
//   flutter test --update-goldens tool/screenshots_test.dart
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:stage_contract/stage_contract.dart';

import '../test/support.dart';

Future<void> loadFont(String family, List<String> files) async {
  final loader = FontLoader(family);
  for (final f in files) {
    loader.addFont(
      Future.value(ByteData.sublistView(File(f).readAsBytesSync())),
    );
  }
  await loader.load();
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
  for (final stage in demoStages()) {
    testWidgets(stage.id, (tester) async {
      tester.view.devicePixelRatio = 2;
      tester.view.physicalSize = const Size(720, 1440);
      addTearDown(tester.view.reset);
      Future<void> shot(String name) => expectLater(
        find.byType(MaterialApp),
        matchesGoldenFile('../build/screenshots/${stage.id}-$name.png'),
      );
      await pumpGame(tester, stage);
      await shot('1-start');
      await tester.tap(find.text('کارها'));
      await tester.pumpAndSettle();
      await shot('2-actions');
      var world = stage.initialWorld;
      for (final id in stage.solution) {
        final next = perform(
          stage,
          world,
          stage.actions.firstWhere((a) => a.id == id),
        );
        if (isWon(stage, next)) break;
        world = next;
      }
      await pumpGame(tester, stage, world: world);
      await shot('3-before-win');
    });
  }
}
