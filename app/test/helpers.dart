import 'dart:convert';
import 'dart:io';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:grimorio_5e/app/router.dart';
import 'package:grimorio_5e/core/api/api_exception.dart';
import 'package:grimorio_5e/core/providers.dart';
import 'package:grimorio_5e/core/storage/token_storage.dart';
import 'package:grimorio_5e/core/theme/app_theme.dart';
import 'package:grimorio_5e/features/auth/data/auth_repository.dart';
import 'package:grimorio_5e/features/auth/models/usuario.dart';
import 'package:grimorio_5e/features/dados/data/dados_repository.dart';
import 'package:grimorio_5e/features/personagens/data/personagens_repository.dart';
import 'package:grimorio_5e/features/personagens/models/ficha.dart';
import 'package:grimorio_5e/features/personagens/models/personagem_resumo.dart';
import 'package:material_ui/material_ui.dart';

/// JSON real capturado da API (ver test/fixtures). Garante que o app entende o formato verdadeiro.
dynamic fixture(String nome) => jsonDecode(File('test/fixtures/$nome.json').readAsStringSync());

Ficha fichaDeExemplo() => Ficha.fromJson(fixture('ficha') as Map<String, dynamic>);

const usuarioDeTeste = Usuario(id: 'usuario-teste', username: 'marina', papel: Papel.jogador);

// ==================================================================== dublês dos repositórios

class FakeAuthRepository implements AuthRepository {
  /// Senha aceita no login; qualquer outra gera 401, como a API.
  String senhaCorreta = 'senha123';
  bool tokenValido = true;

  @override
  Future<Sessao> entrar(String username, String senha) async {
    if (senha != senhaCorreta) throw const ApiException('Usuário ou senha inválidos.', statusCode: 401);
    return (token: 'token-novo', usuario: usuarioDeTeste);
  }

  @override
  Future<Sessao> cadastrar(String username, String senha, Papel papel) async =>
      (token: 'token-novo', usuario: Usuario(id: 'novo', username: username, papel: papel));

  @override
  Future<Usuario> usuarioAtual() async {
    if (!tokenValido) throw const ApiException('Não autenticado.', statusCode: 401);
    return usuarioDeTeste;
  }
}

class FakePersonagensRepository implements PersonagensRepository {
  Ficha ficha = fichaDeExemplo();
  final List<int> deltasDePv = [];

  @override
  Future<List<PersonagemResumo>> listarMeus() async => [
        for (final json in fixture('personagens') as List) PersonagemResumo.fromJson(json as Map<String, dynamic>),
      ];

  @override
  Future<Ficha> obterFicha(String id) async => ficha;

  @override
  Future<Ficha> alterarPv(String id, int delta) async {
    deltasDePv.add(delta);
    // Simula o servidor devolvendo a ficha atualizada (sem PV temporário na fixture)
    final json = Map<String, dynamic>.from(fixture('ficha') as Map)
      ..['pontos_de_vida_atual'] = (ficha.pvAtual + delta).clamp(0, ficha.pvMax);
    return ficha = Ficha.fromJson(json);
  }

  @override
  Future<Ficha> receberPvTemporario(String id, int valor) async {
    final json = Map<String, dynamic>.from(fixture('ficha') as Map)..['pontos_de_vida_temporarios'] = valor;
    return ficha = Ficha.fromJson(json);
  }
}

class FakeDadosRepository implements DadosRepository {
  final List<String> notacoes = [];

  @override
  Future<Rolagem> rolar(String notacao) async {
    notacoes.add(notacao);
    if (!notacao.contains('d')) throw const ApiException('Notação inválida.', statusCode: 422);
    return Rolagem.fromJson(fixture('rolagem') as Map<String, dynamic>);
  }
}

// ==================================================================== montagem do app

/// Sobe o app inteiro (roteador incluso) com dublês no lugar da API e do armazenamento.
Future<void> abrirApp(
  WidgetTester tester, {
  String? tokenSalvo,
  FakeAuthRepository? auth,
  FakePersonagensRepository? personagens,
  FakeDadosRepository? dados,
}) async {
  Fontes.remotas = false;
  await tester.binding.setSurfaceSize(const Size(412, 915)); // celular Android comum
  addTearDown(() => tester.binding.setSurfaceSize(null));

  await tester.pumpWidget(ProviderScope(
    overrides: [
      tokenStorageProvider.overrideWithValue(TokenStorageEmMemoria(tokenSalvo)),
      authRepositoryProvider.overrideWithValue(auth ?? FakeAuthRepository()),
      personagensRepositoryProvider.overrideWithValue(personagens ?? FakePersonagensRepository()),
      dadosRepositoryProvider.overrideWithValue(dados ?? FakeDadosRepository()),
    ],
    child: Consumer(
      builder: (context, ref, _) => MaterialApp.router(
        theme: AppTheme.escuro(),
        routerConfig: ref.watch(routerProvider),
      ),
    ),
  ));
  await tester.pumpAndSettle();
}
