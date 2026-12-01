import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';
import '../../../core/providers.dart';

/// Resultado de uma rolagem (espelha `RolagemOut` da API).
class Rolagem {
  const Rolagem({required this.notacao, required this.rolagens, required this.modificador, required this.total});

  final String notacao;
  final List<int> rolagens;
  final int modificador;
  final int total;

  factory Rolagem.fromJson(Map<String, dynamic> json) => Rolagem(
        notacao: json['notacao'] as String,
        rolagens: (json['rolagens'] as List).cast<int>(),
        modificador: json['modificador'] as int,
        total: json['total'] as int,
      );
}

/// A rolagem é feita no servidor: o resultado é o mesmo que a mesa veria
/// e, no futuro, poderá ser compartilhado com os outros jogadores.
abstract interface class DadosRepository {
  Future<Rolagem> rolar(String notacao);
}

class ApiDadosRepository implements DadosRepository {
  ApiDadosRepository(this._api);

  final ApiClient _api;

  @override
  Future<Rolagem> rolar(String notacao) async =>
      Rolagem.fromJson(await _api.post('/dados/rolar', {'notacao': notacao}));
}

final dadosRepositoryProvider = Provider<DadosRepository>((ref) => ApiDadosRepository(ref.watch(apiClientProvider)));
