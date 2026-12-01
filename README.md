# RPG — Ficha Digital D&D 5e (API)

Backend de uma ficha digital de Dungeons & Dragons 5ª Edição, para usar **durante a sessão ao vivo**.
É uma API REST em [FastAPI](https://fastapi.tiangolo.com/) com persistência em SQLite, pensada para ser
consumida por um app Android (Flutter), mas independente de qualquer interface.

O servidor aplica as regras do sistema: bônus raciais, PV por nível, modificadores, proficiência, perícias,
testes de resistência, CA e iniciativa. O app só exibe e envia as alterações.

## Executando

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux/macOS

pip install -r requirements.txt
python main.py                  # ou: uvicorn api.main:app --reload
```

- Documentação interativa (Swagger): <http://127.0.0.1:8000/docs>
- Esquema OpenAPI (para gerar o cliente do app): <http://127.0.0.1:8000/openapi.json>

> Para acessar do celular ou do emulador na mesma rede, rode com `HOST=0.0.0.0`.
> No emulador Android, o computador fica acessível em `http://10.0.2.2:8000`.

### Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `SECRET_KEY` | aleatória a cada execução | Assina os tokens JWT. **Defina em produção**, senão todos são deslogados ao reiniciar. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `10080` (7 dias) | Validade do token. |
| `RPG_DB_PATH` | `src/persistence/rpg_characters.db` | Caminho do banco SQLite (as tabelas são criadas automaticamente). |
| `CORS_ORIGINS` | vazio | Origens liberadas, separadas por vírgula. Só é necessário para clientes web (ex.: Flutter Web). |
| `HOST` / `PORT` / `RELOAD` | `127.0.0.1` / `8000` / `false` | Usadas pelo `main.py`. |

## Autenticação

1. `POST /api/v1/auth/register` ou `POST /api/v1/auth/login` devolvem `{access_token, token_type, usuario}`.
2. Envie o token em todas as rotas protegidas: `Authorization: Bearer <access_token>`.

Os erros seguem o formato `{"detail": "mensagem"}` com os códigos `400` (regra de negócio), `401` (sem token
ou token inválido), `403` (sem permissão), `404` (não encontrado) e `422` (formato inválido).

## Endpoints (`/api/v1`)

| Método | Rota | Descrição |
|---|---|---|
| POST | `/auth/register` | Cria a conta (`papel`: `jogador` ou `mestre`) e devolve o token |
| POST | `/auth/login` | Login, devolve o token |
| GET | `/usuarios/me` | Usuário autenticado |
| GET | `/catalogo/racas` · `/catalogo/classes` · `/catalogo/classes/{nome}` · `/catalogo/pericias` | Dados das regras (público) |
| GET | `/personagens` | Meus personagens (resumo) |
| POST | `/personagens` | Cria o personagem com atributos **base** e devolve a ficha |
| GET | `/personagens/{id}` | Ficha completa com os valores derivados |
| PATCH | `/personagens/{id}` | Atualiza `nome`, `pontos_de_vida_atual`, `pontos_de_experiencia`, `inventario` ou `pericias_escolhidas` |
| POST | `/personagens/{id}/pv` | `{"delta": -7}` causa dano, `{"delta": 5}` cura (limitado entre 0 e o máximo) |
| DELETE | `/personagens/{id}` | Exclui (só o dono) |
| POST | `/personagens/{id}/habilidades` | Adiciona uma habilidade extra |
| DELETE | `/personagens/{id}/habilidades/{nome}` | Remove uma habilidade extra |
| GET / POST | `/mesas` | Minhas mesas / cria uma mesa (só quem tem papel de mestre) |
| GET | `/mesas/{id}` | Detalhes da mesa (só membros) |
| POST / DELETE | `/mesas/{id}/usuarios[/{usuario_id}]` | Adiciona/remove usuários (só mestres da mesa) |
| POST / DELETE | `/mesas/{id}/personagens[/{personagem_id}]` | Adiciona o próprio personagem / remove (dono ou mestre) |
| POST | `/dados/rolar` | `{"notacao": "1d20+5"}` devolve cada dado e o total |

### Regras de acesso

| Ação | Quem pode |
|---|---|
| Ver uma mesa | membros (mestres e jogadores) |
| Gerenciar usuários da mesa | mestres **daquela** mesa |
| Ver a ficha | o dono e os membros de uma mesa em que o personagem está |
| Alterar a ficha | o dono e os mestres de uma mesa em que o personagem está |
| Excluir o personagem | o dono |

## Arquitetura

Camadas inspiradas em Clean Architecture / Ports and Adapters:

* **Domain (`src/domain/`)** — modelos, portas (interfaces de repositório), serviços (`AutenticacaoService`,
  `DiceRoller`) e exceções de domínio.
* **Application (`src/application/`)** — casos de uso (`GerenciarPersonagemUseCase`, `GerenciarMesaUseCase`),
  com as regras do jogo e as permissões.
* **Infrastructure (`src/infrastructure/`)** — adaptadores SQLite e dados estáticos (raças, classes, perícias,
  magias, armas).
* **Persistence (`src/persistence/`)** — conexão e criação das tabelas.
* **API (`api/`)** — rotas FastAPI, schemas (contrato JSON), autenticação JWT.

## Testes

```bash
pytest
```

Os testes usam um banco temporário.
