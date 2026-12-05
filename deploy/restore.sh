#!/usr/bin/env bash
# Loqui — Restauração verificada do PostgreSQL (pg_restore + validação SHA-256)
# Uso:
#   ./deploy/restore.sh /var/backups/loqui/loqui_YYYYMMDDTHHMMSSZ.dump [target_db]

set -euo pipefail

DUMP_FILE="${1:-}"
TARGET_DB="${2:-${POSTGRES_DB:-loqui_restore_test}}"
POSTGRES_CONTAINER="${POSTGRES_CONTAINER:-loqui-postgres-1}"
POSTGRES_USER="${POSTGRES_USER:-loqui_admin}"

if [[ -z "${DUMP_FILE}" || ! -f "${DUMP_FILE}" ]]; then
  echo "Uso: $0 <caminho_do_arquivo.dump> [banco_destino]" >&2
  exit 1
fi

if [[ -f "${DUMP_FILE}.sha256" ]]; then
  echo "[$(date -u +%FT%TZ)] Verificando integridade SHA-256..."
  sha256sum -c "${DUMP_FILE}.sha256"
fi

echo "[$(date -u +%FT%TZ)] Restaurando ${DUMP_FILE} em ${TARGET_DB}..."
docker exec -i "${POSTGRES_CONTAINER}" pg_restore \
  --username="${POSTGRES_USER}" \
  --dbname="${TARGET_DB}" \
  --clean \
  --if-exists \
  --no-owner < "${DUMP_FILE}"

echo "[$(date -u +%FT%TZ)] Restauração concluída em ${TARGET_DB}. Valide integridade das tabelas antes de promover."
