import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../core/theme/tokens.dart';
import '../features/auth/application/sessao_controller.dart';

/// Moldura das telas principais: cabeçalho "Grimório 5e" + barra de navegação inferior
/// (Personagens | Dados | Mesas), como no design. Cada aba mantém seu próprio estado.
class ShellPage extends ConsumerWidget {
  const ShellPage({super.key, required this.navegacao});

  final StatefulNavigationShell navegacao;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final usuario = ref.watch(sessaoProvider).value;
    return Scaffold(
      appBar: AppBar(
        // Flexible + ellipsis: em telas estreitas (ou com fonte grande) o título encolhe
        // em vez de estourar o espaço dividido com o selo de perfil e o botão de sair
        title: const Row(
          spacing: Espaco.gutterSm,
          children: [
            Icon(Icons.auto_stories, color: Cores.secondary),
            Flexible(child: Text('Grimório 5e', overflow: TextOverflow.ellipsis)),
          ],
        ),
        actions: [
          if (usuario != null)
            Padding(
              padding: const EdgeInsets.only(right: Espaco.gutterXs),
              child: Chip(
                label: Text(usuario.papel.rotulo),
                backgroundColor: Cores.surfaceContainer,
                side: const BorderSide(color: Cores.outlineVariant),
              ),
            ),
          IconButton(
            tooltip: 'Sair',
            icon: const Icon(Icons.logout),
            onPressed: () => ref.read(sessaoProvider.notifier).sair(),
          ),
        ],
      ),
      body: navegacao,
      bottomNavigationBar: NavigationBar(
        selectedIndex: navegacao.currentIndex,
        onDestinationSelected: (i) => navegacao.goBranch(i, initialLocation: i == navegacao.currentIndex),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.groups_outlined), label: 'Personagens'),
          NavigationDestination(icon: Icon(Icons.casino_outlined), label: 'Dados'),
          NavigationDestination(icon: Icon(Icons.castle_outlined), label: 'Mesas'),
        ],
      ),
    );
  }
}

/// Telas ainda não implementadas no app (a API já oferece os dados).
class EmConstrucaoPage extends StatelessWidget {
  const EmConstrucaoPage({super.key, required this.titulo});

  final String titulo;

  @override
  Widget build(BuildContext context) => Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          spacing: Espaco.gutterMd,
          children: [
            const Icon(Icons.construction_outlined, size: 48, color: Cores.onSurfaceVariant),
            Text(titulo, style: Theme.of(context).textTheme.titleLarge),
            Text('Em breve no app', style: Theme.of(context).textTheme.bodyMedium),
          ],
        ),
      );
}
