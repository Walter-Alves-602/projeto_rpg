# Gerenciador de Personagens D&D

Gerenciador simplificado de personagens e mesas de Dungeons & Dragons 5ª Edição, escrito em Python.
O backend é uma aplicação [FastAPI](https://fastapi.tiangolo.com/) com páginas HTML (Jinja2) e
persistência em SQLite. A camada de interface é independente do domínio e pode ser substituída.

## Funcionalidades

* **Usuários:** registro, login e logout com sessão assinada (cookie `session`).
* **Personagens:**
    * criação com nome, raça, classe, nível e atributos base (os bônus raciais são aplicados automaticamente);
    * PV calculados pelo dado de vida da classe, nível e Constituição;
    * ficha com atributos, modificadores, perícias, bônus de proficiência, CA (sem armadura), iniciativa e habilidades;
    * habilidades extras personalizadas.
* **Mesas:**
    * criadas por usuários com papel de mestre;
    * mestres da mesa adicionam e removem usuários;
    * jogadores adicionam os próprios personagens; o dono do personagem ou um mestre da mesa podem removê-lo.

### Regras de acesso

| Ação | Quem pode |
|---|---|
| Ver uma mesa | membros da mesa (mestres e jogadores) |
| Adicionar/remover usuários da mesa | mestres **daquela** mesa |
| Ver a ficha de um personagem | o dono e membros de uma mesa em que o personagem está |
| Alterar a ficha | o dono e mestres de uma mesa em que o personagem está |

## Arquitetura

Camadas inspiradas em Clean Architecture / Ports and Adapters:

* **Domain (`src/domain/`)** — modelos (`Usuario`, `Mesa`, `Personagem`, `Arma`), portas (interfaces de repositório),
  serviços (`AutenticacaoService`, `DiceRoller`) e exceções de domínio.
* **Application (`src/application/`)** — casos de uso (`GerenciarPersonagemUseCase`, `GerenciarMesaUseCase`),
  incluindo as regras de permissão.
* **Infrastructure (`src/infrastructure/`)** — adaptadores: SQLite e arquivos de dados estáticos (raças, classes,
  magias, armas, perícias).
* **Persistence (`src/persistence/`)** — conexão e criação das tabelas SQLite.
* **Web (`webapi/`)** — rotas FastAPI, templates e arquivos estáticos.

## Configuração e execução

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
python main.py            # ou: uvicorn webapi.main:app --reload
```

Acesse <http://127.0.0.1:8000/login>.

### Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `SECRET_KEY` | chave aleatória a cada execução | Chave que assina o cookie de sessão. **Defina em produção**, senão todos são deslogados ao reiniciar. |
| `SESSION_HTTPS_ONLY` | `false` | `true` para enviar o cookie de sessão apenas via HTTPS. |
| `RPG_DB_PATH` | `src/persistence/rpg_characters.db` | Caminho do banco SQLite (as tabelas são criadas automaticamente). |
| `HOST` / `PORT` / `RELOAD` | `127.0.0.1` / `8000` / `false` | Usadas pelo `main.py`. |

## Testes

```bash
pytest
```

Os testes usam um banco temporário e não tocam no banco local.
