# Contribuindo com o Loqui

Obrigado pelo interesse em contribuir com o **Loqui**! Este guia resume como configurar o ambiente, rodar os testes e abrir um Pull Request limpo.

## Pré-requisitos

- **Node.js** `>= 22.17` (recomendado v24) e `npm`
- **Python** `>= 3.12` e [`uv`](https://docs.astral.sh/uv/)
- **Rust** (`stable`) — necessário apenas se você for alterar `src-tauri/`

## Rodando localmente

```bash
# 1. Instalar dependências do frontend
npm install

# 2. Subir o backend FastAPI (em outro terminal)
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000

# 3. Subir o frontend Web (Vite)
npm run dev
```

Para testar o aplicativo Desktop nativo (Tauri 2):

```bash
npm run tauri dev
```

## Validações antes de abrir um PR

Antes de enviar seu Pull Request, garanta que todas as checagens passem localmente:

```bash
# Frontend
npm run check
npm test
npm run format:check

# Backend (dentro de backend/)
ENV=test uv run pytest -q
uvx ruff check app
uvx bandit -r app -ll

# Desktop Rust (dentro de src-tauri/)
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test --lib
```

## Padrão de Commits e Pull Requests

- Use commits descritivos no estilo **Conventional Commits** (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`).
- Crie sempre uma branch a partir da `main` (ex.: `feat/push-to-talk` ou `fix/audio-mute`).
- Mantenha cada PR focado em uma mudança clara e preencha o template de Pull Request.
- Nunca inclua segredos, tokens, arquivos `.env` ou dados pessoais de usuários.

## Dúvidas ou sugestões

Abra uma [Issue](https://github.com/moisesz10/Loqui/issues) ou fale conosco em **contato.loquichat@gmail.com**.
