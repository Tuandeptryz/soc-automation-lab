# Cài đặt, cấu hình Web/Mail Server (192.168.10.129)

## Cài đặt các gói nền tảng

```bash
sudo apt install nginx mariadb-server php-fpm php-mysqli php-gd git postfix postfix-policyd-spf-python -y
```

## Cấu hình cơ sở dữ liệu cho web

```bash
sudo mysql -u root -e "CREATE DATABASE dvwa;"
sudo mysql -u root -e "CREATE USER 'dvwa'@'localhost' IDENTIFIED BY 'dvwa_password';"
sudo mysql -u root -e "GRANT ALL PRIVILEGES ON dvwa.* TO 'dvwa'@'localhost';"
sudo mysql -u root -e "FLUSH PRIVILEGES;"
```

## Tải và cấu hình ứng dụng DVWA

```bash
sudo rm -rf /var/www/html/*
sudo git clone https://github.com/digininja/DVWA.git /var/www/html/

sudo cp /var/www/html/config/config.inc.php.dist /var/www/html/config/config.inc.php

sudo sed -i "s/'db_user'         => 'root'/'db_user'         => 'dvwa'/g" /var/www/html/config/config.inc.php
sudo sed -i "s/'db_password'     => ''/'db_password'     => 'dvwa_password'/g" /var/www/html/config/config.inc.php

sudo chown -R www-data:www-data /var/www/html/
sudo chmod -R 755 /var/www/html/
```

## Cấu hình Nginx để xử lý PHP

Sửa tệp /etc/nginx/sites-available/default như sau:

Xem tệp [`files/nginx-default.conf`](files/nginx-default.conf).

## Chuẩn bị thư mục

```bash
sudo apt install -y jq auditd
sudo install -d -o web -g www-data -m 775 /var/www/html/files   # đích scp của kịch bản 3
sudo mkdir -p /var/quarantine && sudo chmod 700 /var/quarantine # nơi chứa tệp bị cách ly
sudo mkdir -p /srv/data/finance /var/backups/db
sudo touch /srv/data/finance/canary_q3.docx /srv/data/finance/canary_khachhang.xlsx   # tệp mồi
sudo touch /var/log/pb04-inspect.json && sudo chmod 640 /var/log/pb04-inspect.json
```

## Wazuh agent (/var/ossec/etc/ossec.conf, phần tùy biến)

Xem tệp [`files/agent-ossec.conf.xml`](files/agent-ossec.conf.xml).

| Khối | Phục vụ |
|---|---|
| FIM realtime /var/www/html | Kịch bản 3 (tệp tải lên), webshell DVWA |
| FIM whodata /srv/data | Kịch bản 5: biết tiến trình và tài khoản sửa tệp (cần auditd) |
| Log Nginx | Kịch bản 2 |
| active-responses.log | Sinh 100092/100093 từ kết quả cách ly |
| mail.log | Kịch bản 4: dòng milter-header-hold, postsuper |
| pb04-inspect.json | Kết quả phân tích thư → 100810-100812 |

## Script phản ứng (/var/ossec/active-response/bin/)

```bash
cd /var/ossec/active-response/bin
sudo chown root:wazuh remove-threat.sh isolate-host.sh mail-inspect.py mail-decision.py
sudo chmod 750       remove-threat.sh isolate-host.sh mail-inspect.py mail-decision.py
sudo systemctl restart wazuh-agent
```

remove-threat.sh (kịch bản 3): lấy đường dẫn tệp từ alert VirusTotal, chuyển vào /var/quarantine, gỡ quyền, ghi kết quả để Manager sinh 100092 hoặc 100093.

Xem tệp [`active-response/remove-threat.sh`](active-response/remove-threat.sh).

mail-inspect.py (kịch bản 4): mở thư trong hàng đợi hold, trích subject, URL, SHA256 tệp đính kèm, symbol Rspamd; chống chạy trùng bằng tệp đánh dấu trong /run/pb04-seen; kiểm tra Queue ID trước khi đưa vào lệnh.

Xem tệp [`active-response/mail-inspect.py`](active-response/mail-inspect.py).

mail-decision.py (kịch bản 4): TraceCat gọi qua Wazuh API với queue_id và decision; chỉ chấp nhận delete hoặc release.

Xem tệp [`active-response/mail-decision.py`](active-response/mail-decision.py).

isolate-host.sh (kịch bản 5): cô lập máy, chỉ giữ kết nối tới Wazuh Manager; bỏ qua khi đang khôi phục; bắt tay check_keys để không cô lập lặp và để Wazuh tự gọi delete sau 600 s.

Xem tệp [`active-response/isolate-host.sh`](active-response/isolate-host.sh).

## Sao lưu Restic lên Backblaze B2

Xem tệp [`backup/restic-env.example`](backup/restic-env.example).

Bucket soc-lab-tuan-backup trên Backblaze B2 đã bật Object Lock với thời hạn khóa mặc định 30 ngày (chế độ Compliance): mọi tệp do Restic tải lên không thể bị xóa hay ghi đè trong 30 ngày, kể cả khi dùng khóa truy cập hợp lệ. Thời hạn khóa chỉ áp dụng cho tệp tải lên sau khi bật, vì vậy cần chạy lại sao lưu sau khi cấu hình. Bucket còn đặt Lifecycle giữ phiên bản cũ của tệp thêm 30 ngày:

![Hình 1](images/01.png)

Xem tệp [`backup/restic-backup.sh`](backup/restic-backup.sh).

Xem tệp [`backup/ransom-recover.sh`](backup/ransom-recover.sh).

Cờ /run/soc-maintenance khiến isolate-host.sh bỏ qua trong lúc khôi phục; rule 100609 (restic) và 100608 (find) hạ mức các thay đổi do chính script khôi phục gây ra. Dữ liệu được Restic mã hóa AES-256 trước khi rời máy. Kiểm tra kho sao lưu:

```bash
sudo bash -c '. /root/.restic-env && restic snapshots && restic check'
```

## Postfix (cổng 25)

```bash
sudo hostnamectl set-hostname mail.cyberlifter.vn
sudo postconf -e "myhostname = mail.cyberlifter.vn" "mydomain = cyberlifter.vn" 'myorigin = $mydomain'
sudo postconf -e "inet_interfaces = all" "inet_protocols = ipv4" "home_mailbox = Maildir/"
sudo postconf -e "mydestination = mail.cyberlifter.vn, cyberlifter.vn, localhost.localdomain, localhost"
sudo postconf -e "mynetworks = 127.0.0.0/8 192.168.10.0/24 192.168.30.0/24"
sudo postconf -e "smtpd_milters = inet:127.0.0.1:11332" "non_smtpd_milters = inet:127.0.0.1:11332"
sudo postconf -e "milter_default_action = accept" "milter_protocol = 6"
sudo postconf -e "milter_header_checks = regexp:/etc/postfix/milter_header_checks"
sudo postconf -F 'cleanup/unix/chroot = n'
sudo useradd -m -s /bin/bash admin && sudo passwd admin   # hộp thư bị mạo danh
sudo useradd -m -s /bin/bash tuan  && sudo passwd tuan    # hộp thư nạn nhân
sudo postfix check && sudo systemctl restart postfix
```

Xem tệp [`files/milter_header_checks`](files/milter_header_checks).

| Thiết lập | Lý do |
|---|---|
| mydestination có cyberlifter.vn | Thư gửi tới domain được cất vào hộp thư nội bộ |
| mynetworks không chứa 56.x | Kali không dùng được server để chuyển thư đi nơi khác (chặn open relay) |
| milter tới 127.0.0.1:11332 | Mọi thư đi qua Rspamd trước khi nhận |
| milter_default_action = accept | Rspamd hỏng thì thư vẫn được nhận (fail-open) |
| milter_header_checks + HOLD | Header do Rspamd gắn quyết định cách ly; thư nằm ở hàng đợi hold (dấu ! trong postqueue -p) |
| cleanup tắt chroot | Trong chroot, cleanup không mở được /etc/postfix/milter_header_checks |

## Dovecot (IMAP, cổng 143)

Xem tệp [`files/99-lab.conf`](files/99-lab.conf).

## Rspamd, ClamAV, DKIM

```bash
sudo apt install -y rspamd redis-server clamav clamav-daemon dnsutils swaks
sudo systemctl stop clamav-freshclam && sudo freshclam
# Rspamd nối tới clamd qua socket /var/run/clamav/clamd.ctl (clamd chạy qua systemd không mở TCP 3310)
sudo systemctl enable --now clamav-freshclam clamav-daemon
sudo mkdir -p /var/lib/rspamd/dkim
sudo rspamadm dkim_keygen -d cyberlifter.vn -s dkim -b 1024 \
  -k /var/lib/rspamd/dkim/cyberlifter.vn.dkim.key | sudo tee /var/lib/rspamd/dkim/cyberlifter.vn.dkim.txt
sudo chown -R _rspamd:_rspamd /var/lib/rspamd/dkim && sudo chmod 600 /var/lib/rspamd/dkim/*.key
sudo rspamadm configtest && sudo systemctl restart rspamd redis-server postfix
```

```
# /etc/rspamd/local.d/options.inc
local_addrs = "127.0.0.0/8, ::1, 192.168.10.0/24, 192.168.30.0/24";
dns { nameserver = ["192.168.10.1:53"]; }

# /etc/rspamd/local.d/antivirus.conf
clamav {
  type = "clamav";
  servers = "/var/run/clamav/clamd.ctl";
  timeout = 20s;
  symbol = "CLAM_VIRUS";
  scan_mime_parts = true;
  scan_text_mime = true;
  scan_image_mime = false;
  log_clean = true;
}

# /etc/rspamd/local.d/force_actions.conf
rules {
  PB04_SPOOF {
    action = "add header";
    expression = "R_SPF_FAIL | DMARC_POLICY_REJECT";
    message = "PB04 spoofed sender";
  }
  PB04_VIRUS {
    action = "add header";
    expression = "CLAM_VIRUS";
    message = "PB04 malicious attachment";
  }
  PB04_BAD_ATTACHMENT {
    action = "add header";
    expression = "MIME_BAD_EXTENSION | MIME_DOUBLE_BAD_EXTENSION | MIME_BAD_ATTACHMENT";
    message = "PB04 dangerous attachment type";
  }
}

# /etc/rspamd/local.d/actions.conf
reject = 50;
add_header = 6;
greylist = null;

# /etc/rspamd/local.d/milter_headers.conf
use = ["x-spamd-result", "x-virus", "authentication-results"];
routines {
  x-virus {
    symbols = ["CLAM_VIRUS"];
  }
}

# /etc/rspamd/local.d/redis.conf
servers = "127.0.0.1";

# /etc/rspamd/local.d/dkim_signing.conf
selector = "dkim";
path = "/var/lib/rspamd/dkim/$domain.$selector.key";
allow_username_mismatch = true;
```

| Tệp | Ý nghĩa |
|---|---|
| options.inc | Mạng nội bộ (bỏ qua SPF/DMARC, ký DKIM). Dải 56.x của Kali không được nằm trong đây |
| antivirus.conf | Quét mọi phần đính kèm, kể cả tệp văn bản (.txt, .js, .vbs), qua socket của clamd; thời gian chờ 20 s |
| force_actions.conf | Giả mạo, có virus hoặc tệp nguy hiểm → ép add header → Postfix HOLD |
| actions.conf | Ngưỡng từ chối 50: thư đáng ngờ bị cách ly để còn mẫu phân tích, không bị trả lại |
| milter_headers.conf | Ghi kết quả vào header: X-Spamd-Result, X-Virus, Authentication-Results |
| dkim_signing.conf | Ký DKIM cho thư gửi từ mạng nội bộ |

---
[← Về trang chính](../README.md)
