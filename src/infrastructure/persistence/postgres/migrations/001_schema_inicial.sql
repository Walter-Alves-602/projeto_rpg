-- Schema inicial do banco PostgreSQL.
-- Migrações são aplicadas em ordem pelo nome do arquivo e registradas em `schema_migrations`.
-- Nunca altere um arquivo já aplicado em produção: crie um novo (002_..., 003_...).

CREATE TABLE usuarios (
    id              TEXT PRIMARY KEY,
    username        TEXT NOT NULL UNIQUE,
    hashed_password TEXT NOT NULL,
    papel           TEXT NOT NULL CHECK (papel IN ('jogador', 'mestre'))
);

-- Listas e dicionários da ficha ficam em JSONB: são sempre lidos junto com o personagem
-- e não precisam de consultas por conteúdo, então tabelas separadas não compensariam.
CREATE TABLE personagens (
    id                          TEXT PRIMARY KEY,
    nome                        TEXT NOT NULL,
    jogador                     TEXT NOT NULL,  -- id do usuário dono (sem FK, igual aos outros adaptadores)
    raca_nome                   TEXT NOT NULL,
    classe_nome                 TEXT NOT NULL,
    nivel                       INTEGER NOT NULL CHECK (nivel BETWEEN 1 AND 20),
    pontos_de_experiencia       INTEGER NOT NULL DEFAULT 0,
    forca                       INTEGER NOT NULL,
    destreza                    INTEGER NOT NULL,
    constituicao                INTEGER NOT NULL,
    inteligencia                INTEGER NOT NULL,
    sabedoria                   INTEGER NOT NULL,
    carisma                     INTEGER NOT NULL,
    pontos_de_vida_max          INTEGER NOT NULL,
    pontos_de_vida_atual        INTEGER NOT NULL,
    pontos_de_vida_temporarios  INTEGER NOT NULL DEFAULT 0,
    deslocamento                REAL NOT NULL,
    anotacoes                   TEXT NOT NULL DEFAULT '',
    habilidades_raciais         JSONB NOT NULL DEFAULT '[]',
    habilidades_extras          JSONB NOT NULL DEFAULT '[]',
    proficiencias_armas         JSONB NOT NULL DEFAULT '[]',
    proficiencias_armaduras     JSONB NOT NULL DEFAULT '[]',
    testes_de_resistencia       JSONB NOT NULL DEFAULT '[]',
    pericias_escolhidas         JSONB NOT NULL DEFAULT '[]',
    inventario                  JSONB NOT NULL DEFAULT '[]',
    linguas                     JSONB NOT NULL DEFAULT '[]',
    ferramentas                 JSONB NOT NULL DEFAULT '[]',
    magias_conhecidas           JSONB NOT NULL DEFAULT '[]',
    espacos_de_magia_usados     JSONB NOT NULL DEFAULT '{}'
);
CREATE INDEX idx_personagens_jogador ON personagens (jogador);

CREATE TABLE mesas (
    id        TEXT PRIMARY KEY,
    nome      TEXT NOT NULL,
    descricao TEXT NOT NULL DEFAULT ''
);

-- `seq` preserva a ordem de inserção (o Postgres não garante ordem sem ORDER BY).
-- ON DELETE CASCADE: apagar uma mesa, usuário ou personagem remove as associações junto.
CREATE TABLE mesas_usuarios (
    seq        BIGINT GENERATED ALWAYS AS IDENTITY,
    mesa_id    TEXT NOT NULL REFERENCES mesas (id) ON DELETE CASCADE,
    usuario_id TEXT NOT NULL REFERENCES usuarios (id) ON DELETE CASCADE,
    papel      TEXT NOT NULL CHECK (papel IN ('jogador', 'mestre')),
    PRIMARY KEY (mesa_id, usuario_id)
);
CREATE INDEX idx_mesas_usuarios_usuario ON mesas_usuarios (usuario_id);

CREATE TABLE mesas_personagens (
    seq           BIGINT GENERATED ALWAYS AS IDENTITY,
    mesa_id       TEXT NOT NULL REFERENCES mesas (id) ON DELETE CASCADE,
    personagem_id TEXT NOT NULL REFERENCES personagens (id) ON DELETE CASCADE,
    PRIMARY KEY (mesa_id, personagem_id)
);
CREATE INDEX idx_mesas_personagens_personagem ON mesas_personagens (personagem_id);
