import 'model.dart';
import 'solver.dart';

/// Smallest supported scene: 320dp wide, 4:5 box (320 x 400 dp).
const double referenceWidthDp = 320, referenceHeightDp = 400;
const double minTouchDp = 48;

/// Semantic checks for one parsed stage. An empty list means valid.
List<String> validateStage(Stage s, {Set<String>? knownSprites}) {
  final errors = <String>[];

  bool stateExists(String object, String state) =>
      s.objects[object]?.states.containsKey(state) ?? false;

  if (s.order < 1) errors.add('order must be 1 or more');
  if (s.hints.length != 2) errors.add('exactly two hints are required');

  for (final o in s.objects.values) {
    if (!o.states.containsKey(o.initial)) {
      errors.add('object ${o.id}: unknown initial state "${o.initial}"');
    }
    for (final MapEntry(key: name, value: st) in o.states.entries) {
      final sprite = st.sprite;
      if (sprite != null &&
          knownSprites != null &&
          !knownSprites.contains(sprite)) {
        errors.add('object ${o.id}.$name: sprite "$sprite" not in manifest');
      }
    }
  }

  void checkCondition(Condition c, String where) {
    for (final leaf in c.leaves) {
      if (!stateExists(leaf.object, leaf.state)) {
        errors.add('$where: unknown state ${leaf.object}.${leaf.state}');
      }
    }
  }

  checkCondition(s.win, 'win');
  for (final a in s.actions) {
    for (final id in [a.object, ?a.target]) {
      if (!s.objects.containsKey(id)) {
        errors.add('action ${a.id}: unknown object "$id"');
      }
    }
    if (a.target == a.object) errors.add('action ${a.id}: target is itself');
    if (a.when case final guard?) checkCondition(guard, 'action ${a.id}');
    for (final e in a.set.entries) {
      if (!stateExists(e.key, e.value)) {
        errors.add('action ${a.id}: unknown state ${e.key}.${e.value}');
      }
    }
    if (a.set.isEmpty && a.feedback == null) {
      errors.add('action ${a.id}: does nothing and says nothing');
    }
  }
  // Later checks assume every reference resolves.
  if (errors.isNotEmpty) return errors;

  errors.addAll(_touchErrors(s));

  if (s.win.eval(s.initialWorld)) {
    errors.add('stage is already won at the start');
    return errors;
  }

  final r = solve(s);
  if (!r.exhausted) {
    errors.add('state space is too large to verify (${r.reachable}+)');
    return errors;
  }
  if (r.shortest == null) {
    errors.add('unsolvable: no sequence of actions reaches the goal');
  } else if (r.deadEnd case final path?) {
    errors.add('dead end after: ${path.join(' > ')}');
  }
  for (final a in s.actions) {
    if (!r.usedActions.contains(a.id)) {
      errors.add('action ${a.id}: can never be performed');
    }
  }
  if (_replay(s) case final problem?) errors.add('solution: $problem');
  return errors;
}

/// Checks for a whole pack: unique ids and unique order inside a chapter.
List<String> validatePack(Iterable<Stage> stages) {
  final errors = <String>[];
  final ids = <String>{};
  final slots = <(Chapter, int)>{};
  for (final s in stages) {
    if (!ids.add(s.id)) errors.add('duplicate stage id "${s.id}"');
    if (!slots.add((s.chapter, s.order))) {
      errors.add('duplicate order ${s.order} in chapter ${s.chapter.name}');
    }
  }
  return errors;
}

List<String> _touchErrors(Stage s) {
  final errors = <String>{};
  final touchable = {
    for (final a in s.actions) ...[a.object, ?a.target],
  };
  for (final id in touchable) {
    for (final MapEntry(key: name, value: st)
        in s.objects[id]!.states.entries) {
      if (st.hidden) continue;
      if (st.rect.w * referenceWidthDp < minTouchDp ||
          st.rect.h * referenceHeightDp < minTouchDp) {
        errors.add('object $id.$name: smaller than ${minTouchDp.toInt()}dp');
      }
    }
  }
  // Same-layer overlap makes the touch ambiguous at the start.
  final list = touchable.toList()..sort();
  for (var i = 0; i < list.length; i++) {
    for (var j = i + 1; j < list.length; j++) {
      final a = s.objects[list[i]]!, b = s.objects[list[j]]!;
      final sa = a.states[a.initial]!, sb = b.states[b.initial]!;
      if (a.layer == b.layer &&
          !sa.hidden &&
          !sb.hidden &&
          sa.rect.overlaps(sb.rect)) {
        errors.add('objects ${a.id} and ${b.id} overlap on layer ${a.layer}');
      }
    }
  }
  return errors.toList();
}

String? _replay(Stage s) {
  var world = s.initialWorld;
  for (final id in s.solution) {
    if (s.win.eval(world)) return 'continues after the goal at "$id"';
    final a = s.actions.where((a) => a.id == id).firstOrNull;
    if (a == null) return 'unknown action "$id"';
    if (!a.enabled(world)) return 'action "$id" is not available at that point';
    world = a.apply(world);
  }
  return s.win.eval(world) ? null : 'does not reach the goal';
}
