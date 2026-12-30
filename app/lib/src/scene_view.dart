import 'package:material_ui/material_ui.dart';
import 'package:stage_contract/stage_contract.dart';

import 'gestures.dart';
import 'handles.dart';
import 'sprites.dart';
import 'theme.dart';

/// Draws one world and reports the action a touch resolves to.
///
/// Which action a touch means is decided only by `resolveTouch`. Scene
/// coordinates are measured from the top left and never mirror with RTL.
class SceneView extends StatefulWidget {
  const SceneView({
    super.key,
    required this.stage,
    required this.world,
    required this.onAction,
  });
  final Stage stage;
  final World world;
  final ValueChanged<StageAction> onAction;

  @override
  State<SceneView> createState() => _SceneViewState();
}

class _SceneViewState extends State<SceneView> {
  final _gestures = GestureInterpreter();
  String? _dragged;
  Offset _dragBy = Offset.zero;

  @override
  void didUpdateWidget(SceneView old) {
    super.didUpdateWidget(old);
    // A finger still down must not act on a world it did not see.
    if (old.stage != widget.stage || old.world != widget.world) {
      _gestures.reset();
      _dragged = null;
    }
  }

  (double, double) _relative(Offset p, Size size) =>
      (p.dx / size.width, p.dy / size.height);

  void _finish(Gesture g, Size size) {
    final s = widget.stage, w = widget.world;
    var at = _relative(g.at, size);
    if (g.object case final id?) {
      final visible = touchPoint(s, w, id);
      if (visible == null) return;
      at = visible;
    }
    final drop = g.drop;
    final action = resolveTouch(
      s,
      w,
      g.type,
      at,
      drop: drop == null ? null : _relative(drop, size),
    );
    if (action != null) widget.onAction(action);
  }

  void _trackDrag(Size size) {
    final drag = _gestures.dragging;
    setState(() {
      if (drag == null) {
        _dragged = null;
        return;
      }
      final (x, y) = _relative(drag.$1, size);
      _dragged = objectAt(widget.stage, widget.world, x, y);
      _dragBy = drag.$2 - drag.$1;
    });
  }

  @override
  Widget build(BuildContext context) {
    final s = widget.stage, w = widget.world;
    return LayoutBuilder(
      builder: (context, constraints) {
        final size = constraints.biggest;
        final handles = placeHandles(s, w, size);
        final visible = [
          for (final o in s.objects.values)
            if (!stateOf(s, w, o.id).hidden) o,
        ]..sort((a, b) => a.layer.compareTo(b.layer));
        // The dragged object is painted over the others while it moves.
        final dragged = visible.where((o) => o.id == _dragged).firstOrNull;
        if (dragged != null) {
          visible
            ..remove(dragged)
            ..add(dragged);
        }
        return Listener(
          behavior: HitTestBehavior.opaque,
          onPointerDown: (e) {
            final p = e.localPosition;
            _gestures.down(
              e.pointer,
              p,
              handle: handles
                  .where((h) => (h.centre - p).distance <= Handle.radius)
                  .firstOrNull,
            );
          },
          onPointerMove: (e) {
            _gestures.move(e.pointer, e.localPosition);
            _trackDrag(size);
          },
          onPointerUp: (e) {
            final g = _gestures.up(e.pointer, e.localPosition);
            setState(() => _dragged = null);
            if (g != null) _finish(g, size);
          },
          onPointerCancel: (e) {
            _gestures.cancel(e.pointer);
            setState(() => _dragged = null);
          },
          child: Stack(
            clipBehavior: Clip.none,
            children: [
              for (final o in visible) _object(o, size),
              for (final h in handles)
                Positioned.fromRect(
                  key: ValueKey('handle-${h.object}-${h.gesture.name}'),
                  rect: Rect.fromCircle(center: h.centre, radius: 18),
                  // The action list is the screen reader's route.
                  child: ExcludeSemantics(child: _HandleIcon(h.gesture)),
                ),
            ],
          ),
        );
      },
    );
  }

  Widget _object(SceneObject o, Size size) {
    final s = widget.stage, w = widget.world;
    final state = stateOf(s, w, o.id);
    var rect = pixelRect(state.rect, size);
    if (o.id == _dragged) rect = rect.shift(_dragBy);
    final (cx, cy) = touchPoint(s, w, o.id) ?? (0.0, 0.0);
    final tap = resolveTouch(s, w, GestureType.tap, (cx, cy));
    return Positioned.fromRect(
      key: ValueKey('object-${o.id}'),
      rect: rect,
      child: Semantics(
        container: true,
        label: state.label,
        onTap: tap?.object == o.id ? () => widget.onAction(tap!) : null,
        child: ExcludeSemantics(
          child: o.role == ObjectRole.prompt
              ? DecoratedBox(
                  decoration: BoxDecoration(
                    color: card,
                    border: const Border.fromBorderSide(inkBorder),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Padding(
                    padding: const EdgeInsets.all(6),
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text(
                        s.prompt,
                        style: const TextStyle(
                          fontSize: 20,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ),
                  ),
                )
              : CustomPaint(painter: SpritePainter(state.sprite!)),
        ),
      ),
    );
  }
}

class _HandleIcon extends StatelessWidget {
  const _HandleIcon(this.gesture);
  final GestureType gesture;

  @override
  Widget build(BuildContext context) => DecoratedBox(
    decoration: const BoxDecoration(
      color: card,
      shape: BoxShape.circle,
      border: Border.fromBorderSide(inkBorder),
    ),
    child: Icon(
      gesture == GestureType.rotate ? Icons.rotate_right : Icons.open_in_full,
      size: 22,
      color: ink,
    ),
  );
}
