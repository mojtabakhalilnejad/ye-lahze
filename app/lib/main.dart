import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import 'src/home_screen.dart';
import 'src/pack.dart';
import 'src/progress.dart';
import 'src/theme.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  LicenseRegistry.addLicense(() async* {
    yield LicenseEntryWithLineBreaks([
      'Vazirmatn',
    ], await rootBundle.loadString('assets/fonts/OFL.txt'));
  });
  runApp(YeLahzeApp(pack: await loadDemoPack(rootBundle)));
}

class YeLahzeApp extends StatefulWidget {
  const YeLahzeApp({super.key, required this.pack});
  final Pack pack;

  @override
  State<YeLahzeApp> createState() => _YeLahzeAppState();
}

class _YeLahzeAppState extends State<YeLahzeApp> {
  final _progress = Progress();

  @override
  void dispose() {
    _progress.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'یه لحظه!',
    debugShowCheckedModeBanner: false,
    theme: buildTheme(),
    builder: (context, child) =>
        Directionality(textDirection: TextDirection.rtl, child: child!),
    home: HomeScreen(pack: widget.pack, progress: _progress),
  );
}
