import 'dart:collection';

import 'model.dart';

class SolveResult {
  const SolveResult({
    required this.shortest,
    required this.deadEnd,
    required this.reachable,
    required this.usedActions,
    required this.exhausted,
  });

  /// Shortest winning list of action ids, or null when unsolvable.
  final List<String>? shortest;

  /// Path to a reachable world from which winning is impossible, if any.
  final List<String>? deadEnd;
  final int reachable;

  /// Actions enabled in at least one reachable, unfinished world.
  final Set<String> usedActions;

  /// False when [limit] stopped the search, so the result proves nothing.
  final bool exhausted;
}

/// Breadth-first search of every reachable world. Winning worlds end play.
SolveResult solve(Stage stage, {int limit = 20000}) {
  final names = stage.objects.keys.toList()..sort();
  String key(World w) => names.map((n) => w[n]).join('|');

  final start = stage.initialWorld;
  final paths = <String, List<String>>{key(start): const []};
  final parents = <String, Set<String>>{};
  final wins = <String>[];
  final used = <String>{};
  final queue = Queue<World>()..add(start);
  var exhausted = true;

  while (queue.isNotEmpty) {
    final w = queue.removeFirst();
    final k = key(w);
    if (stage.win.eval(w)) {
      wins.add(k);
      continue;
    }
    for (final a in stage.actions) {
      if (!a.enabled(w)) continue;
      used.add(a.id);
      final next = a.apply(w);
      final nk = key(next);
      (parents[nk] ??= {}).add(k);
      if (paths.containsKey(nk)) continue;
      if (paths.length >= limit) {
        exhausted = false;
        continue;
      }
      paths[nk] = [...paths[k]!, a.id];
      queue.add(next);
    }
  }

  // Walk backwards from the wins; anything not reached is a dead end.
  final canWin = wins.toSet();
  final back = Queue<String>()..addAll(wins);
  while (back.isNotEmpty) {
    for (final p in parents[back.removeFirst()] ?? const <String>{}) {
      if (canWin.add(p)) back.add(p);
    }
  }
  final stuck = paths.keys.where((k) => !canWin.contains(k));

  return SolveResult(
    shortest: wins.isEmpty ? null : paths[wins.first],
    deadEnd: stuck.isEmpty ? null : paths[stuck.first],
    reachable: paths.length,
    usedActions: used,
    exhausted: exhausted,
  );
}
