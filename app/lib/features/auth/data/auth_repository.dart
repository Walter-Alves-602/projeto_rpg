import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';
import '../../../core/providers.dart';
import '../models/usuario.dart';

/// Resultado do login/cadastro: o token e o usuário dono dele.
typedef Sessao = ({String token, Usuario usuario});

/// Operações de conta. Interface para os testes usarem uma implementação falsa.
abstract interface class AuthRepository {
  Future<Sessao> entrar(String username, String senha);
  Future<Sessao> cadastrar(String username, String senha, Papel papel);

  /// Usuário dono do token atual (usado para restaurar a sessão ao abrir o app).
  Future<Usuario> usuarioAtual();
}

class ApiAuthRepository implements AuthRepository {
  ApiAuthRepository(this._api);

  final ApiClient _api;

  @override
  Future<Sessao> entrar(String username, String senha) async =>
      _sessao(await _api.post('/auth/login', {'username': username, 'password': senha}));

  @override
  Future<Sessao> cadastrar(String username, String senha, Papel papel) async => _sessao(
        await _api.post('/auth/register', {'username': username, 'password': senha, 'papel': papel.name}),
      );

  @override
  Future<Usuario> usuarioAtual() async => Usuario.fromJson(await _api.get('/usuarios/me'));

  Sessao _sessao(dynamic json) => (
        token: json['access_token'] as String,
        usuario: Usuario.fromJson(json['usuario'] as Map<String, dynamic>),
      );
}

final authRepositoryProvider = Provider<AuthRepository>((ref) => ApiAuthRepository(ref.watch(apiClientProvider)));
