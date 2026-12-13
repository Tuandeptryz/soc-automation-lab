#!/usr/bin/env python3
# PB-04: tha hoac xoa thu dang bi cach ly (goi qua Wazuh API)
import sys, json, re, subprocess
from datetime import datetime

LOG = "/var/ossec/logs/active-responses.log"

def log(msg):
    with open(LOG, "a") as f:
        f.write(f"{datetime.now():%Y/%m/%d %H:%M:%S} mail-decision.py: {msg}\n")

def main():
    req = json.loads(sys.stdin.readline())
    data = req.get("parameters", {}).get("alert", {}).get("data", {})
    qid = data.get("queue_id", "")
    decision = data.get("decision", "")
    if not re.fullmatch(r"[A-Za-z0-9]{6,20}", qid) or decision not in ("release", "delete"):
        log(f"INVALID queue_id={qid} decision={decision}")
        return
    if decision == "delete":
        r = subprocess.run(["/usr/sbin/postsuper", "-d", qid, "hold"], capture_output=True, text=True)
    else:
        r = subprocess.run(["/usr/sbin/postsuper", "-H", qid], capture_output=True, text=True)
        subprocess.run(["/usr/sbin/postqueue", "-i", qid], capture_output=True)
    log(f"{decision.upper()} {qid} rc={r.returncode} {r.stderr.strip()}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"ERROR {e}")
