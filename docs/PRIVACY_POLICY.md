# Política de Privacidade — Loqui *(Minuta LGPD para Revisão Jurídica)*

> **Aviso:** Este documento é uma minuta técnica elaborada para revisão jurídica quanto à adequação à LGPD (Lei nº 13.709/2018) antes do lançamento público.

1. **Dados Coletados:**
   - **Cadastro:** nome de usuário, nome de exibição, endereço de e-mail e hash criptográfico da senha (Argon2id — nunca em texto puro).
   - **Uso:** servidores, canais, mensagens, arquivos de imagem enviados, amizades e tópicos publicados na Comunidade.
   - **Segurança:** registros técnicos mínimos para prevenção de abuso (rate limiting por IP, controle de sessões `refresh_sessions`, tentativas de login para lockout).
2. **Finalidade:** Prestação do serviço de comunicação em tempo real, autenticação segura, recuperação de senha e proteção contra fraudes/abuso.
3. **Compartilhamento com Operadores Técnicos:**
   - Provedor de e-mail transacional (Resend/SMTP) apenas para entrega de e-mails de recuperação de senha.
   - Armazenamento de mídia (Cloudflare R2 / S3) em bucket privado sem acesso público direto.
   - Monitoramento de erros (Sentry, quando ativo) configurado com `send_default_pii=false`.
4. **Retenção:** Os dados permanecem armazenados enquanto a conta estiver ativa. Backups criptografados seguem política de retenção configurável (padrão 14 dias) até sobrescrita automática.
5. **Direitos do Titular (Art. 18 da LGPD):** Acesso, correção (perfil/senha) e exclusão definitiva da conta diretamente no aplicativo ou via canal de contato de privacidade (`privacidade@loqui.app`).
