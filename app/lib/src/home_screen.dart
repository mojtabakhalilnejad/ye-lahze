import 'package:material_ui/material_ui.dart';

import 'game_screen.dart';
import 'pack.dart';
import 'progress.dart';
import 'theme.dart';

/// Display names for the demo pack. Unknown chapter ids are shown as they are.
const _chapterNames = {'demo': 'نمونه'};

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key, required this.pack, required this.progress});
  final Pack pack;
  final Progress progress;

  Future<void> _play(BuildContext context, int index) async {
    var i = index;
    while (true) {
      final exit = await Navigator.push<GameExit>(
        context,
        MaterialPageRoute(
          builder: (_) => GameScreen(
            stage: pack.stages[i],
            progress: progress,
            hasNext: i + 1 < pack.stages.length,
          ),
        ),
      );
      if (exit != GameExit.next || !context.mounted) return;
      i++;
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      child: ListenableBuilder(
        listenable: progress,
        builder: (context, _) => ListView(
          padding: const EdgeInsets.all(16),
          children: [
            const Text(
              'یه لحظه!',
              textAlign: TextAlign.center,
              style: TextStyle(fontSize: 32, fontWeight: FontWeight.w700),
            ),
            for (final chapter in pack.info.chapters) ...[
              Padding(
                padding: const EdgeInsets.only(top: 16, bottom: 8),
                child: Text(_chapterNames[chapter] ?? chapter),
              ),
              for (final (i, s) in pack.stages.indexed)
                if (s.chapter == chapter)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: ListTile(
                      key: ValueKey('stage-${s.id}'),
                      tileColor: card,
                      shape: RoundedRectangleBorder(
                        side: inkBorder,
                        borderRadius: BorderRadius.circular(16),
                      ),
                      title: Text(s.title),
                      subtitle: Text(switch (progress.starsOf(s.id)) {
                        final n? => '★' * n + '☆' * (3 - n),
                        null =>
                          progress.isSkipped(s.id)
                              ? 'بعداً برمی‌گردم'
                              : 'حل‌نشده',
                      }),
                      onTap: () => _play(context, i),
                    ),
                  ),
            ],
          ],
        ),
      ),
    ),
  );
}
