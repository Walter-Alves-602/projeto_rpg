-- Inventário estruturado, moedas e ajuste manual de CA.
-- A coluna `inventario` (JSONB) não muda: passa a guardar objetos em vez de strings,
-- e a entidade converte automaticamente o formato antigo ao ler.

ALTER TABLE personagens
    ADD COLUMN moedas    JSONB   NOT NULL DEFAULT '{}',
    ADD COLUMN ajuste_ca INTEGER NOT NULL DEFAULT 0;
