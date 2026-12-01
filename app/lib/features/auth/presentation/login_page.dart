import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_exception.dart';
import '../../../core/theme/tokens.dart';
import '../../../core/widgets/seletor_segmentado.dart';
import '../application/sessao_controller.dart';
import '../models/usuario.dart';

/// Tela 1 do design: login e cadastro na mesma tela, alternados por abas.
/// Após o sucesso não navegamos manualmente: o roteador reage à mudança da sessão.
class LoginPage extends ConsumerStatefulWidget {
  const LoginPage({super.key});

  @override
  ConsumerState<LoginPage> createState() => _LoginPageState();
}

class _LoginPageState extends ConsumerState<LoginPage> {
  final _form = GlobalKey<FormState>();
  final _usuario = TextEditingController();
  final _senha = TextEditingController();
  bool _cadastro = false;
  Papel _papel = Papel.jogador;
  bool _enviando = false;
  String? _erro;

  @override
  void dispose() {
    _usuario.dispose();
    _senha.dispose();
    super.dispose();
  }

  Future<void> _enviar() async {
    if (!_form.currentState!.validate()) return;
    setState(() {
      _enviando = true;
      _erro = null;
    });
    final sessao = ref.read(sessaoProvider.notifier);
    try {
      _cadastro
          ? await sessao.cadastrar(_usuario.text, _senha.text, _papel)
          : await sessao.entrar(_usuario.text, _senha.text);
    } on ApiException catch (e) {
      setState(() => _erro = e.mensagem);
    } finally {
      if (mounted) setState(() => _enviando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(Espaco.pageMargin),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 448),
              child: Form(
                key: _form,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  spacing: Espaco.gutterLg,
                  children: [
                    const _Cabecalho(),
                    SeletorSegmentado<bool>(
                      opcoes: const {false: 'Entrar', true: 'Criar conta'},
                      selecionado: _cadastro,
                      aoSelecionar: (v) => setState(() {
                        _cadastro = v;
                        _erro = null;
                      }),
                    ),
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(Espaco.gutterLg),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          spacing: Espaco.gutterLg,
                          children: [
                            _Campo(
                              rotulo: 'Usuário',
                              child: TextFormField(
                                controller: _usuario,
                                autofillHints: const [AutofillHints.username],
                                decoration: const InputDecoration(
                                  hintText: 'seu.nome.rpg',
                                  prefixIcon: Icon(Icons.person_outline),
                                ),
                                validator: (v) => (v == null || v.trim().length < 3) ? 'Mínimo de 3 caracteres' : null,
                              ),
                            ),
                            _Campo(
                              rotulo: 'Senha',
                              child: TextFormField(
                                controller: _senha,
                                obscureText: true,
                                autofillHints: const [AutofillHints.password],
                                decoration: const InputDecoration(
                                  hintText: 'Sua senha',
                                  prefixIcon: Icon(Icons.lock_outline),
                                ),
                                validator: (v) => (v == null || v.length < 6) ? 'Mínimo de 6 caracteres' : null,
                                onFieldSubmitted: (_) => _enviar(),
                              ),
                            ),
                            if (_cadastro)
                              _Campo(
                                rotulo: 'Perfil na mesa',
                                child: _SeletorPapel(
                                  papel: _papel,
                                  aoMudar: (p) => setState(() => _papel = p),
                                ),
                              ),
                            if (_erro != null)
                              Text(_erro!, style: textos.bodyMedium?.copyWith(color: Cores.error)),
                            FilledButton(
                              onPressed: _enviando ? null : _enviar,
                              child: _enviando
                                  ? const SizedBox.square(dimension: 20, child: CircularProgressIndicator(strokeWidth: 2))
                                  : Text(_cadastro ? 'Criar conta' : 'Entrar'),
                            ),
                          ],
                        ),
                      ),
                    ),
                    if (_enviando)
                      Text(
                        'A primeira conexão do dia pode levar até 1 minuto enquanto o servidor acorda.',
                        textAlign: TextAlign.center,
                        style: textos.labelSmall?.copyWith(color: Cores.onSurfaceVariant),
                      ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _Cabecalho extends StatelessWidget {
  const _Cabecalho();

  @override
  Widget build(BuildContext context) {
    final textos = Theme.of(context).textTheme;
    return Column(
      spacing: Espaco.gutterMd,
      children: [
        Container(
          width: 96,
          height: 96,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            color: Cores.surfaceContainerLow,
            border: Border.all(color: Cores.secondary.withValues(alpha: 0.5), width: 2),
          ),
          child: const Icon(Icons.auto_stories, size: 44, color: Cores.secondary),
        ),
        Text('Grimório 5e', style: textos.displaySmall?.copyWith(color: Cores.secondary)),
        Text(
          'Sua ficha digital para sessões presenciais de D&D 5ª edição',
          textAlign: TextAlign.center,
          style: textos.bodyMedium?.copyWith(color: Cores.onSurfaceVariant),
        ),
      ],
    );
  }
}

class _Campo extends StatelessWidget {
  const _Campo({required this.rotulo, required this.child});

  final String rotulo;
  final Widget child;

  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        spacing: Espaco.gutterXs,
        children: [Text(rotulo, style: Theme.of(context).textTheme.labelLarge), child],
      );
}

class _SeletorPapel extends StatelessWidget {
  const _SeletorPapel({required this.papel, required this.aoMudar});

  final Papel papel;
  final ValueChanged<Papel> aoMudar;

  @override
  Widget build(BuildContext context) {
    Widget opcao(Papel p, IconData icone) {
      final ativo = p == papel;
      return Expanded(
        child: OutlinedButton.icon(
          onPressed: () => aoMudar(p),
          icon: Icon(icone),
          label: Text(p.rotulo),
          style: OutlinedButton.styleFrom(
            backgroundColor: ativo ? Cores.primaryContainer : Cores.surfaceContainerLow,
            foregroundColor: ativo ? Cores.onPrimaryContainer : Cores.onSurfaceVariant,
            side: BorderSide(color: ativo ? Cores.secondary : Cores.outlineVariant),
          ),
        ),
      );
    }

    return Row(
      spacing: Espaco.gutterMd,
      children: [opcao(Papel.jogador, Icons.shield_outlined), opcao(Papel.mestre, Icons.auto_stories_outlined)],
    );
  }
}
