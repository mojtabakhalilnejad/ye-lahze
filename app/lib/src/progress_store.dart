/// The progress file in the app's private directory. Nothing leaves the phone.
library;

import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';

/// Version of the saved layout. A file with any other version is not read.
const saveVersion = 1;

const _maxBytes = 64 * 1024;

class SaveData {
  SaveData({
    Map<String, int>? stars,
    Map<String, int>? hints,
    Set<String>? skipped,
  }) : stars = stars ?? {},
       hints = hints ?? {},
       skipped = skipped ?? {};

  /// Keyed by stage id. Ids the current pack does not have are kept.
  final Map<String, int> stars, hints;
  final Set<String> skipped;

  String encode() => jsonEncode({
    'version': saveVersion,
    'stars': stars,
    'hints': hints,
    'skipped': skipped.toList(),
  });

  /// Null for anything that is not exactly a version 1 save.
  static SaveData? decode(String text) {
    final Object? json;
    try {
      json = jsonDecode(text);
    } on FormatException {
      return null;
    }
    if (json case {
      'version': saveVersion,
      'stars': final Map<String, Object?> stars,
      'hints': final Map<String, Object?> hints,
      'skipped': final List<Object?> skipped,
    }) {
      bool within(Object? v, int max) => v is int && v >= 1 && v <= max;
      if (stars.values.every((v) => within(v, 3)) &&
          hints.values.every((v) => within(v, 2)) &&
          skipped.every((v) => v is String)) {
        return SaveData(
          stars: stars.cast<String, int>(),
          hints: hints.cast<String, int>(),
          skipped: skipped.cast<String>().toSet(),
        );
      }
    }
    return null;
  }
}

/// Writes a temporary file, keeps the last good file as a backup, then renames.
/// A damaged or unreadable save never stops the game.
class ProgressStore {
  ProgressStore(this.directory);
  final Directory directory;

  File get file => File('${directory.path}/progress.json');
  File get backup => File('${directory.path}/progress.json.bak');
  File get _temporary => File('${directory.path}/progress.json.tmp');

  SaveData load() => _read(file) ?? _read(backup) ?? SaveData();

  SaveData? _read(File f) {
    try {
      if (!f.existsSync() || f.lengthSync() > _maxBytes) return null;
      return SaveData.decode(f.readAsStringSync());
    } on FileSystemException {
      // Also what invalid UTF-8 throws.
      return null;
    }
  }

  /// False when the disk refused; the game keeps the progress in memory.
  bool save(SaveData data) {
    try {
      _temporary.writeAsStringSync(data.encode(), flush: true);
      // A damaged file must not replace a good backup.
      if (_read(file) != null) file.renameSync(backup.path);
      _temporary.renameSync(file.path);
      return true;
    } on FileSystemException {
      return false;
    }
  }
}

const _channel = MethodChannel('ir.yelahze/storage');

/// The store in Android's private files directory, or null where there is none.
Future<ProgressStore?> openProgressStore() async {
  try {
    final path = await _channel.invokeMethod<String>('filesDir');
    return path == null ? null : ProgressStore(Directory(path));
  } on PlatformException {
    return null;
  } on MissingPluginException {
    return null;
  }
}
