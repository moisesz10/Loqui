-- Loqui: Configuração de Privilégios Mínimos (Principle of Least Privilege) para PostgreSQL
-- Execute este script como superusuário/admin do banco durante o provisionamento inicial.
-- Separa o papel de migração (DDL) do papel de execução da aplicação (somente DML).
--
-- Substitua as senhas abaixo antes de executar em produção.

-- 1. Revoga permissões públicas padrão no schema public
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE ALL ON DATABASE loqui FROM PUBLIC;

-- 2. Papel dedicado exclusivamente para migrações de schema (DDL) — NÃO usar em runtime
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'loqui_migrator') THEN
        CREATE ROLE loqui_migrator LOGIN PASSWORD 'TROQUE_SENHA_MIGRADOR_FORTE' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE loqui TO loqui_migrator;
GRANT USAGE, CREATE ON SCHEMA public TO loqui_migrator;

-- 3. Papel de runtime da API FastAPI (DATABASE_URL da aplicação) — SOMENTE DML (SELECT, INSERT, UPDATE, DELETE)
--    Sem CREATE, ALTER, DROP, TRUNCATE, TRIGGER ou REFERENCES.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'loqui_app') THEN
        CREATE ROLE loqui_app LOGIN PASSWORD 'TROQUE_SENHA_APP_FORTE' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
    END IF;
END
$$;

GRANT CONNECT ON DATABASE loqui TO loqui_app;
GRANT USAGE ON SCHEMA public TO loqui_app;

-- Permissões nas tabelas existentes
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO loqui_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO loqui_app;

-- Permissões padrão para futuras tabelas criadas pelo loqui_migrator
ALTER DEFAULT PRIVILEGES FOR ROLE loqui_migrator IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO loqui_app;
ALTER DEFAULT PRIVILEGES FOR ROLE loqui_migrator IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO loqui_app;
