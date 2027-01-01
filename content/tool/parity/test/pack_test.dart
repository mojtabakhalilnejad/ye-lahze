/// Run from content/tool/parity: `dart pub get && dart test`.
library;

import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:stage_contract/stage_contract.dart';
import 'package:test/test.dart';

const pack = '../../pack';

void main() {
  final files = Directory('$pack/stages').listSync().whereType<File>().toList()
    ..sort((a, b) => a.path.compareTo(b.path));
  final stages = [for (final f in files) loadStage(f.readAsBytesSync())];

  test('the pack holds all 30 stages', () => expect(stages, hasLength(30)));

  test('every ready sprite matches the hash in the manifest', () {
    final bytes = File('$pack/sprites.json').readAsBytesSync();
    loadManifest(bytes);
    final manifest = decodeStrict(bytes) as Map<String, Object?>;
    for (final e in manifest.entries) {
      final entry = e.value as Map<String, Object?>;
      if (entry['status'] != 'ready') continue;
      final file = File('$pack/${entry['path']}');
      expect(file.existsSync(), isTrue, reason: e.key);
      expect(
        sha256.convert(file.readAsBytesSync()).toString(),
        entry['sha256'],
        reason: e.key,
      );
    }
  });

  for (final s in stages) {
    test('${s.id}: touch and the action list allow the same moves', () {
      const n = 20;
      final grid = [
        for (var i = 0; i < n; i++)
          for (var j = 0; j < n; j++) ((i + 0.5) / n, (j + 0.5) / n),
      ];
      final open = solve(s).openWorlds;
      expect(open, isNotEmpty);
      for (final w in open) {
        final available = availableActions(s, w);
        final listed = available.map((a) => a.id).toSet();
        final handles = handlesIn(s, w);
        expect(handles.where((h) => h.rect == null), isEmpty);
        // List -> touch: the promised touch point performs that action.
        for (final a in available) {
          final t = a.target;
          // A turn or a resize starts on the handle, so only taps and drags
          // need free room beside it (the same rule as the validator).
          final onBody =
              a.gesture == GestureType.tap || a.gesture == GestureType.drag;
          final from = touchPoint(
            s,
            w,
            a.object,
            handles: onBody ? handles : const [],
          );
          expect(from, isNotNull, reason: a.id);
          final drop = t == null
              ? null
              : touchPoint(s, w, t, dragging: a.object);
          final hit = resolveTouch(s, w, a.gesture, from!, drop: drop);
          expect(hit?.id, a.id);
        }
        // Touch -> list: no point performs anything else.
        final touched = <String>{
          for (final g in GestureType.values)
            for (final p in grid)
              if (g == GestureType.drag)
                for (final q in grid) ?resolveTouch(s, w, g, p, drop: q)?.id
              else
                ?resolveTouch(s, w, g, p)?.id,
        };
        expect(touched, listed);
      }
    });
  }
}
