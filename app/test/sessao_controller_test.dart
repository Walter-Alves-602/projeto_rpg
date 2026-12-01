import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:grimorio_5e/core/api/api_exception.dart';
import 'package:grimorio_5e/core/providers.dart';
import 'package:grimorio_5e/core/storage/token_storage.dart';
import 'package:grimorio_5e/features/auth/application/sessao_controller.dart';
import 'package:grimorio_5e/features/auth/data/auth_repository.dart';
import 'package:grimorio_5e/features/auth/models/usuario.dart';

import 'helpers.dart';

/// Testa a lógica de sessão sem nenhuma tela: só o controller e dublês.
void main() {
  late TokenStorageEmMemoria storage;
  late FakeAuthRepository auth;

  ProviderContainer criarContainer() {
    final container = ProviderContainer(overrides: [
      tokenStorageProvider.overrideWithValue(storage),
      authRepositoryProvider.overrideWithValue(auth),
    ]);
    addTearDown(container.dispose);
    return container;
  }

  setUp(() {
    storage = TokenStorageEmMemoria();
    auth = FakeAuthRepository();
  });

  test('sem token salvo, começa deslogado', () async {
    expect(await criarContainer().read(sessaoProvider.future), isNull);
  });

  test('com token válido salvo, restaura a sessão', () async {
    storage = TokenStorageEmMemoria('token-antigo');
    expect((await criarContainer().read(sessaoProvider.future))?.username, 'marina');
  });

  test('com token expirado (401), descarta o token e fica deslogado', () async {
    storage = TokenStorageEmMemoria('token-expirado');
    auth.tokenValido = false;
    expect(await criarContainer().read(sessaoProvider.future), isNull);
    expect(await storage.ler(), isNull);
  });

  test('entrar salva o token; sair apaga', () async {
    final container = criarContainer();
    await container.read(sessaoProvider.future);

    await container.read(sessaoProvider.notifier).entrar('  marina ', 'senha123');
    expect(container.read(sessaoProvider).value?.username, 'marina');
    expect(await storage.ler(), 'token-novo');

    await container.read(sessaoProvider.notifier).sair();
    expect(container.read(sessaoProvider).value, isNull);
    expect(await storage.ler(), isNull);
  });

  test('senha errada lança ApiException e mantém deslogado', () async {
    final container = criarContainer();
    await container.read(sessaoProvider.future);
    await expectLater(
      container.read(sessaoProvider.notifier).entrar('marina', 'errada'),
      throwsA(isA<ApiException>()),
    );
    expect(container.read(sessaoProvider).value, isNull);
    expect(await storage.ler(), isNull);
  });

  test('cadastrar envia o papel escolhido', () async {
    final container = criarContainer();
    await container.read(sessaoProvider.future);
    await container.read(sessaoProvider.notifier).cadastrar('gandalf', 'senha123', Papel.mestre);
    expect(container.read(sessaoProvider).value?.papel, Papel.mestre);
  });
}

// Garante que o fake implementa a interface completa (erro de compilação se faltar algo)
// ignore: unused_element
AuthRepository _checagem() => FakeAuthRepository();
