import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';
import '../../../core/providers.dart';
import '../models/ficha.dart';
import '../models/personagem_resumo.dart';

/// Acesso aos personagens. As operações que alteram a ficha devolvem a ficha
/// COMPLETA atualizada (é assim que a API funciona), e o app só substitui o estado.
abstract interface class PersonagensRepository {
  Future<List<PersonagemResumo>> listarMeus();
  Future<Ficha> obterFicha(String id);

  /// Dano (delta negativo) ou cura (positivo). O servidor aplica o PV temporário primeiro.
  Future<Ficha> alterarPv(String id, int delta);

  /// PV temporário não acumula: o servidor mantém o maior valor.
  Future<Ficha> receberPvTemporario(String id, int valor);
}

class ApiPersonagensRepository implements PersonagensRepository {
  ApiPersonagensRepository(this._api);

  final ApiClient _api;

  @override
  Future<List<PersonagemResumo>> listarMeus() async => [
        for (final json in await _api.get('/personagens') as List) PersonagemResumo.fromJson(json),
      ];

  @override
  Future<Ficha> obterFicha(String id) async => Ficha.fromJson(await _api.get('/personagens/$id'));

  @override
  Future<Ficha> alterarPv(String id, int delta) async =>
      Ficha.fromJson(await _api.post('/personagens/$id/pv', {'delta': delta}));

  @override
  Future<Ficha> receberPvTemporario(String id, int valor) async =>
      Ficha.fromJson(await _api.post('/personagens/$id/pv-temporario', {'valor': valor}));
}

final personagensRepositoryProvider =
    Provider<PersonagensRepository>((ref) => ApiPersonagensRepository(ref.watch(apiClientProvider)));
