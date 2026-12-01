import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_exception.dart';
import '../../../core/providers.dart';
import '../data/auth_repository.dart';
import '../models/usuario.dart';

/// Estado da sessão: `null` = não logado; `Usuario` = logado.
///
/// O roteador observa este provider: quando a sessão muda, ele redireciona
/// automaticamente para o login ou para a tela inicial.
class SessaoController extends AsyncNotifier<Usuario?> {
  /// Chamado ao abrir o app: se houver token salvo, tenta restaurar a sessão.
  @override
  Future<Usuario?> build() async {
    final storage = ref.read(tokenStorageProvider);
    if (await storage.ler() == null) return null;
    try {
      return await ref.read(authRepositoryProvider).usuarioAtual();
    } on ApiException catch (e) {
      // Token expirado/inválido: descarta. Outros erros (sem internet) também levam ao login,
      // mas mantêm o token para tentar de novo na próxima abertura.
      if (e.naoAutenticado) await storage.apagar();
      return null;
    }
  }

  /// Faz login. Erros (senha errada, sem conexão) são relançados para a tela mostrar,
  /// sem tirar o app do estado "não logado".
  Future<void> entrar(String username, String senha) =>
      _iniciar(() => ref.read(authRepositoryProvider).entrar(username.trim(), senha));

  Future<void> cadastrar(String username, String senha, Papel papel) =>
      _iniciar(() => ref.read(authRepositoryProvider).cadastrar(username.trim(), senha, papel));

  Future<void> sair() async {
    await ref.read(tokenStorageProvider).apagar();
    state = const AsyncData(null);
  }

  Future<void> _iniciar(Future<Sessao> Function() acao) async {
    final sessao = await acao();
    await ref.read(tokenStorageProvider).salvar(sessao.token);
    state = AsyncData(sessao.usuario);
  }
}

final sessaoProvider = AsyncNotifierProvider<SessaoController, Usuario?>(SessaoController.new);
