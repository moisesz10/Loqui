# Contribuindo com o Loqui

## Fluxo de Trabalho
1. Crie uma branch a partir de `main` (ex.: `feat/...`, `fix/...`, `security/...`).
2. Nunca commite segredos, arquivos `.env` reais, bancos `.db`/`.sqlite`, logs ou arquivos em `backend/uploads/`.
3. Alterações de schema do banco **devem** incluir migração Alembic versionada (`backend/alembic/versions/`) com `upgrade()` e `downgrade()`.

## Checklist Obrigatório antes de Abrir PR
- [ ] `npm run check` e `npm test` passando com 0 erros
- [ ] `npm audit --audit-level=high` com 0 vulnerabilidades
- [ ] `cd backend && uvx ruff check app tests alembic scripts` com 0 erros
- [ ] `cd backend && uvx bandit -r app -ll` com 0 issues
- [ ] `cd backend && ENV=test uv run pytest -v` com 100% dos testes aprovados
- [ ] `cd src-tauri && cargo fmt --check && cargo test --lib` aprovados
- [ ] Documentação atualizada caso novas rotas, variáveis de ambiente ou permissões tenham sido adicionadas
