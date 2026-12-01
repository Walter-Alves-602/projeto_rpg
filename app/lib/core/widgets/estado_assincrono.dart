import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/api_exception.dart';
import '../theme/tokens.dart';

/// Mostra carregando / erro (com "Tentar de novo") / conteúdo para um `AsyncValue`.
/// Evita repetir o mesmo `switch` em todas as telas.
class EstadoAssincrono<T> extends StatelessWidget {
  const EstadoAssincrono({super.key, required this.valor, required this.aoTentarDeNovo, required this.dados});

  final AsyncValue<T> valor;
  final VoidCallback aoTentarDeNovo;
  final Widget Function(T dados) dados;

  @override
  Widget build(BuildContext context) => switch (valor) {
        AsyncValue(:final value?, hasValue: true) => dados(value),
        AsyncError(:final error) => _Erro(
            mensagem: error is ApiException ? error.mensagem : 'Algo deu errado.',
            aoTentarDeNovo: aoTentarDeNovo,
          ),
        _ => const Center(child: CircularProgressIndicator()),
      };
}

class _Erro extends StatelessWidget {
  const _Erro({required this.mensagem, required this.aoTentarDeNovo});

  final String mensagem;
  final VoidCallback aoTentarDeNovo;

  @override
  Widget build(BuildContext context) => Center(
        child: Padding(
          padding: const EdgeInsets.all(Espaco.gutterXl),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            spacing: Espaco.gutterLg,
            children: [
              const Icon(Icons.cloud_off_outlined, size: 48, color: Cores.onSurfaceVariant),
              Text(mensagem, textAlign: TextAlign.center),
              OutlinedButton.icon(
                onPressed: aoTentarDeNovo,
                icon: const Icon(Icons.refresh),
                label: const Text('Tentar de novo'),
              ),
            ],
          ),
        ),
      );
}

/// Mostra a mensagem de um erro da API num SnackBar.
void mostrarErro(BuildContext context, Object erro) {
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(
    content: Text(erro is ApiException ? erro.mensagem : 'Algo deu errado.'),
    backgroundColor: Cores.errorContainer,
  ));
}
