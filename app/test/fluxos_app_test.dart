import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

import 'helpers.dart';

/// Testes de widget do app inteiro (roteador + telas), com a API substituída por dublês.
void main() {
  group('Login', () {
    testWidgets('sem sessão, abre no login e valida os campos', (tester) async {
      await abrirApp(tester);
      expect(find.text('Grimório 5e'), findsOneWidget);

      await tester.tap(find.widgetWithText(FilledButton, 'Entrar'));
      await tester.pump();
      expect(find.text('Mínimo de 3 caracteres'), findsOneWidget);
      expect(find.text('Mínimo de 6 caracteres'), findsOneWidget);
    });

    testWidgets('senha errada mostra a mensagem da API', (tester) async {
      await abrirApp(tester);
      await tester.enterText(find.byType(TextFormField).at(0), 'marina');
      await tester.enterText(find.byType(TextFormField).at(1), 'errada1');
      await tester.tap(find.widgetWithText(FilledButton, 'Entrar'));
      await tester.pumpAndSettle();
      expect(find.text('Usuário ou senha inválidos.'), findsOneWidget);
    });

    testWidgets('login correto leva à lista de personagens', (tester) async {
      await abrirApp(tester);
      await tester.enterText(find.byType(TextFormField).at(0), 'marina');
      await tester.enterText(find.byType(TextFormField).at(1), 'senha123');
      await tester.tap(find.widgetWithText(FilledButton, 'Entrar'));
      await tester.pumpAndSettle();
      expect(find.text('Meus personagens'), findsOneWidget);
      expect(find.text('Lyra Alvorada'), findsOneWidget);
    });

    testWidgets('aba "Criar conta" mostra a escolha de perfil', (tester) async {
      await abrirApp(tester);
      expect(find.text('Perfil na mesa'), findsNothing);
      await tester.tap(find.text('Criar conta').first);
      await tester.pumpAndSettle();
      expect(find.text('Perfil na mesa'), findsOneWidget);
      expect(find.text('Mestre'), findsOneWidget);
    });
  });

  group('Personagens e ficha', () {
    testWidgets('com token salvo, entra direto na lista', (tester) async {
      await abrirApp(tester, tokenSalvo: 'token-antigo');
      expect(find.text('Meus personagens'), findsOneWidget);
      expect(find.text('43 / 45 PV'), findsOneWidget);
      expect(find.text('Nv. 6'), findsOneWidget);
    });

    testWidgets('ficha mostra PV, CA e atributos; dano chama a API e atualiza', (tester) async {
      final repo = FakePersonagensRepository();
      await abrirApp(tester, tokenSalvo: 'token', personagens: repo);

      await tester.tap(find.text('Lyra Alvorada'));
      await tester.pumpAndSettle();
      expect(find.text('Clérigo · Nível 6'), findsOneWidget);
      // O PV usa Text.rich (número grande + "/ máximo" menor): precisa de findRichText
      expect(find.text('43 / 45', findRichText: true), findsOneWidget);
      expect(find.text('18'), findsWidgets); // CA (e o valor de SAB)
      expect(find.text('SAB'), findsOneWidget);

      await tester.tap(find.widgetWithText(FilledButton, 'Dano'));
      await tester.pumpAndSettle();
      await tester.tap(find.widgetWithText(ActionChip, '5'));
      await tester.pumpAndSettle();

      expect(repo.deltasDePv, [-5]);
      expect(find.text('38 / 45', findRichText: true), findsOneWidget);
    });

    testWidgets('aba Perícias lista testes e perícias com valores', (tester) async {
      await abrirApp(tester, tokenSalvo: 'token');
      await tester.tap(find.text('Lyra Alvorada'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Perícias'));
      await tester.pumpAndSettle();
      expect(find.text('Testes de resistência'), findsOneWidget);
      await tester.scrollUntilVisible(find.text('Medicina'), 200);
      expect(find.text('Medicina'), findsOneWidget);
    });
  });

  group('Rolador e navegação', () {
    testWidgets('rola d20 pela barra inferior e mostra o resultado', (tester) async {
      final dados = FakeDadosRepository();
      await abrirApp(tester, tokenSalvo: 'token', dados: dados);

      await tester.tap(find.text('Dados'));
      await tester.pumpAndSettle();
      await tester.tap(find.text('d20'));
      await tester.pumpAndSettle();

      expect(dados.notacoes, ['1d20']);
      expect(find.text('2d6+3'), findsOneWidget); // resultado da fixture
      expect(find.text('11'), findsOneWidget);
    });

    testWidgets('sair volta para o login', (tester) async {
      await abrirApp(tester, tokenSalvo: 'token');
      await tester.tap(find.byTooltip('Sair'));
      await tester.pumpAndSettle();
      expect(find.widgetWithText(FilledButton, 'Entrar'), findsOneWidget);
    });
  });
}
