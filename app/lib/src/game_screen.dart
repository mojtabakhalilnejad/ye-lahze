import 'dart:math' as math;

import 'package:material_ui/material_ui.dart';
import 'package:stage_contract/stage_contract.dart';

import 'progress.dart';
import 'scene_view.dart';
import 'theme.dart';

/// How the game screen was left.
enum GameExit { back, next }

class GameScreen extends StatefulWidget {
  const GameScreen({
    super.key,
    required this.stage,
    required this.progress,
    this.hasNext = false,
    this.initialWorld,
  });
  final Stage stage;
  final Progress progress;
  final bool hasNext;

  /// Lets tests start from any reachable world.
  final World? initialWorld;

  @override
  State<GameScreen> createState() => GameScreenState();
}

class GameScreenState extends State<GameScreen> {
  late World world = widget.initialWorld ?? widget.stage.initialWorld;
  String? _feedback;
  int? _stars;

  Stage get _stage => widget.stage;

  /// The one path for scene touches, screen reader and action list alike.
  void _act(StageAction action) {
    if (!isAvailable(_stage, world, action)) return;
    setState(() {
      world = perform(_stage, world, action);
      _feedback = action.feedback;
      if (isWon(_stage, world)) _stars = widget.progress.solve(_stage.id);
    });
  }

  void _reset() => setState(() {
    world = _stage.initialWorld;
    _feedback = null;
    _stars = null;
  });

  Future<void> _showActions() async {
    final chosen = await showModalBottomSheet<StageAction>(
      context: context,
      isScrollControlled: true,
      builder: (context) => SafeArea(
        child: ListView(
          shrinkWrap: true,
          padding: const EdgeInsets.all(12),
          children: [
            const Text('کارها', style: TextStyle(fontWeight: FontWeight.w700)),
            for (final a in availableActions(_stage, world))
              ListTile(
                key: ValueKey('action-${a.id}'),
                title: Text(a.label),
                onTap: () => Navigator.pop(context, a),
              ),
          ],
        ),
      ),
    );
    if (chosen != null && mounted) _act(chosen);
  }

  Future<void> _showHints() async {
    var level = math.max(1, widget.progress.hintsOf(_stage.id));
    widget.progress.seeHint(_stage.id, level);
    await showDialog<void>(
      context: context,
      builder: (context) => StatefulBuilder(
        builder: (context, setDialog) => AlertDialog(
          scrollable: true,
          title: Text('راهنمای ${_digits(level)}'),
          content: Text(_stage.hints[level - 1]),
          actions: [
            if (level < _stage.hints.length)
              TextButton(
                onPressed: () => setDialog(() {
                  level++;
                  widget.progress.seeHint(_stage.id, level);
                }),
                child: const Text('راهنمای بعدی'),
              ),
            TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text('باشه'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final won = _stars != null;
    final promptInScene = _stage.objects.values.any(
      (o) => o.role == ObjectRole.prompt,
    );
    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, box) {
            // The scene keeps its 4:5 box first; text scrolls in what is left.
            // Contract touch sizes assume at least 320 x 400 here.
            const chrome = 56 + 56 + 56;
            final height = math.min(
              box.maxWidth * 1.25,
              math.max(0.0, box.maxHeight - chrome),
            );
            return Column(
              children: [
                SizedBox(height: 56, child: _header()),
                Expanded(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.symmetric(horizontal: 12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.stretch,
                      children: [
                        if (_feedback case final text?)
                          Semantics(
                            liveRegion: true,
                            child: _Card(text, key: const Key('feedback')),
                          ),
                        if (won) ...[
                          _Card(
                            '${'★' * _stars!}${'☆' * (3 - _stars!)}',
                            key: const Key('stars'),
                          ),
                          _Card(_stage.joke),
                          _Card('چرا این بود؟ ${_stage.why}'),
                        ] else if (!promptInScene)
                          _Card(_stage.prompt),
                      ],
                    ),
                  ),
                ),
                Center(
                  child: SizedBox(
                    width: height * 0.8,
                    height: height,
                    child: SceneView(
                      key: const Key('scene'),
                      stage: _stage,
                      world: world,
                      onAction: _act,
                    ),
                  ),
                ),
                SizedBox(height: 56, child: won ? _resultBar() : _playBar()),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _header() => Row(
    children: [
      IconButton(
        tooltip: 'بازگشت',
        onPressed: () => Navigator.pop(context, GameExit.back),
        icon: const Icon(Icons.arrow_back),
      ),
      Expanded(
        child: FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(
            _stage.title,
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700),
          ),
        ),
      ),
      IconButton(
        tooltip: 'بازنشانی',
        onPressed: _reset,
        icon: const Icon(Icons.refresh),
      ),
    ],
  );

  Widget _playBar() => _bar([
    FilledButton(onPressed: _showHints, child: const Text('راهنما')),
    OutlinedButton(onPressed: _showActions, child: const Text('کارها')),
    OutlinedButton(
      onPressed: () {
        widget.progress.skip(_stage.id);
        Navigator.pop(context, GameExit.back);
      },
      child: const Text('رد کردن'),
    ),
  ]);

  Widget _resultBar() => _bar([
    if (widget.hasNext)
      FilledButton(
        onPressed: () => Navigator.pop(context, GameExit.next),
        child: const Text('مرحلهٔ بعد'),
      ),
    OutlinedButton(
      onPressed: () => Navigator.pop(context, GameExit.back),
      child: const Text('مراحل'),
    ),
  ]);

  /// Scales down instead of clipping at large text sizes.
  Widget _bar(List<Widget> buttons) => Center(
    child: FittedBox(
      fit: BoxFit.scaleDown,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 8),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          spacing: 12,
          children: buttons,
        ),
      ),
    ),
  );
}

class _Card extends StatelessWidget {
  const _Card(this.text, {super.key});
  final String text;

  @override
  Widget build(BuildContext context) => Container(
    margin: const EdgeInsets.symmetric(vertical: 4),
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      color: card,
      border: const Border.fromBorderSide(inkBorder),
      borderRadius: BorderRadius.circular(16),
    ),
    child: Text(
      text,
      textAlign: TextAlign.center,
      style: const TextStyle(fontSize: 17),
    ),
  );
}

String _digits(int n) =>
    String.fromCharCodes('$n'.codeUnits.map((c) => c - 0x30 + 0x6F0));
