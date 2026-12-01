import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../features/auth/application/sessao_controller.dart';
import '../features/auth/models/usuario.dart';
import '../features/auth/presentation/login_page.dart';
import '../features/dados/presentation/rolador_page.dart';
import '../features/personagens/presentation/ficha_page.dart';
import '../features/personagens/presentation/meus_personagens_page.dart';
import 'shell_page.dart';

/// Rotas do app.
///
/// O `redirect` centraliza a regra de acesso: sem sessão, qualquer rota leva ao login;
/// com sessão, o login leva à lista de personagens. Como o roteador "escuta" a sessão
/// (`refreshListenable`), entrar e sair já redirecionam sozinhos.
final routerProvider = Provider<GoRouter>((ref) {
  final sessao = ValueNotifier<AsyncValue<Usuario?>>(ref.read(sessaoProvider));
  ref.listen(sessaoProvider, (_, novo) => sessao.value = novo);
  ref.onDispose(sessao.dispose);

  return GoRouter(
    initialLocation: '/personagens',
    refreshListenable: sessao,
    redirect: (context, state) {
      final s = sessao.value;
      final rota = state.matchedLocation;
      if (s.isLoading && !s.hasValue) return rota == '/carregando' ? null : '/carregando';

      final logado = s.value != null;
      if (!logado) return rota == '/login' ? null : '/login';
      if (rota == '/login' || rota == '/carregando') return '/personagens';
      return null;
    },
    routes: [
      GoRoute(path: '/carregando', builder: (_, _) => const _Carregando()),
      GoRoute(path: '/login', builder: (_, _) => const LoginPage()),
      // A ficha abre em tela cheia, por cima da barra de navegação
      GoRoute(
        path: '/personagens/:id',
        builder: (_, state) => FichaPage(personagemId: state.pathParameters['id']!),
      ),
      StatefulShellRoute.indexedStack(
        builder: (_, _, navegacao) => ShellPage(navegacao: navegacao),
        branches: [
          StatefulShellBranch(routes: [
            GoRoute(path: '/personagens', builder: (_, _) => const MeusPersonagensPage()),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/dados', builder: (_, _) => const RoladorPage()),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/mesas', builder: (_, _) => const EmConstrucaoPage(titulo: 'Mesas')),
          ]),
        ],
      ),
    ],
  );
});

class _Carregando extends StatelessWidget {
  const _Carregando();

  @override
  Widget build(BuildContext context) => const Scaffold(body: Center(child: CircularProgressIndicator()));
}
