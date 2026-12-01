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
| `RPG_DB_PATH` | `src/infrastructure/persistence/rpg_characters.db` | Caminho do banco SQLite (as tabelas são criadas automaticamente). |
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
| GET | `/catalogo/magias?classe=&nivel=` · `/catalogo/magias/{nome}` | Catálogo de magias (público) |
| GET | `/personagens` | Meus personagens (resumo) |
| POST | `/personagens` | Cria o personagem com atributos **base** e devolve a ficha |
| GET | `/personagens/{id}` | Ficha completa com os valores derivados |
| PATCH | `/personagens/{id}` | Atualiza `nome`, `pontos_de_vida_atual`, `pontos_de_vida_temporarios`, `pontos_de_experiencia`, `inventario`, `pericias_escolhidas` ou `anotacoes` |
| POST | `/personagens/{id}/pv` | `{"delta": -7}` causa dano, `{"delta": 5}` cura (limitado entre 0 e o máximo) |
| DELETE | `/personagens/{id}` | Exclui (só o dono) |
| POST | `/personagens/{id}/habilidades` | Adiciona uma habilidade extra |
| DELETE | `/personagens/{id}/habilidades/{nome}` | Remove uma habilidade extra |
| POST | `/personagens/{id}/pv-temporario` | `{"valor": 8}` concede PV temporário (não acumula: fica o maior) |
| POST | `/personagens/{id}/subir-nivel` | `{"metodo": "media"}` ou `"rolagem"`; devolve PV ganho e novas características |
| POST | `/personagens/{id}/descanso` | `{"tipo": "curto"}` ou `"longo"` |
| POST | `/personagens/{id}/magias` | Aprende uma magia do catálogo |
| DELETE | `/personagens/{id}/magias/{nome}` | Esquece uma magia |
| POST | `/personagens/{id}/magias/conjurar` | `{"nome": "Bola de Fogo", "circulo": 4}` gasta um espaço (truques não gastam) |
| GET / POST | `/mesas` | Minhas mesas / cria uma mesa (só quem tem papel de mestre) |
| GET | `/mesas/{id}` | Detalhes da mesa (só membros) |
| POST / DELETE | `/mesas/{id}/usuarios[/{usuario_id}]` | Adiciona/remove usuários (só mestres da mesa) |
| POST / DELETE | `/mesas/{id}/personagens[/{personagem_id}]` | Adiciona o próprio personagem / remove (dono ou mestre) |
| POST | `/dados/rolar` | `{"notacao": "1d20+5"}` devolve cada dado e o total |

### Regras de D&D 5e aplicadas na ficha

| Recurso | Regra |
|---|---|
| Criação | Bônus raciais somados aos atributos base; PV = máximo do dado de vida + mod. CON no 1º nível |
| Subir de nível | PV ganho = metade do dado + 1 (ou rolagem) + mod. CON, mínimo 1. Subida manual (permite progressão por marco); a ficha informa o XP do próximo nível |
| PV temporário | Absorve o dano primeiro; não acumula; cura não restaura; termina no descanso longo |
| Magias | Só magias da lista da classe e de um círculo que o personagem já conjura. Espaços pela tabela do livro: conjurador completo, meio-conjurador (Paladino/Patrulheiro, a partir do 2º nível, sem truques) e Magia de Pacto (Bruxo) |
| CD / ataque de magia | CD = 8 + proficiência + mod. do atributo de conjuração; ataque = proficiência + mod. |
| Descanso | Curto: Bruxo recupera os espaços. Longo: PV cheio, todos os espaços, PV temporário zerado |

Simplificações conscientes: não há limite de magias conhecidas/preparadas por classe, dados de vida para cura
em descanso curto, armaduras nem subclasses conjuradoras (Cavaleiro Arcano, Trapaceiro Arcano). O catálogo
de magias em `spells_data.py` traz apenas exemplos e pode ser ampliado.

### Regras de acesso

| Ação | Quem pode |
|---|---|
| Ver uma mesa | membros (mestres e jogadores) |
| Gerenciar usuários da mesa | mestres **daquela** mesa |
| Ver a ficha | o dono e os membros de uma mesa em que o personagem está |
| Alterar a ficha | o dono e os mestres de uma mesa em que o personagem está |
| Excluir o personagem | o dono |

## Arquitetura hexagonal (Ports and Adapters)

O núcleo da aplicação (domínio e casos de uso) não conhece HTTP, banco de dados nem bibliotecas
de criptografia. Ele define **portas** (interfaces) e o mundo externo se conecta a ele por
**adaptadores**. Trocar o SQLite por Postgres, ou a API REST por uma CLI, não exige mudar uma linha do núcleo.

```mermaid
flowchart LR
    subgraph entrada["Adaptadores de entrada (driving)"]
        API["API REST<br/>FastAPI · api/"]
        TESTES["Testes de unidade<br/>tests/unit"]
    end

    subgraph hexagono["Núcleo"]
        subgraph app["Aplicação · src/application"]
            UC["Casos de uso<br/>(portas de entrada)"]
            DTO["DTOs"]
        end
        subgraph dom["Domínio · src/domain"]
            ENT["Entidades<br/>Personagem, Mesa, Raca, Classe..."]
            SRV["Serviços<br/>DiceRoller"]
            PORTAS["Portas de saída<br/>RepositoryPorts, HashSenhaPort"]
        end
    end

    subgraph saida["Adaptadores de saída (driven) · src/infrastructure"]
        SQL["SQLite"]
        MEM["Em memória"]
        ARQ["Arquivos de dados<br/>raças, classes, perícias"]
        BCR["bcrypt"]
    end

    API --> UC
    TESTES --> UC
    UC --> ENT
    UC --> PORTAS
    SQL -. implementa .-> PORTAS
    MEM -. implementa .-> PORTAS
    ARQ -. implementa .-> PORTAS
    BCR -. implementa .-> PORTAS
```

| Camada | Pasta | Responsabilidade | Pode depender de |
|---|---|---|---|
| **Domínio** | `src/domain/models` | Entidades e objetos de valor com as regras de D&D: bônus racial (`Raca`), PV por nível e validação de perícias (`Classe`), valores derivados e alterações da ficha (`Personagem`), pertencimento (`Mesa`) | nada além de Python e Pydantic |
| | `src/domain/ports` | **Portas de saída**: o que o núcleo precisa do mundo externo (repositórios, hash de senha) | domínio |
| | `src/domain/services` | Serviços de domínio sem estado (`DiceRoller`) | domínio |
| | `src/domain/exceptions.py` | `RecursoNaoEncontrado`, `DadosInvalidos`, `AcessoNegado` | — |
| **Aplicação** | `src/application/use_cases` | **Portas de entrada**: orquestram entidades e portas; aplicam as regras de permissão | domínio |
| | `src/application/dto.py` | Contratos de entrada e saída dos casos de uso (`DadosNovoPersonagem`, `FichaPersonagem`...) | domínio |
| **Infraestrutura** | `src/infrastructure/adapters/database` | Repositórios SQLite | domínio |
| | `src/infrastructure/adapters/memory` | Repositórios em memória (testes) | domínio |
| | `src/infrastructure/adapters/data_files` | Raças, classes e perícias a partir de dados estáticos | domínio |
| | `src/infrastructure/adapters/security` | Hash de senha com bcrypt | domínio |
| | `src/infrastructure/persistence` | Conexão e criação das tabelas SQLite | — |
| **Entrada** | `api/` | Rotas, schemas JSON, JWT e tradução de exceções de domínio em HTTP | aplicação |
| | `api/dependencies.py` | **Raiz de composição**: único ponto que instancia os adaptadores concretos e os injeta nos casos de uso | tudo |

### Decisões

- **Pydantic no domínio:** as entidades usam Pydantic pela validação e serialização. É uma dependência de
  biblioteca, não de infraestrutura (não faz I/O), e foi aceita para evitar duplicar modelos.
- **Casos de uso como portas de entrada:** cada classe em `use_cases` é a interface pública do núcleo. Os
  adaptadores de entrada recebem DTOs e entidades e nunca acessam repositórios diretamente.
- **Regras nas entidades, orquestração nos casos de uso:** "PV não passa do máximo" é do `Personagem`;
  "só o mestre da mesa pode editar" é do caso de uso, porque depende de consultar outras entidades.

### Garantia automática

[`tests/unit/test_arquitetura.py`](tests/unit/test_arquitetura.py) analisa os imports e **falha se uma
camada depender de outra proibida**. Por exemplo: o domínio importar `sqlite3`, a aplicação importar a
infraestrutura ou uma rota da API acessar um repositório diretamente.

## Testes

```bash
pytest                    # tudo
pytest tests/unit         # domínio + casos de uso com adaptadores em memória (sem banco, sem HTTP)
pytest tests/integration  # API completa com SQLite temporário
```

Os testes de unidade montam os casos de uso com os adaptadores **em memória** e um hash falso. É o mesmo
código que roda em produção com SQLite e bcrypt, o que demonstra na prática o desacoplamento das portas.
