import 'package:material_ui/material_ui.dart';

import '../theme/tokens.dart';

/// Abas em formato de "pílula" usadas no design (login e ficha):
/// a opção ativa fica roxa; as demais, discretas sobre o fundo.
class SeletorSegmentado<T> extends StatelessWidget {
  const SeletorSegmentado({
    super.key,
    required this.opcoes,
    required this.selecionado,
    required this.aoSelecionar,
  });

  /// Valor -> texto exibido, na ordem desejada.
  final Map<T, String> opcoes;
  final T selecionado;
  final ValueChanged<T> aoSelecionar;

  @override
  Widget build(BuildContext context) {
    final estilo = Theme.of(context).textTheme.labelLarge;
    return Container(
      padding: const EdgeInsets.all(Espaco.gutterXs),
      decoration: BoxDecoration(
        color: Cores.surfaceContainerLow,
        borderRadius: BorderRadius.circular(Raio.md),
        border: Border.all(color: Cores.outlineVariant),
      ),
      child: Row(
        spacing: Espaco.gutterXs,
        children: [
          for (final MapEntry(key: valor, value: rotulo) in opcoes.entries)
            Expanded(
              child: Semantics(
                selected: valor == selecionado,
                button: true,
                child: InkWell(
                  borderRadius: BorderRadius.circular(Raio.sm),
                  onTap: () => aoSelecionar(valor),
                  child: AnimatedContainer(
                    duration: Duracao.mudancaDeEstado,
                    constraints: const BoxConstraints(minHeight: 44),
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      color: valor == selecionado ? Cores.primary : Colors.transparent,
                      borderRadius: BorderRadius.circular(Raio.sm),
                    ),
                    child: Text(
                      rotulo,
                      style: estilo?.copyWith(
                        color: valor == selecionado ? Cores.onPrimary : Cores.onSurfaceVariant,
                      ),
                    ),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}
