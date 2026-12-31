# Changelog — Loqui

## [0.1.3] — 2026-12-31

### Desktop & Distribution

- Unified official releases, download links, and the Auto-Updater endpoint (`latest.json`) directly in the public `moisesz10/Loqui` repository.
- Kept the legacy `moisesz10/loqui-releases` repository intact with a `v0.1.3` bridge release so existing `v0.1.2` users migrate transparently via Auto-Update.
- Hardened the Desktop CSP (`src-tauri/tauri.conf.json`) to restrict connections and media strictly to official Loqui domains.
- Updated npm, Python (`uv.lock`), and Rust (Tauri `2.13.1`) dependencies with 0 known vulnerabilities.

## [0.1.2] — 2026-12-22

### Desktop

- Replaced default Tauri icons with the official Loqui logo across System Tray, taskbar, and Windows/Linux installers.
- Added a custom dark frameless title bar (`DesktopTitleBar.svelte`) removing the native white OS bar.
- Added in-app signed Auto-Updater UI and native OS DM notifications (`tauri-plugin-notification`).

## [0.1.0] — Initial Public Release

- Core real-time platform built with Svelte 5, SvelteKit 3, Tauri 2 (Rust), FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis, and WebRTC Opus 48 kHz voice.
- Hardened authentication (Argon2id, JWT `iss`/`aud`/`jti`/`token_version`, Refresh Token Rotation, TOTP MFA, lockout), anti-IDOR authorization, CSRF/CSP protection, and full CI + Security Gate pipelines.
