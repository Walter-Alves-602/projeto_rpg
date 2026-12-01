import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:grimorio_5e/core/api/api_exception.dart';
import 'package:grimorio_5e/features/dados/data/dados_repository.dart';
import 'package:grimorio_5e/features/personagens/models/ficha.dart';
import 'package:grimorio_5e/features/personagens/models/personagem_resumo.dart';

import 'helpers.dart';

void main() {
  group('Ficha.fromJson (JSON real da API)', () {
    final ficha = fichaDeExemplo();

    test('lê identificação, PV e valores calculados pelo servidor', () {
      expect(ficha.nome, 'Lyra Alvorada');
      expect(ficha.classeNome, 'Clérigo');
      expect(ficha.nivel, 6);
      expect((ficha.pvAtual, ficha.pvMax, ficha.pvTemporario), (43, 45, 0));
      expect(ficha.classeArmadura, 18); // cota de malha + escudo, calculado pela API
      expect(ficha.bonusProficiencia, 3);
      expect(ficha.podeEditar, isTrue);
      expect(ficha.fracaoPv, closeTo(43 / 45, 0.001));
    });

    test('lê atributos e modificadores', () {
      expect(ficha.atributos[Atributo.sabedoria], 18);
      expect(ficha.modificadores[Atributo.sabedoria], 4);
      expect(ficha.modificadores[Atributo.forca], 0);
    });

    test('lê perícias e testes de resistência com proficiência', () {
      final medicina = ficha.pericias.firstWhere((p) => p.nome == 'Medicina');
      expect((medicina.atributo, medicina.proficiente, medicina.valor), (Atributo.sabedoria, true, 7));
      final sab = ficha.testesDeResistencia.firstWhere((t) => t.atributo == Atributo.sabedoria);
      expect(sab.proficiente, isTrue); // Clérigo é proficiente em SAB e CAR
      expect(ficha.testesDeResistencia.firstWhere((t) => t.atributo == Atributo.forca).proficiente, isFalse);
    });
  });

  test('PersonagemResumo e Rolagem', () {
    final lista = fixture('personagens') as List;
    final p = PersonagemResumo.fromJson(lista.first as Map<String, dynamic>);
    expect((p.nome, p.nivel, p.pvAtual, p.pvMax), ('Lyra Alvorada', 6, 43, 45));

    final r = Rolagem.fromJson(fixture('rolagem') as Map<String, dynamic>);
    expect(r.total, r.rolagens.reduce((a, b) => a + b) + r.modificador);
  });

  test('comSinal formata bônus como na ficha de papel', () {
    expect((comSinal(3), comSinal(0), comSinal(-1)), ('+3', '+0', '-1'));
  });

  group('ApiException.deDio', () {
    DioException erroCom(int status, Object corpo) => DioException(
          requestOptions: RequestOptions(),
          response: Response(requestOptions: RequestOptions(), statusCode: status, data: corpo),
        );

    test('usa o "detail" de texto da API', () {
      final e = ApiException.deDio(erroCom(400, {'detail': 'Moedas insuficientes: PO.'}));
      expect((e.mensagem, e.statusCode), ('Moedas insuficientes: PO.', 400));
    });

    test('usa a primeira mensagem dos erros de validação (422)', () {
      final e = ApiException.deDio(erroCom(422, {
        'detail': [
          {'msg': 'String should have at least 3 characters'},
        ],
      }));
      expect(e.mensagem, 'String should have at least 3 characters');
    });

    test('sem resposta: mensagem de conexão ou de demora', () {
      final semRede = DioException(requestOptions: RequestOptions(), type: DioExceptionType.connectionError);
      final demora = DioException(requestOptions: RequestOptions(), type: DioExceptionType.receiveTimeout);
      expect(ApiException.deDio(semRede).mensagem, contains('Sem conexão'));
      expect(ApiException.deDio(demora).mensagem, contains('demorou'));
      expect(ApiException.deDio(demora).naoAutenticado, isFalse);
    });
  });
}
