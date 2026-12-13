#!/bin/bash
# /usr/local/bin/restic-backup.sh
. /root/.restic-env
PATHS="/srv/data /var/www/html /etc/nginx /var/backups/db"     # sửa theo từng máy
mysqldump dvwa > /var/backups/db/dvwa.sql 2>/dev/null  # chỉ Web Server
if restic backup $PATHS --tag auto && \
   restic forget --keep-daily 7 --keep-weekly 4 --prune; then
  logger -t restic "BACKUP OK $(hostname)"
else
  logger -t restic "BACKUP FAILED $(hostname)"
fi
