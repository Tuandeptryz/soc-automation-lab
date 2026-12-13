#!/usr/bin/env python3
# PB-04: phan tich thu bi cach ly (Wazuh Active Response, stateless)
import os, sys, time, json, re, subprocess, hashlib, base64, email
from email import policy
from datetime import datetime, timezone
from urllib.parse import urlparse

OUT = "/var/log/pb04-inspect.json"
POSTCAT = "/usr/sbin/postcat"
SEEN_DIR = "/run/pb04-seen"

def raw_message(qid):
    out = subprocess.run([POSTCAT, "-q", qid], capture_output=True, timeout=20).stdout
    lines, keep = [], False
    for l in out.split(b"\n"):
        if l.startswith(b"*** MESSAGE CONTENTS"):
            keep = True; continue
        if l.startswith(b"*** HEADER EXTRACTED") or l.startswith(b"*** MESSAGE FILE END"):
            break
        if keep:
            lines.append(l)
    return b"\n".join(lines)

def vt_url_id(u):
    return base64.urlsafe_b64encode(u.encode()).decode().rstrip("=")

def main():
    req = json.loads(sys.stdin.readline())
    if req.get("command") != "add":
        return
    data = req["parameters"]["alert"].get("data", {})
    qid = data.get("queue_id", "")
    if not re.fullmatch(r"[A-Za-z0-9]{6,20}", qid):
        return
    os.makedirs(SEEN_DIR, exist_ok=True)
    try:
        os.close(os.open(os.path.join(SEEN_DIR, qid), os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        return
    raw = b""
    for _ in range(5):
        raw = raw_message(qid)
        if raw.strip():
            break
        time.sleep(2)
    if not raw.strip():
        return
    m = email.message_from_bytes(raw, policy=policy.default)

    spamd = str(m.get("X-Spamd-Result", ""))
    score = re.search(r"\[\s*([-\d.]+)\s*/", spamd)
    symbols = sorted(set(re.findall(r"\b([A-Z][A-Z0-9_]{2,})\(", spamd)))

    urls, atts = [], []
    for part in m.walk():
        if part.is_multipart():
            continue
        fname = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if fname:
            atts.append({"name": fname, "sha256": hashlib.sha256(payload).hexdigest(),
                         "size": len(payload)})
        elif part.get_content_type() in ("text/plain", "text/html"):
            text = payload.decode(part.get_content_charset() or "utf-8", "replace")
            for u in re.findall(r"https?://[^\s\"'<>]+", text):
                if u not in urls:
                    urls.append(u)

    ev = {
        "pb04": "inspect",
        "time": datetime.now(timezone.utc).isoformat(),
        "queue_id": qid,
        "srcip": data.get("srcip", ""),
        "mail_from": data.get("mail_from", ""),
        "mail_to": data.get("mail_to", ""),
        "hold_reason": data.get("hold_reason", ""),
        "subject": str(m.get("Subject", ""))[:200],
        "header_from": str(m.get("From", ""))[:200],
        "spam_score": score.group(1) if score else "",
        "symbols": ",".join(symbols),
        "virus": str(m.get("X-Virus", "")),
        "url_count": len(urls),
        "url1": urls[0] if urls else "",
        "url1_vtid": vt_url_id(urls[0]) if urls else "",
        "url1_domain": (urlparse(urls[0]).hostname or "") if urls else "",
        "vt_query": atts[0]["sha256"] if atts else ((urlparse(urls[0]).hostname or "") if urls else ""),
        "urls": " ".join(urls[:5]),
        "att_count": len(atts),
        "att_name": atts[0]["name"] if atts else "",
        "att_sha256": atts[0]["sha256"] if atts else "",
        "att_size": atts[0]["size"] if atts else 0,
        "att_all": "; ".join(f'{a["name"]}:{a["sha256"]}' for a in atts[:5]),
    }
    with open(OUT, "a") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        with open("/var/ossec/logs/active-responses.log", "a") as f:
            f.write(f"{datetime.now():%Y/%m/%d %H:%M:%S} mail-inspect.py: ERROR {e}\n")
