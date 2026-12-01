import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'app/router.dart';
import 'core/theme/app_theme.dart';

void main() {
  // ProviderScope guarda o estado de todos os providers do Riverpod
  runApp(const ProviderScope(child: GrimorioApp()));
}

class GrimorioApp extends ConsumerWidget {
  const GrimorioApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) => MaterialApp.router(
        title: 'Grimório 5e',
        debugShowCheckedModeBanner: false,
        theme: AppTheme.escuro(),
        routerConfig: ref.watch(routerProvider),
      );
}
