import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/theme/tokens.dart';
import '../../../core/widgets/barra_pv.dart';
import '../../../core/widgets/estado_assincrono.dart';
import '../application/personagens_providers.dart';
import '../models/personagem_resumo.dart';

/// Tela 2 do design: lista de personagens do usuário.
class MeusPersonagensPage extends ConsumerWidget {
  const MeusPersonagensPage({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final personagens = ref.watch(meusPersonagensProvider);
    final textos = Theme.of(context).textTheme;

    return EstadoAssincrono(
      valor: personagens,
      aoTentarDeNovo: () => ref.invalidate(meusPersonagensProvider),
      dados: (lista) => RefreshIndicator(
        onRefresh: () => ref.refresh(meusPersonagensProvider.future),
        child: ListView(
          padding: const EdgeInsets.all(Espaco.pageMargin),
          children: [
            Row(
              children: [
                Expanded(child: Text('Meus personagens', style: textos.headlineLarge)),
                Text(
                  lista.length == 1 ? '1 herói' : '${lista.length} heróis',
                  style: Tipografia.numero(15, cor: Cores.secondary),
                ),
              ],
            ),
            const SizedBox(height: Espaco.gutterLg),
            if (lista.isEmpty)
              const _ListaVazia()
            else
              for (final p in lista) ...[
                _CardPersonagem(personagem: p, aoTocar: () => context.push('/personagens/${p.id}')),
                const SizedBox(height: Espaco.gutterMd),
              ],
          ],
        ),
      ),
    );
  }
}

class _CardPersonagem extends StatelessWidget {
  const _CardPersonagem({required this.personagem, required this.aoTocar});

  final PersonagemResumo personagem;
  final VoidCallback aoTocar;

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    final p = personagem;
    return Card(
      clipBehavior: Clip.antiAlias,
      child: InkWell(
        onTap: aoTocar,
        child: Padding(
          padding: const EdgeInsets.all(Espaco.gutterLg),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            spacing: Espaco.gutterMd,
            children: [
              Row(
                spacing: Espaco.gutterMd,
                children: [
                  _Iniciais(nome: p.nome),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          spacing: Espaco.gutterSm,
                          children: [
                            Flexible(child: Text(p.nome, style: textos.titleLarge, overflow: TextOverflow.ellipsis)),
                            _Selo('Nv. ${p.nivel}'),
                          ],
                        ),
                        Text('${p.racaNome} · ${p.classeNome}',
                            style: textos.bodyMedium?.copyWith(color: Cores.onSurfaceVariant)),
                      ],
                    ),
                  ),
                ],
              ),
              Row(
                children: [
                  Expanded(
                    child: Text('Pontos de Vida', style: textos.labelSmall?.copyWith(color: Cores.onSurfaceVariant)),
                  ),
                  Text('${p.pvAtual} / ${p.pvMax} PV', style: Tipografia.numero(15)),
                ],
              ),
              BarraPv(fracao: p.pvMax == 0 ? 0 : (p.pvAtual / p.pvMax).clamp(0, 1)),
            ],
          ),
        ),
      ),
    );
  }
}

/// Substitui o retrato do design enquanto a API não guarda imagens.
class _Iniciais extends StatelessWidget {
  const _Iniciais({required this.nome});

  final String nome;

  @override
  Widget build(BuildContext context) {
    final iniciais = nome.trim().split(RegExp(r'\s+')).take(2).map((p) => p[0].toUpperCase()).join();
    return Container(
      width: 56,
      height: 56,
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: Cores.primaryContainer,
        borderRadius: BorderRadius.circular(Raio.md),
        border: Border.all(color: Cores.secondary.withValues(alpha: 0.5)),
      ),
      child: Text(iniciais, style: Theme.of(context).textTheme.titleLarge?.copyWith(color: Cores.onPrimaryContainer)),
    );
  }
}

class _Selo extends StatelessWidget {
  const _Selo(this.texto);

  final String texto;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: Espaco.gutterSm, vertical: 2),
        decoration: BoxDecoration(color: Cores.secondaryContainer, borderRadius: BorderRadius.circular(999)),
        child: Text(texto,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(color: Cores.onSecondaryContainer)),
      );
}

class _ListaVazia extends StatelessWidget {
  const _ListaVazia();

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: Espaco.section),
        child: Column(
          spacing: Espaco.gutterMd,
          children: [
            const Icon(Icons.person_add_alt_1_outlined, size: 48, color: Cores.onSurfaceVariant),
            Text('Nenhum personagem ainda.', style: Theme.of(context).textTheme.titleMedium),
            Text(
              'A criação de personagens chega na próxima versão do app.',
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(color: Cores.onSurfaceVariant),
            ),
          ],
        ),
      );
}
