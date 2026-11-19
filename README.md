# Loqui

> Ultra-lightweight gaming voice and chat client for PC. Built for competitive gamers who need maximum FPS and minimum RAM/CPU overhead.

---

## ⚡ Por que Loqui?

O Discord é construído sobre Electron, consumindo tipicamente entre 600 MB e 1.5 GB de memória RAM e ciclos contínuos de CPU/GPU mesmo em segundo plano.

O **Loqui** adota uma abordagem de alto desempenho:

- **Core Nativo:** Rust com Tauri v2 (utilizando a WebView nativa do Windows/Linux).
- **Interface:** Svelte 5 (Runes) + TypeScript com compilação direta, sem sobrecarga de Virtual DOM.
- **Consumo de Memória:** ~35 MB a 50 MB de RAM (**até 30x mais leve que o Discord**).
- **Impacto em Jogos:** < 0.2% de uso de CPU, preservando a estabilidade de quadros (144+ FPS).
- **Áudio & VoIP:** Suporte a Push-to-Talk global, cancelamento de ruído leve e baixíssima latência.

---

## 🛠️ Tecnologias e Padrões

- **Desktop Framework:** [Tauri v2](https://tauri.app/) (Rust)
- **Frontend:** [Svelte 5](https://svelte.dev/) + [SvelteKit](https://kit.svelte.dev/)
- **Linguagem:** TypeScript (Strict mode)
- **Estilo de Código:** Clean Code & SOLID principles
- **Formatação:** Prettier (`.prettierrc`) com verificação rigorosa de acessibilidade e tipos

---

## 🚀 Como Executar

### Pré-requisitos

- [Node.js](https://nodejs.org/) (versão 20+)
- [Rust & Cargo](https://rustup.rs/)

### Instalação de dependências

```bash
npm install
```

### Modo de desenvolvimento (Navegador / Preview rápido)

```bash
npm run dev
```

### Modo de desenvolvimento (Aplicativo Nativo Desktop)

```bash
npm run tauri dev
```

### Checagem de código e formatação

```bash
npm run check
npm run format
```

### Build de produção

```bash
npm run build
npm run tauri build
```
