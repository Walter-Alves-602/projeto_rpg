/// Configurações do app definidas na compilação.
///
/// A URL da API pode ser trocada sem mudar código:
///   flutter run --dart-define=API_URL=http://10.0.2.2:8000
/// (no emulador Android, `10.0.2.2` é o "localhost" do computador).
abstract final class Config {
  static const apiUrl = String.fromEnvironment(
    'API_URL',
    defaultValue: 'https://projeto-rpg-api.onrender.com',
  );

  /// O plano gratuito do Render "dorme" e leva ~1 minuto para acordar.
  /// O timeout precisa cobrir esse tempo na primeira requisição.
  static const timeoutConexao = Duration(seconds: 75);
}
