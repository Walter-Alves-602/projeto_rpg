import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Onde o token de acesso (JWT) fica guardado entre aberturas do app.
///
/// É uma interface ("porta") para que os testes usem [TokenStorageEmMemoria] em vez do
/// armazenamento real do aparelho.
abstract interface class TokenStorage {
  Future<String?> ler();
  Future<void> salvar(String token);
  Future<void> apagar();
}

/// Implementação real: Keystore no Android (criptografado pelo sistema).
class TokenStorageSeguro implements TokenStorage {
  TokenStorageSeguro([FlutterSecureStorage? storage]) : _storage = storage ?? const FlutterSecureStorage();

  static const _chave = 'token_acesso';
  final FlutterSecureStorage _storage;

  @override
  Future<String?> ler() => _storage.read(key: _chave);

  @override
  Future<void> salvar(String token) => _storage.write(key: _chave, value: token);

  @override
  Future<void> apagar() => _storage.delete(key: _chave);
}

/// Implementação para testes.
class TokenStorageEmMemoria implements TokenStorage {
  TokenStorageEmMemoria([this._token]);

  String? _token;

  @override
  Future<String?> ler() async => _token;

  @override
  Future<void> salvar(String token) async => _token = token;

  @override
  Future<void> apagar() async => _token = null;
}
