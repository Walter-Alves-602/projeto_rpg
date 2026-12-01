# Contribuindo

## Antes de abrir um pull request

Rode `pytest` localmente. O CI (GitHub Actions) roda os mesmos testes e o build do Docker em todo pull request,
e o merge só deve acontecer com ele verde.

## Padrão de mensagens de commit

O projeto segue o [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/),
com a descrição em **português**.

```
<tipo>(<escopo>)!: <descrição>

<corpo opcional>

<rodapé opcional>
```

### Regras

- **Descrição:** no imperativo ("adiciona", "corrige", "remove"), em minúscula, sem ponto final, até 72 caracteres.
- **Corpo:** explica *o que* mudou e *por quê*. Deixe uma linha em branco depois do título e quebre as linhas em cerca de 72 colunas.
- **Mudança incompatível:** coloque `!` depois do tipo/escopo e descreva a mudança no rodapé, em `BREAKING CHANGE:`.
- **Um assunto por commit:** se a descrição precisar de "e", considere dividir o commit.

### Tipos

| Tipo | Uso |
|---|---|
| `feat` | nova funcionalidade |
| `fix` | correção de bug |
| `refactor` | mudança de código sem alterar comportamento |
| `perf` | melhoria de desempenho |
| `test` | adiciona ou corrige testes |
| `docs` | somente documentação |
| `style` | formatação, sem mudança de lógica |
| `build` | dependências, `requirements.txt`, empacotamento |
| `ci` | pipelines de integração contínua |
| `chore` | tarefas diversas (`.gitignore`, configurações) |
| `revert` | reverte um commit anterior |

### Escopos sugeridos

`domain`, `app` (casos de uso), `infra`, `db`, `api`, `deps`, `tests`, `docs`.
O escopo é opcional.

### Exemplos

```
feat(api): adiciona rota para criar mesa
fix(domain): corrige cálculo de PV por nível
build(deps): remove dependências do Flet
refactor(app)!: move regras de permissão para os casos de uso

BREAKING CHANGE: rotas de remoção passaram de GET para POST.
```

### Template no editor

O repositório tem um template em [`.gitmessage`](.gitmessage). Para usá-lo no `git commit`:

```bash
git config commit.template .gitmessage
```
