import 'package:material_ui/material_ui.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../core/theme/app_theme.dart';
import '../../../core/theme/tokens.dart';
import '../../../core/widgets/barra_pv.dart';
import '../../../core/widgets/estado_assincrono.dart';
import '../../../core/widgets/seletor_segmentado.dart';
import '../application/personagens_providers.dart';
import '../models/ficha.dart';

enum AbaFicha { geral, pericias, magias, mochila }

/// Telas 4 a 7 do design: a ficha, com abas.
class FichaPage extends ConsumerStatefulWidget {
  const FichaPage({super.key, required this.personagemId});

  final String personagemId;

  @override
  ConsumerState<FichaPage> createState() => _FichaPageState();
}

class _FichaPageState extends ConsumerState<FichaPage> {
  AbaFicha _aba = AbaFicha.geral;

  @override
  Widget build(BuildContext context) {
    final provider = fichaProvider(widget.personagemId);
    final ficha = ref.watch(provider);
    final textos = Theme.of(context).textTheme;

    return Scaffold(
      appBar: AppBar(
        titleSpacing: 0,
        title: switch (ficha) {
          AsyncValue(:final value?) => Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(value.nome, style: textos.titleMedium),
                Text('${value.classeNome} · Nível ${value.nivel}',
                    style: textos.labelSmall?.copyWith(color: Cores.secondary)),
              ],
            ),
          _ => const Text('Ficha'),
        },
      ),
      body: EstadoAssincrono(
        valor: ficha,
        aoTentarDeNovo: () => ref.invalidate(provider),
        dados: (f) => Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(Espaco.pageMargin, Espaco.gutterMd, Espaco.pageMargin, 0),
              child: SeletorSegmentado<AbaFicha>(
                opcoes: const {
                  AbaFicha.geral: 'Geral',
                  AbaFicha.pericias: 'Perícias',
                  AbaFicha.magias: 'Magias',
                  AbaFicha.mochila: 'Mochila',
                },
                selecionado: _aba,
                aoSelecionar: (a) => setState(() => _aba = a),
              ),
            ),
            Expanded(
              child: RefreshIndicator(
                onRefresh: () => ref.refresh(provider.future),
                child: ListView(
                  padding: const EdgeInsets.all(Espaco.pageMargin),
                  children: switch (_aba) {
                    AbaFicha.geral => _abaGeral(f),
                    AbaFicha.pericias => _abaPericias(f),
                    AbaFicha.magias || AbaFicha.mochila => const [_EmBreve()],
                  },
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ------------------------------------------------------------------ aba Geral

  List<Widget> _abaGeral(Ficha f) => [
        _CardPontosDeVida(
          ficha: f,
          aoDano: () => _acaoComValor('Quanto de dano?', (v) => _controller.aplicarDano(v)),
          aoCurar: () => _acaoComValor('Quanto de cura?', (v) => _controller.curar(v)),
          aoPvTemporario: () => _acaoComValor('PV temporário recebido', (v) => _controller.receberPvTemporario(v)),
        ),
        const SizedBox(height: Espaco.gutterLg),
        Row(
          spacing: Espaco.gutterSm,
          children: [
            _Estatistica(rotulo: 'CA', valor: '${f.classeArmadura}', destaque: true),
            _Estatistica(rotulo: 'Inic.', valor: comSinal(f.iniciativa)),
            _Estatistica(rotulo: 'Desloc.', valor: '${_formatarMetros(f.deslocamento)}m'),
            _Estatistica(rotulo: 'Prof.', valor: comSinal(f.bonusProficiencia)),
          ],
        ),
        const SizedBox(height: Espaco.gutterXl),
        _TituloSecao('Atributos'),
        GridView.count(
          crossAxisCount: 3,
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          mainAxisSpacing: Espaco.gutterSm,
          crossAxisSpacing: Espaco.gutterSm,
          childAspectRatio: 1.1,
          children: [
            for (final a in Atributo.values)
              _CardAtributo(atributo: a, valor: f.atributos[a]!, modificador: f.modificadores[a]!),
          ],
        ),
        const SizedBox(height: Espaco.gutterLg),
        OutlinedButton.icon(
          onPressed: () => context.go('/dados'),
          icon: const Icon(Icons.casino_outlined),
          label: const Text('Abrir rolador de dados'),
        ),
      ];

  // ------------------------------------------------------------------ aba Perícias

  List<Widget> _abaPericias(Ficha f) => [
        _TituloSecao('Testes de resistência'),
        for (final t in f.testesDeResistencia)
          _LinhaValor(nome: t.atributo.nome, valor: t.valor, proficiente: t.proficiente),
        const SizedBox(height: Espaco.gutterXl),
        _TituloSecao('Perícias'),
        for (final p in f.pericias)
          _LinhaValor(nome: p.nome, detalhe: p.atributo.sigla, valor: p.valor, proficiente: p.proficiente),
      ];

  // ------------------------------------------------------------------ ações

  FichaController get _controller => ref.read(fichaProvider(widget.personagemId).notifier);

  /// Pede um número ao usuário e executa a ação; erros da API viram SnackBar.
  Future<void> _acaoComValor(String titulo, Future<void> Function(int) acao) async {
    final valor = await showDialog<int>(context: context, builder: (_) => _DialogoValor(titulo: titulo));
    if (valor == null || valor <= 0 || !mounted) return;
    try {
      await acao(valor);
    } catch (e) {
      if (mounted) mostrarErro(context, e);
    }
  }

  static String _formatarMetros(double m) => m == m.roundToDouble() ? m.toStringAsFixed(0) : m.toString();
}

// ==================================================================== widgets da ficha

class _CardPontosDeVida extends StatelessWidget {
  const _CardPontosDeVida({required this.ficha, required this.aoDano, required this.aoCurar, required this.aoPvTemporario});

  final Ficha ficha;
  final VoidCallback aoDano;
  final VoidCallback aoCurar;
  final VoidCallback aoPvTemporario;

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    final podeEditar = ficha.podeEditar;
    return Card(
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(Raio.lg),
        side: BorderSide(color: Cores.secondary.withValues(alpha: 0.4)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(Espaco.gutterLg),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          spacing: Espaco.gutterMd,
          children: [
            Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text('Pontos de Vida', style: textos.labelSmall?.copyWith(color: Cores.onSurfaceVariant)),
                      Text.rich(TextSpan(children: [
                        TextSpan(text: '${ficha.pvAtual}', style: Tipografia.numero(28)),
                        TextSpan(text: ' / ${ficha.pvMax}', style: Tipografia.numero(16, cor: Cores.onSurfaceVariant)),
                      ])),
                    ],
                  ),
                ),
                InkWell(
                  onTap: podeEditar ? aoPvTemporario : null,
                  borderRadius: BorderRadius.circular(Raio.sm),
                  child: Padding(
                    padding: const EdgeInsets.all(Espaco.gutterXs),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.end,
                      children: [
                        Text('PV Temporário', style: textos.labelSmall?.copyWith(color: Cores.secondary)),
                        Text('+${ficha.pvTemporario}', style: Tipografia.numero(22, cor: Cores.secondary)),
                      ],
                    ),
                  ),
                ),
              ],
            ),
            BarraPv(fracao: ficha.fracaoPv),
            if (podeEditar)
              Row(
                spacing: Espaco.gutterMd,
                children: [
                  Expanded(
                    child: FilledButton.icon(
                      onPressed: aoDano,
                      style: FilledButton.styleFrom(backgroundColor: Cores.error, foregroundColor: Cores.onError),
                      icon: const Icon(Icons.heart_broken_outlined),
                      label: const Text('Dano'),
                    ),
                  ),
                  Expanded(
                    child: FilledButton.icon(
                      onPressed: aoCurar,
                      style: FilledButton.styleFrom(backgroundColor: Cores.success, foregroundColor: Cores.onSuccess),
                      icon: const Icon(Icons.favorite_outline),
                      label: const Text('Curar'),
                    ),
                  ),
                ],
              ),
          ],
        ),
      ),
    );
  }
}

class _Estatistica extends StatelessWidget {
  const _Estatistica({required this.rotulo, required this.valor, this.destaque = false});

  final String rotulo;
  final String valor;
  final bool destaque;

  @override
  Widget build(BuildContext context) => Expanded(
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: Espaco.gutterMd),
          decoration: BoxDecoration(
            color: Cores.surfaceContainer,
            borderRadius: BorderRadius.circular(Raio.md),
            border: Border.all(color: destaque ? Cores.secondary.withValues(alpha: 0.5) : Cores.outlineVariant),
          ),
          child: Column(
            children: [
              Text(valor, style: Tipografia.numero(20, cor: destaque ? Cores.secondary : Cores.onSurface)),
              Text(rotulo, style: Theme.of(context).textTheme.labelSmall?.copyWith(color: Cores.onSurfaceVariant)),
            ],
          ),
        ),
      );
}

class _CardAtributo extends StatelessWidget {
  const _CardAtributo({required this.atributo, required this.valor, required this.modificador});

  final Atributo atributo;
  final int valor;
  final int modificador;

  @override
  Widget build(BuildContext context) => Semantics(
        label: '${atributo.nome} $valor, modificador ${comSinal(modificador)}',
        child: Container(
          decoration: BoxDecoration(
            color: Cores.surfaceContainer,
            borderRadius: BorderRadius.circular(Raio.md),
            border: Border.all(color: Cores.outlineVariant),
          ),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text(atributo.sigla, style: Theme.of(context).textTheme.labelSmall?.copyWith(color: Cores.secondary)),
              Text(comSinal(modificador), style: Tipografia.numero(22)),
              Text('$valor', style: Tipografia.numero(13, cor: Cores.onSurfaceVariant)),
            ],
          ),
        ),
      );
}

class _LinhaValor extends StatelessWidget {
  const _LinhaValor({required this.nome, required this.valor, required this.proficiente, this.detalhe});

  final String nome;
  final String? detalhe;
  final int valor;
  final bool proficiente;

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: Espaco.gutterXs),
      child: Row(
        spacing: Espaco.gutterMd,
        children: [
          Icon(
            proficiente ? Icons.circle : Icons.circle_outlined,
            size: 14,
            color: proficiente ? Cores.secondary : Cores.outline,
            semanticLabel: proficiente ? 'proficiente' : null,
          ),
          Expanded(child: Text(nome, style: textos.bodyLarge)),
          if (detalhe != null) Text(detalhe!, style: textos.labelSmall?.copyWith(color: Cores.onSurfaceVariant)),
          SizedBox(
            width: 44,
            child: Text(comSinal(valor), textAlign: TextAlign.end, style: Tipografia.numero(16)),
          ),
        ],
      ),
    );
  }
}

class _TituloSecao extends StatelessWidget {
  const _TituloSecao(this.texto);

  final String texto;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: Espaco.gutterSm),
        child: Text(texto, style: Theme.of(context).textTheme.titleLarge?.copyWith(color: Cores.secondary)),
      );
}

class _EmBreve extends StatelessWidget {
  const _EmBreve();

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.symmetric(vertical: Espaco.section),
        child: Column(
          spacing: Espaco.gutterMd,
          children: [
            const Icon(Icons.construction_outlined, size: 40, color: Cores.onSurfaceVariant),
            Text('Em breve no app', style: Theme.of(context).textTheme.titleMedium),
          ],
        ),
      );
}

/// Diálogo para digitar um número, com atalhos para valores comuns.
class _DialogoValor extends StatefulWidget {
  const _DialogoValor({required this.titulo});

  final String titulo;

  @override
  State<_DialogoValor> createState() => _DialogoValorState();
}

class _DialogoValorState extends State<_DialogoValor> {
  final _controle = TextEditingController();

  @override
  void dispose() {
    _controle.dispose();
    super.dispose();
  }

  void _confirmar([int? valor]) => Navigator.pop(context, valor ?? int.tryParse(_controle.text));

  @override
  Widget build(BuildContext context) => AlertDialog(
        backgroundColor: Cores.surfaceContainerHigh,
        title: Text(widget.titulo),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          spacing: Espaco.gutterMd,
          children: [
            TextField(
              controller: _controle,
              autofocus: true,
              keyboardType: TextInputType.number,
              inputFormatters: [FilteringTextInputFormatter.digitsOnly, LengthLimitingTextInputFormatter(3)],
              textAlign: TextAlign.center,
              style: Tipografia.numero(24),
              onSubmitted: (_) => _confirmar(),
            ),
            Wrap(
              spacing: Espaco.gutterSm,
              children: [
                for (final v in const [1, 5, 10])
                  ActionChip(label: Text('$v'), onPressed: () => _confirmar(v)),
              ],
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancelar')),
          FilledButton(onPressed: _confirmar, child: const Text('Aplicar')),
        ],
      );
}
