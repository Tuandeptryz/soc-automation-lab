#!/bin/bash
# /usr/local/bin/ransom-recover.sh [snapshot_id]   (mac dinh: latest)
set -e
SNAP=${1:-latest}
. /root/.restic-env
touch /run/soc-maintenance
trap 'rm -f /run/soc-maintenance' EXIT
ts(){ date '+%H:%M:%S'; }

echo "[$(ts)] Bat dau khoi phuc tu snapshot: $SNAP"
logger -t ransom-recover "RECOVERY START snapshot=$SNAP"

# 1. Go co lap mang (can mang de tai du lieu tu B2)
iptables -F
echo "[$(ts)] Da go co lap mang"

# 2. Xoa tep huong dan doi tien chuoc
find /srv/data \( -iname 'README_DECRYPT*' -o -iname 'HOW_TO_RECOVER*' -o -iname 'DECRYPT_INSTRUCTIONS*' \) -print -delete

# 3. Khoi phuc du lieu
restic restore "$SNAP" --target / --include /srv/data
echo "[$(ts)] Da khoi phuc /srv/data"

# 4. Kiem tra
ls -l /srv/data/finance
cat /srv/data/finance/canary_q3.docx

logger -t ransom-recover "RECOVERY OK snapshot=$SNAP"
echo "[$(ts)] Hoan tat"
