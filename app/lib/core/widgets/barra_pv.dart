import 'package:material_ui/material_ui.dart';

import '../theme/tokens.dart';

/// Barra de pontos de vida: verde acima de 50%, laranja até 25%, vermelha abaixo.
class BarraPv extends StatelessWidget {
  const BarraPv({super.key, required this.fracao});

  /// De 0 a 1.
  final double fracao;

  Color get _cor => fracao > 0.5
      ? Cores.success
      : fracao > 0.25
          ? Cores.warning
          : Cores.error;

  @override
  Widget build(BuildContext context) => Semantics(
        label: 'Pontos de vida em ${(fracao * 100).round()}%',
        child: Container(
          height: 12,
          clipBehavior: Clip.antiAlias,
          decoration: BoxDecoration(
            color: Cores.surfaceContainerLow,
            borderRadius: BorderRadius.circular(999),
            border: Border.all(color: Cores.outlineVariant),
          ),
          child: FractionallySizedBox(
            alignment: Alignment.centerLeft,
            widthFactor: fracao,
            child: AnimatedContainer(duration: Duracao.entrada, color: _cor),
          ),
        ),
      );
}
