#!/usr/bin/env bash
# Loqui — Backup automatizado do PostgreSQL (sem credenciais hardcoded)
# Variáveis esperadas via ambiente (ex.: /etc/loqui/backup.env com chmod 600):
#   POSTGRES_CONTAINER (padrão: loqui-postgres-1)
#   POSTGRES_USER      (padrão: loqui_admin)
#   POSTGRES_DB        (padrão: loqui)
#   BACKUP_DIR         (padrão: /var/backups/loqui)
#   BACKUP_RETENTION_DAYS (padrão: 14)
#   BACKUP_S3_BUCKET   (opcional — envia para R2/S3 via awscli quando definido)
#   S3_ENDPOINT_URL    (opcional — endpoint Cloudflare R2)

set -euo pipefail

POSTGRES_CONTAINER="${POSTGRES_CONTAINER:-loqui-postgres-1}"
POSTGRES_USER="${POSTGRES_USER:-loqui_admin}"
POSTGRES_DB="${POSTGRES_DB:-loqui}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/loqui}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_FILE="${BACKUP_DIR}/loqui_${TIMESTAMP}.dump"

mkdir -p "${BACKUP_DIR}"
chmod 700 "${BACKUP_DIR}"

echo "[$(date -u +%FT%TZ)] Iniciando backup do banco ${POSTGRES_DB}..."
docker exec "${POSTGRES_CONTAINER}" pg_dump \
  --username="${POSTGRES_USER}" \
  --dbname="${POSTGRES_DB}" \
  --format=custom \
  --compress=9 \
  --no-owner > "${OUT_FILE}"

chmod 600 "${OUT_FILE}"
sha256sum "${OUT_FILE}" > "${OUT_FILE}.sha256"
chmod 600 "${OUT_FILE}.sha256"

if [[ -n "${BACKUP_S3_BUCKET:-}" ]] && command -v aws >/dev/null 2>&1; then
  ENDPOINT_ARGS=()
  if [[ -n "${S3_ENDPOINT_URL:-}" ]]; then
    ENDPOINT_ARGS=(--endpoint-url "${S3_ENDPOINT_URL}")
  fi
  aws s3 cp "${ENDPOINT_ARGS[@]}" "${OUT_FILE}" "s3://${BACKUP_S3_BUCKET}/postgres/$(basename "${OUT_FILE}")"
  aws s3 cp "${ENDPOINT_ARGS[@]}" "${OUT_FILE}.sha256" "s3://${BACKUP_S3_BUCKET}/postgres/$(basename "${OUT_FILE}.sha256")"
  echo "[$(date -u +%FT%TZ)] Backup enviado para s3://${BACKUP_S3_BUCKET}/postgres/."
fi

# Política de retenção local
find "${BACKUP_DIR}" -type f -name 'loqui_*.dump*' -mtime "+${RETENTION_DAYS}" -delete
echo "[$(date -u +%FT%TZ)] Backup concluído com sucesso: ${OUT_FILE}"
