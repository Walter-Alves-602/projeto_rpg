# Grimório 5e — App Android (Flutter)

Ficha digital de D&D 5e para usar **durante a sessão ao vivo**. Consome a API deste repositório
(`/api/v1`), publicada em <https://projeto-rpg-api.onrender.com>. O visual segue o design em
[`docs/design/grimorio-5e.html`](../docs/design/grimorio-5e.html).

## Executando

Pré-requisitos: Flutter 3.50+ e Android SDK (`flutter doctor` sem erros na seção Android).

```bash
cd app
flutter pub get
flutter run                                              # usa a API de produção
flutter run --dart-define=API_URL=http://10.0.2.2:8000   # API local, no emulador Android
```

No emulador Android, `10.0.2.2` aponta para o computador. HTTP sem TLS só é liberado no build de debug.

```bash
flutter analyze   # análise estática
flutter test      # testes (não acessam a internet)
```

## Arquitetura

Organização por funcionalidade (`features/`), com as mesmas ideias da API: as telas dependem de
**interfaces** de repositório, e a implementação concreta é escolhida num só lugar (os providers).

```
lib/
├── main.dart                 # ProviderScope + MaterialApp.router
├── app/
│   ├── router.dart           # rotas (go_router) e redirecionamento login <-> área logada
│   └── shell_page.dart       # cabeçalho + barra inferior (Personagens | Dados | Mesas)
├── core/
│   ├── config.dart           # URL da API (--dart-define) e timeouts
│   ├── providers.dart        # composition root: TokenStorage e ApiClient
│   ├── api/                  # ApiClient (dio + token) e ApiException (mensagens da API)
│   ├── storage/              # TokenStorage: seguro (Keystore) ou em memória (testes)
│   ├── theme/                # tokens do design (cores, espaços, raios) e ThemeData
│   └── widgets/              # componentes reaproveitados (barra de PV, abas, estados)
└── features/
    ├── auth/                 # login, cadastro e sessão
    ├── personagens/          # lista e ficha (abas Geral e Perícias)
    └── dados/                # rolador de dados
```

Cada funcionalidade tem até quatro camadas:

| Pasta | Responsabilidade |
|---|---|
| `models/` | Objetos com `fromJson`, espelhando os schemas da API |
| `data/` | Interface do repositório + implementação que chama a API |
| `application/` | Estado (Riverpod): controllers que chamam o repositório |
| `presentation/` | Telas e widgets |

### Decisões

- **As regras de D&D ficam no servidor.** CA, modificadores, perícias e efeito do dano no PV temporário
  vêm prontos da API; o app só exibe. Toda ação devolve a ficha completa, que substitui o estado.
- **Riverpod** para estado e injeção de dependências: os testes trocam os repositórios por dublês com
  `ProviderScope(overrides: ...)`, sem mudar o código das telas.
- **Material UI**: no Flutter 3.50 o Material saiu do framework para o pacote `material_ui`.
- **Primeira requisição lenta:** o servidor gratuito dorme. O timeout é de 75 s, e a tela de login avisa.

## Testes

| Arquivo | O que cobre |
|---|---|
| `test/models_test.dart` | Parse do JSON **real** da API (fixtures em `test/fixtures`, capturadas da API) e mensagens de erro |
| `test/sessao_controller_test.dart` | Sessão: restaurar com token, token expirado, entrar, sair |
| `test/fluxos_app_test.dart` | App inteiro com o roteador: login, lista, ficha (dano), perícias, rolador, sair |

## Situação

| Tela do design | Status |
|---|---|
| 1. Login e cadastro | ✅ |
| 2. Meus personagens | ✅ (retratos substituídos pelas iniciais) |
| 4. Ficha – Geral | ✅ dano, cura, PV temporário |
| 5. Ficha – Perícias e resistências | ✅ |
| 9. Rolador de dados | ✅ |
| 3. Criar personagem, 6. Magias, 7. Mochila, 8. Subir de nível/descanso, 10. Mesas | próximas etapas |
