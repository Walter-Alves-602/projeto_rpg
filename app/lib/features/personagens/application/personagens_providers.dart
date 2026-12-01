import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/personagens_repository.dart';
import '../models/ficha.dart';
import '../models/personagem_resumo.dart';

/// Lista "Meus personagens". Para recarregar: `ref.invalidate(meusPersonagensProvider)`.
final meusPersonagensProvider = FutureProvider<List<PersonagemResumo>>(
  (ref) => ref.watch(personagensRepositoryProvider).listarMeus(),
);

/// Estado da ficha de UM personagem (um controller por id, graças ao `.family`).
///
/// As ações chamam a API e substituem o estado pela ficha devolvida. Em caso de erro,
/// o estado anterior é mantido e a exceção sobe para a tela mostrar a mensagem.
class FichaController extends AsyncNotifier<Ficha> {
  FichaController(this.personagemId);

  final String personagemId;

  PersonagensRepository get _repo => ref.read(personagensRepositoryProvider);

  @override
  Future<Ficha> build() => _repo.obterFicha(personagemId);

  Future<void> aplicarDano(int valor) => _atualizar(() => _repo.alterarPv(personagemId, -valor));

  Future<void> curar(int valor) => _atualizar(() => _repo.alterarPv(personagemId, valor));

  Future<void> receberPvTemporario(int valor) => _atualizar(() => _repo.receberPvTemporario(personagemId, valor));

  Future<void> _atualizar(Future<Ficha> Function() acao) async {
    state = AsyncData(await acao());
    // O PV aparece também na lista de personagens: marca a lista como desatualizada
    ref.invalidate(meusPersonagensProvider);
  }
}

final fichaProvider = AsyncNotifierProvider.family<FichaController, Ficha, String>(FichaController.new);
