import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/theme/tokens.dart';
import '../../../core/widgets/estado_assincrono.dart';
import '../data/dados_repository.dart';

/// Tela 9 do design: rolador de dados com notação livre e atalhos de d4 a d100.
class RoladorPage extends ConsumerStatefulWidget {
  const RoladorPage({super.key});

  @override
  ConsumerState<RoladorPage> createState() => _RoladorPageState();
}

class _RoladorPageState extends ConsumerState<RoladorPage> {
  final _notacao = TextEditingController(text: '1d20');
  Rolagem? _resultado;
  bool _rolando = false;

  static const _dados = [4, 6, 8, 10, 12, 20, 100];

  @override
  void dispose() {
    _notacao.dispose();
    super.dispose();
  }

  Future<void> _rolar(String notacao) async {
    if (notacao.trim().isEmpty || _rolando) return;
    setState(() => _rolando = true);
    try {
      final r = await ref.read(dadosRepositoryProvider).rolar(notacao.trim());
      setState(() => _resultado = r);
    } catch (e) {
      if (mounted) mostrarErro(context, e);
    } finally {
      if (mounted) setState(() => _rolando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    return ListView(
      padding: const EdgeInsets.all(Espaco.pageMargin),
      children: [
        Text('Rolador de dados', style: textos.headlineLarge),
        const SizedBox(height: Espaco.gutterLg),
        _Resultado(rolagem: _resultado, rolando: _rolando),
        const SizedBox(height: Espaco.gutterLg),
        Text('Notação livre', style: textos.labelLarge),
        const SizedBox(height: Espaco.gutterXs),
        Row(
          spacing: Espaco.gutterSm,
          children: [
            Expanded(
              child: TextField(
                controller: _notacao,
                style: Tipografia.numero(15),
                decoration: const InputDecoration(hintText: 'Ex.: 2d6+3 ou 1d20+5'),
                onSubmitted: _rolar,
              ),
            ),
            FilledButton.icon(
              onPressed: () => _rolar(_notacao.text),
              icon: const Icon(Icons.casino_outlined),
              label: const Text('Rolar'),
            ),
          ],
        ),
        const SizedBox(height: Espaco.gutterXl),
        Text('Rolagem rápida', style: textos.titleLarge?.copyWith(color: Cores.secondary)),
        const SizedBox(height: Espaco.gutterSm),
        GridView.count(
          crossAxisCount: 3,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          mainAxisSpacing: Espaco.gutterMd,
          crossAxisSpacing: Espaco.gutterMd,
          childAspectRatio: 1.6,
          children: [
            for (final lados in _dados)
              OutlinedButton(
                onPressed: () => _rolar('1d$lados'),
                style: OutlinedButton.styleFrom(
                  backgroundColor: Cores.surfaceContainer,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(Raio.lg)),
                ),
                child: Text('d$lados', style: Tipografia.numero(22)),
              ),
          ],
        ),
      ],
    );
  }
}

class _Resultado extends StatelessWidget {
  const _Resultado({required this.rolagem, required this.rolando});

  final Rolagem? rolagem;
  final bool rolando;

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    final r = rolagem;
    return Container(
      padding: const EdgeInsets.all(Espaco.gutterXl),
      decoration: BoxDecoration(
        color: Cores.surfaceContainer,
        borderRadius: BorderRadius.circular(Raio.lg),
        border: Border.all(color: Cores.secondary.withValues(alpha: 0.5)),
      ),
      child: AnimatedSwitcher(
        duration: Duracao.entrada,
        child: rolando
            ? const SizedBox(height: 96, child: Center(child: CircularProgressIndicator()))
            : r == null
                ? SizedBox(
                    height: 96,
                    child: Center(
                      child: Text('Escolha um dado para rolar',
                          style: textos.bodyMedium?.copyWith(color: Cores.onSurfaceVariant)),
                    ),
                  )
                : Column(
                    key: ValueKey(r),
                    spacing: Espaco.gutterSm,
                    children: [
                      Text(r.notacao, style: textos.labelLarge?.copyWith(color: Cores.secondary)),
                      Text('${r.total}', style: Tipografia.numero(40), semanticsLabel: 'Total ${r.total}'),
                      Wrap(
                        alignment: WrapAlignment.center,
                        spacing: Espaco.gutterSm,
                        runSpacing: Espaco.gutterSm,
                        children: [
                          for (final valor in r.rolagens) _Dado(valor),
                          if (r.modificador != 0)
                            Text(r.modificador > 0 ? '+ ${r.modificador}' : '- ${-r.modificador}',
                                style: Tipografia.numero(15, cor: Cores.secondary)),
                        ],
                      ),
                    ],
                  ),
      ),
    );
  }
}

class _Dado extends StatelessWidget {
  const _Dado(this.valor);

  final int valor;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: Espaco.gutterMd, vertical: Espaco.gutterXs),
        decoration: BoxDecoration(
          color: Cores.primaryContainer,
          borderRadius: BorderRadius.circular(Raio.md),
          border: Border.all(color: Cores.secondary.withValues(alpha: 0.4)),
        ),
        child: Text('$valor', style: Tipografia.numero(15, cor: Cores.onPrimaryContainer)),
      );
}
