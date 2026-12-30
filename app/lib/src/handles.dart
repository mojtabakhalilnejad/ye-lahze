import 'dart:math' as math;
import 'dart:ui' show Offset, Rect, Size;

import 'package:stage_contract/stage_contract.dart';

import 'gestures.dart';

Rect pixelRect(RelRect r, Size scene) => Rect.fromLTWH(
  r.x * scene.width,
  r.y * scene.height,
  r.w * scene.width,
  r.h * scene.height,
);

/// Handles for every available rotate and scale action. Each one sits on a
/// corner of its object, preferring a corner that covers no other object and
/// no earlier handle, so that it does not steal their touches.
List<Handle> placeHandles(Stage s, World w, Size scene) {
  final handles = <Handle>[];
  for (final a in availableActions(s, w)) {
    if (a.gesture != GestureType.rotate && a.gesture != GestureType.scale) {
      continue;
    }
    final rect = pixelRect(stateOf(s, w, a.object).rect, scene);
    const r = Handle.radius;
    final others = [
      for (final id in s.objects.keys)
        if (id != a.object && !stateOf(s, w, id).hidden)
          pixelRect(stateOf(s, w, id).rect, scene),
    ];
    Offset clamp(Offset c) => Offset(
      c.dx.clamp(r, math.max(r, scene.width - r)),
      c.dy.clamp(r, math.max(r, scene.height - r)),
    );
    final corners = [
      rect.bottomLeft,
      rect.bottomRight,
      rect.topLeft,
      rect.topRight,
    ].map(clamp).toList();
    bool free(Offset c) {
      final box = Rect.fromCircle(center: c, radius: r);
      return others.every((o) => !o.overlaps(box)) &&
          handles.every((h) => (h.centre - c).distance >= 2 * r);
    }

    handles.add(
      Handle(
        object: a.object,
        gesture: a.gesture,
        centre: corners.firstWhere(free, orElse: () => corners.first),
        pivot: rect.center,
      ),
    );
  }
  return handles;
}
