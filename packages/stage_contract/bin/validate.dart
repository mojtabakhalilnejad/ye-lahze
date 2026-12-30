import 'dart:convert';
import 'dart:io';

import 'package:stage_contract/stage_contract.dart';

/// Usage: dart run bin/validate.dart PACK_DIR
///
/// PACK_DIR holds `sprites.json` and `stages/*.json`. Exits 1 on any error.
void main(List<String> args) {
  if (args.length != 1) {
    stderr.writeln('usage: validate PACK_DIR');
    exit(64);
  }
  final dir = args.single;
  var failed = false;
  void report(String where, Object message) {
    failed = true;
    stderr.writeln('ERROR $where: $message');
  }

  Object? read(File f) => jsonDecode(f.readAsStringSync());

  final manifest = read(File('$dir/sprites.json'));
  if (manifest is! Map<String, Object?>) {
    stderr.writeln('ERROR sprites.json: must be an object');
    exit(1);
  }
  final files =
      Directory('$dir/stages')
          .listSync()
          .whereType<File>()
          .where((f) => f.path.endsWith('.json'))
          .toList()
        ..sort((a, b) => a.path.compareTo(b.path));
  if (files.isEmpty) report('stages', 'no stage files found');

  final stages = <Stage>[];
  for (final f in files) {
    final name = f.uri.pathSegments.last;
    try {
      final s = parseStage(read(f));
      stages.add(s);
      final errors = validateStage(s, knownSprites: manifest.keys.toSet());
      for (final e in errors) {
        report(name, e);
      }
      if (errors.isEmpty) {
        final r = solve(s);
        stdout.writeln(
          'OK $name: ${r.reachable} worlds, shortest ${r.shortest!.length}',
        );
      }
    } on FormatException catch (e) {
      report(name, 'invalid JSON: ${e.message}');
    } on ContractException catch (e) {
      report(name, e);
    }
  }
  for (final e in validatePack(stages)) {
    report('pack', e);
  }
  exit(failed ? 1 : 0);
}
