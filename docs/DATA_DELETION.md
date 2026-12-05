# Procedimento de Exclusão de Conta e Dados Pessoais (LGPD)

## 1. Exclusão Autoatendida pelo Usuário
O titular pode excluir definitivamente sua conta diretamente no Loqui:
1. Acesse **Configurações → Senha & Segurança**.
2. Na seção **Exclusão Definitiva de Conta (LGPD)**, informe sua senha atual e clique em **Excluir Minha Conta**.

## 2. O que o Endpoint `DELETE /api/v1/auth/account` Executa
1. Valida a autenticação do usuário e confirma a senha atual via Argon2id.
2. Remove fisicamente todos os arquivos enviados pelo usuário no storage (`LocalStorageBackend` ou `S3StorageBackend` / Cloudflare R2).
3. Encerra imediatamente todas as conexões WebSocket ativas (`4401`) e limpa cookies de sessão/CSRF.
4. Exclui o registro em `users`, disparando `ON DELETE CASCADE` para `refresh_sessions`, `password_reset_tokens`, `uploads`, `server_members`, `messages`, `friendships`, `community_topics`, `topic_upvotes` e `topic_replies`.

## 3. Backups e Retenção Legal
- Cópias em backups criptografados do PostgreSQL são eliminadas automaticamente ao término da janela de retenção (`BACKUP_RETENTION_DAYS`, padrão 14 dias).
- Logs técnicos operacionais não contêm senhas, tokens ou e-mails em texto puro (e-mails são mascarados via `mask_email_for_log`).
