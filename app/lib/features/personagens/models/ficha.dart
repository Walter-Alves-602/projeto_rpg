/// Ficha completa do personagem (espelha `FichaOut` da API).
///
/// O app NÃO recalcula regras: CA, modificadores, perícias etc. já vêm prontos do servidor,
/// que é a única fonte da verdade das regras de D&D. Aqui só lemos e exibimos.
class Ficha {
  const Ficha({
    required this.id,
    required this.nome,
    required this.racaNome,
    required this.classeNome,
    required this.nivel,
    required this.xp,
    required this.xpProximoNivel,
    required this.atributos,
    required this.modificadores,
    required this.pvMax,
    required this.pvAtual,
    required this.pvTemporario,
    required this.classeArmadura,
    required this.iniciativa,
    required this.deslocamento,
    required this.bonusProficiencia,
    required this.pericias,
    required this.testesDeResistencia,
    required this.podeEditar,
  });

  final String id;
  final String nome;
  final String racaNome;
  final String classeNome;
  final int nivel;
  final int xp;
  final int? xpProximoNivel; // null no nível 20
  final Map<Atributo, int> atributos;
  final Map<Atributo, int> modificadores;
  final int pvMax;
  final int pvAtual;
  final int pvTemporario;
  final int classeArmadura;
  final int iniciativa;
  final double deslocamento; // metros
  final int bonusProficiencia;
  final List<PericiaFicha> pericias;
  final List<TesteDeResistencia> testesDeResistencia;
  final bool podeEditar;

  /// Fração do PV atual sobre o máximo (0 a 1), usada na barra de vida.
  double get fracaoPv => pvMax == 0 ? 0 : (pvAtual / pvMax).clamp(0, 1);

  factory Ficha.fromJson(Map<String, dynamic> json) {
    final mods = (json['modificadores'] as Map).cast<String, int>();
    final testes = (json['valores_testes_de_resistencia'] as Map).cast<String, int>();
    final proficienciasTeste = (json['testes_de_resistencia'] as List).cast<String>().toSet();
    return Ficha(
      id: json['id'] as String,
      nome: json['nome'] as String,
      racaNome: json['raca_nome'] as String,
      classeNome: json['classe_nome'] as String,
      nivel: json['nivel'] as int,
      xp: json['pontos_de_experiencia'] as int,
      xpProximoNivel: json['xp_proximo_nivel'] as int?,
      atributos: {for (final a in Atributo.values) a: json[a.chave] as int},
      modificadores: {for (final a in Atributo.values) a: mods[a.chave]!},
      pvMax: json['pontos_de_vida_max'] as int,
      pvAtual: json['pontos_de_vida_atual'] as int,
      pvTemporario: json['pontos_de_vida_temporarios'] as int,
      classeArmadura: json['classe_armadura'] as int,
      iniciativa: json['iniciativa'] as int,
      deslocamento: (json['deslocamento'] as num).toDouble(),
      bonusProficiencia: json['bonus_proficiencia'] as int,
      pericias: [
        for (final p in json['pericias'] as List) PericiaFicha.fromJson(p as Map<String, dynamic>),
      ],
      testesDeResistencia: [
        for (final a in Atributo.values)
          TesteDeResistencia(atributo: a, valor: testes[a.chave]!, proficiente: proficienciasTeste.contains(a.nome)),
      ],
      podeEditar: json['pode_editar'] as bool,
    );
  }
}

/// Os seis atributos, com a chave usada pela API e os nomes exibidos.
enum Atributo {
  forca('forca', 'Força', 'FOR'),
  destreza('destreza', 'Destreza', 'DES'),
  constituicao('constituicao', 'Constituição', 'CON'),
  inteligencia('inteligencia', 'Inteligência', 'INT'),
  sabedoria('sabedoria', 'Sabedoria', 'SAB'),
  carisma('carisma', 'Carisma', 'CAR');

  const Atributo(this.chave, this.nome, this.sigla);

  final String chave;
  final String nome;
  final String sigla;

  static Atributo deChave(String chave) => values.firstWhere((a) => a.chave == chave);
}

class PericiaFicha {
  const PericiaFicha({required this.nome, required this.atributo, required this.proficiente, required this.valor});

  final String nome;
  final Atributo atributo;
  final bool proficiente;
  final int valor;

  factory PericiaFicha.fromJson(Map<String, dynamic> json) => PericiaFicha(
        nome: json['nome'] as String,
        atributo: Atributo.deChave(json['atributo'] as String),
        proficiente: json['proficiente'] as bool,
        valor: json['valor'] as int,
      );
}

class TesteDeResistencia {
  const TesteDeResistencia({required this.atributo, required this.valor, required this.proficiente});

  final Atributo atributo;
  final int valor;
  final bool proficiente;
}

/// Formata bônus com sinal, como na ficha de papel: 3 -> "+3", -1 -> "-1".
String comSinal(int valor) => valor >= 0 ? '+$valor' : '$valor';
