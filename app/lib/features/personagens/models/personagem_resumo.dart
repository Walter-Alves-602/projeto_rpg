/// Item da lista "Meus personagens" (espelha `PersonagemResumoOut` da API).
class PersonagemResumo {
  const PersonagemResumo({
    required this.id,
    required this.nome,
    required this.racaNome,
    required this.classeNome,
    required this.nivel,
    required this.pvAtual,
    required this.pvMax,
  });

  final String id;
  final String nome;
  final String racaNome;
  final String classeNome;
  final int nivel;
  final int pvAtual;
  final int pvMax;

  factory PersonagemResumo.fromJson(Map<String, dynamic> json) => PersonagemResumo(
        id: json['id'] as String,
        nome: json['nome'] as String,
        racaNome: json['raca_nome'] as String,
        classeNome: json['classe_nome'] as String,
        nivel: json['nivel'] as int,
        pvAtual: json['pontos_de_vida_atual'] as int,
        pvMax: json['pontos_de_vida_max'] as int,
      );
}
