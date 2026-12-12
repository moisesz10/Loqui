<script lang="ts">
  export type LegalDocType = 'terms' | 'privacy';

  let {
    doc = null,
    onClose,
  }: {
    doc: LegalDocType | null;
    onClose: () => void;
  } = $props();

  function handleKeydown(event: KeyboardEvent) {
    if (doc && event.key === 'Escape') {
      onClose();
    }
  }
</script>

<svelte:window onkeydown={handleKeydown} />

{#if doc}
  <div class="legal-backdrop" role="presentation" onclick={onClose}>
    <!-- svelte-ignore a11y_click_events_have_key_events -->
    <div
      class="legal-modal"
      role="dialog"
      aria-modal="true"
      aria-labelledby="legal-modal-title"
      tabindex="-1"
      onclick={(e) => e.stopPropagation()}
    >
      <header class="legal-header">
        <div>
          <h2 id="legal-modal-title">
            {doc === 'terms' ? 'Termos de Uso do Loqui' : 'Política de Privacidade (LGPD)'}
          </h2>
          <p class="legal-updated">Última atualização: Dezembro de 2026</p>
        </div>
        <button type="button" class="legal-close-btn" aria-label="Fechar documento legal" onclick={onClose}>
          ✕
        </button>
      </header>

      <div class="legal-body">
        {#if doc === 'terms'}
          <section>
            <h3>1. Aceitação e Conta</h3>
            <p>
              Ao criar uma conta ou utilizar o <strong>Loqui</strong> (loquichat.com.br), você concorda com estes Termos
              de Uso. Você é responsável pela confidencialidade da sua senha, pela autenticação em duas etapas (2FA) e
              pelas atividades realizadas em sua conta.
            </p>
          </section>

          <section>
            <h3>2. Conduta na Comunidade</h3>
            <p>Para manter um ambiente seguro de comunicação por texto e voz, é estritamente proibido:</p>
            <ul>
              <li>Enviar spam, golpes, phishing, arquivos maliciosos ou links enganosos.</li>
              <li>Praticar assédio, discurso de ódio, ameaças ou divulgação não autorizada de dados pessoais.</li>
              <li>Tentar burlar controles de acesso, limites de taxa ou segurança da plataforma.</li>
            </ul>
          </section>

          <section>
            <h3>3. Moderação, Bloqueios e Denúncias</h3>
            <p>
              Você pode bloquear usuários, configurar quem pode enviar Mensagens Diretas e registrar denúncias diretamente
              nas conversas. Contas que violarem estes termos podem ser suspensas ou encerradas pela equipe de moderação.
            </p>
          </section>

          <section>
            <h3>4. Disponibilidade do Serviço</h3>
            <p>
              O Loqui evolui continuamente e pode passar por manutenções programadas ou atualizações de segurança sem
              aviso prévio para proteger a integridade dos dados dos usuários.
            </p>
          </section>
        {:else}
          <section>
            <h3>1. Dados Coletados e Finalidade</h3>
            <p>
              Em conformidade com a <strong>LGPD (Lei nº 13.709/2018)</strong>, coletamos apenas os dados necessários para
              operar sua conta e a comunicação em tempo real: nome de usuário, nome de exibição, e-mail, senha protegida
              com hash <strong>Argon2id</strong>, mensagens, anexos enviados por você e registros mínimos de segurança
              (como prevenção a abuso e denúncias).
            </p>
          </section>

          <section>
            <h3>2. Cookies, Sessão Segura e Métricas</h3>
            <p>
              Utilizamos cookies estritamente essenciais (<code>HttpOnly</code>, <code>Secure</code> e proteção
              <code>CSRF</code>) para manter sua sessão autenticada com segurança, além de métricas agregadas de acesso
              via <strong>Google Analytics 4</strong> (com anonimização de IP) para compreender o desempenho e a
              estabilidade da plataforma. Não vendemos dados pessoais a terceiros.
            </p>
          </section>

          <section>
            <h3>3. Segurança e Armazenamento</h3>
            <p>
              Toda comunicação trafega criptografada via HTTPS/WSS. Uploads passam por validação de tipo MIME, assinatura
              binária e controle de acesso autenticado. Senhas nunca são armazenadas em texto puro.
            </p>
          </section>

          <section>
            <h3>4. Seus Direitos (LGPD) e Exclusão de Conta</h3>
            <p>
              Você pode consultar, editar ou excluir definitivamente sua conta e seus anexos a qualquer momento em
              <strong>Configurações → Privacidade &amp; Dados → Excluir minha conta</strong>. A exclusão revoga
              imediatamente todas as sessões ativas.
            </p>
          </section>
        {/if}
      </div>

      <footer class="legal-footer">
        <button type="button" class="legal-ok-btn" onclick={onClose}>Entendi</button>
      </footer>
    </div>
  </div>
{/if}

<style>
  .legal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 2600;
    background: rgba(5, 0, 22, 0.8);
    backdrop-filter: blur(6px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
  }

  .legal-modal {
    width: 100%;
    max-width: 620px;
    max-height: 84vh;
    background: var(--loqui-bg-surface, #0f0a2b);
    border: 1px solid var(--loqui-border-medium, rgba(172, 145, 255, 0.24));
    border-radius: 18px;
    box-shadow: var(--loqui-shadow-card);
    display: flex;
    flex-direction: column;
    overflow: hidden;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .legal-header {
    padding: 20px 24px 16px;
    border-bottom: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
  }

  .legal-header h2 {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 700;
  }

  .legal-updated {
    margin: 4px 0 0;
    font-size: 0.78rem;
    color: var(--loqui-text-muted, #a5a3c2);
  }

  .legal-close-btn {
    border: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.18));
    background: rgba(255, 255, 255, 0.04);
    color: var(--loqui-text-secondary, #c5c7e3);
    border-radius: 8px;
    width: 32px;
    height: 32px;
    cursor: pointer;
    flex-shrink: 0;
  }

  .legal-close-btn:hover {
    color: #ffffff;
    background: rgba(255, 255, 255, 0.1);
  }

  .legal-body {
    padding: 20px 24px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 18px;
    line-height: 1.6;
    font-size: 0.9rem;
    color: var(--loqui-text-secondary, #c5c7e3);
  }

  .legal-body h3 {
    margin: 0 0 6px;
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--loqui-text-primary, #f1f0f7);
  }

  .legal-body p {
    margin: 0;
  }

  .legal-body ul {
    margin: 8px 0 0;
    padding-left: 20px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .legal-body code {
    font-family: var(--loqui-font-mono);
    font-size: 0.82rem;
    padding: 1px 5px;
    border-radius: 4px;
    background: rgba(172, 145, 255, 0.14);
    color: var(--loqui-lavender, #ac91ff);
  }

  .legal-footer {
    padding: 14px 24px;
    border-top: 1px solid var(--loqui-border-subtle, rgba(172, 145, 255, 0.14));
    display: flex;
    justify-content: flex-end;
  }

  .legal-ok-btn {
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-weight: 700;
    font-size: 0.86rem;
    background: var(--loqui-grad-cta);
    color: #ffffff;
    cursor: pointer;
  }

  .legal-ok-btn:hover {
    background: var(--loqui-grad-cta-hover);
  }
</style>
