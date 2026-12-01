enum Papel {
  jogador('Jogador'),
  mestre('Mestre');

  const Papel(this.rotulo);

  /// Texto exibido na interface.
  final String rotulo;

  static Papel deApi(String valor) => Papel.values.byName(valor);
}

/// Usuário logado (espelha `UsuarioOut` da API).
class Usuario {
  const Usuario({required this.id, required this.username, required this.papel});

  final String id;
  final String username;
  final Papel papel;

  factory Usuario.fromJson(Map<String, dynamic> json) => Usuario(
        id: json['id'] as String,
        username: json['username'] as String,
        papel: Papel.deApi(json['papel'] as String),
      );
}
