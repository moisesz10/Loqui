# Loqui — Estratégia de Backups e Recuperação (PostgreSQL)

## 1. Scripts Operacionais
- **Backup automatizado:** [deploy/backup.sh](../deploy/backup.sh)
  - Gera dump comprimido (`pg_dump --format=custom --compress=9 --no-owner`) com `chmod 600` e checksum `.sha256`.
  - Envia para bucket externo S3 / Cloudflare R2 quando `BACKUP_S3_BUCKET` está configurado.
  - Aplica retenção configurável (`BACKUP_RETENTION_DAYS`, padrão 14 dias).
- **Restauração verificada:** [deploy/restore.sh](../deploy/restore.sh)
  - Valida `sha256sum -c` antes de restaurar com `pg_restore --clean --if-exists --no-owner`.

## 2. Agendamento Diário na VPS (Cron)
```bash
# /etc/cron.d/loqui-backup (executa diariamente às 03:30 UTC)
30 3 * * * root set -a && . /etc/loqui/backup.env && set +a && /opt/loqui/deploy/backup.sh >> /var/log/loqui-backup.log 2>&1
```

## 3. Validação Obrigatória de Restauração (Drill)
> **Regra operacional:** Um backup só é considerado validado após um teste real de `pg_restore` em um banco isolado na VPS de staging/produção:

```bash
docker exec loqui-postgres-1 createdb -U loqui_admin loqui_restore_test
./deploy/restore.sh /var/backups/loqui/loqui_YYYYMMDDTHHMMSSZ.dump loqui_restore_test
docker exec loqui-postgres-1 psql -U loqui_admin -d loqui_restore_test -c "SELECT COUNT(*) FROM users;"
docker exec loqui-postgres-1 dropdb -U loqui_admin loqui_restore_test
```
