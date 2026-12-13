# Cài đặt, cấu hình Wazuh Manager (192.168.20.128)

## Cài đặt, nhận log

```bash
curl -sO https://packages.wazuh.com/4.14/wazuh-install.sh && sudo bash ./wazuh-install.sh -a
```

```xml
<!-- /var/ossec/etc/ossec.conf -->
<remote>
  <connection>syslog</connection>
  <port>514</port>
  <protocol>udp</protocol>
  <allowed-ips>192.168.20.1</allowed-ips>
  <local_ip>192.168.20.128</local_ip>
</remote>
<remote>
  <connection>secure</connection>
  <port>1514</port>
  <protocol>tcp</protocol>
  <queue_size>131072</queue_size>
</remote>
```

Dashboard: Stack Management → Advanced Settings → dateFormat:tz = Asia/Ho_Chi_Minh. Tài khoản API wazuh-wui (mật khẩu trong /usr/share/wazuh-dashboard/data/wazuh/config/wazuh.yml) dùng cho workflow PB-04 Mail Decision.

## Decoder (/var/ossec/etc/decoders/local_decoder.xml)

Xem tệp [`files/local_decoder.xml`](files/local_decoder.xml).

## Rule tùy biến ( /var/ossec/etc/rules/local_rules.xml )

| Rule | Mức | Điều kiện | Ý nghĩa |
|---|---|---|---|
| 100100 | 3 | decoded_as pfsense-snort | Mọi cảnh báo Snort |
| 100101 / 100102 | 7 / 10 | con 100100, priority 2 / 1 | Snort ưu tiên trung bình / cao |
| 100110 | 10 | 8 lần 100100 cùng IP trong 60 s | Nhiều cảnh báo IDS từ một IP (T1046) |
| 100300 / 100301 | 0 / 3 | filterlog, action block | Một gói bị chặn (no_log) |
| 100302 | 10 | 18 lần 100301 cùng IP trong 45 s, ignore 120 s | Nghi quét cổng (T1046) |
| 100399 | 0 | con 100110/100302, srcip 192.168.56.1 | Bỏ qua máy quản trị |
| 100200 / 100201 | 7 | con 550 / 554, file trong /var/www/html | Tệp web bị sửa / tệp mới |
| 100210 | 12 | con 100201, hackable/uploads/ | Nghi webshell (T1505.003) |
| 87105 | 12 | có sẵn (integration virustotal) | VirusTotal báo tệp độc |
| 100092 / 100093 | 12 | con 657, Successfully / Error quarantining | Cách ly tệp thành công / lỗi |
| 100500-100502 | 0 / 3 / 10 | program restic, BACKUP OK / FAILED | Theo dõi sao lưu |
| 100411 | 6 | con 31100, url chứa từ khóa SQLi | SQL Injection (T1190); chỉ được xét khi rule có sẵn 31164 không khớp |
| 100419 | 12 | 6 cảnh báo nhóm attack cùng IP trong 120 s | Tấn công web lặp lại |
| 100700 | 0 | con 23502 | Tắt nhiễu vulnerability detector |
| 100603 | 5 | syscheck, file ^/srv/data/ | Tệp dữ liệu thay đổi |
| 100600 / 100609 | 12 / 3 | con 100603, canary_; con 100600, process restic | Tệp mồi bị động (T1486) / Restic khôi phục |
| 100601 / 100608 | 12 / 3 | con 100603, tên ransom note; con 100601, process find | Ransom note (T1486) / script dọn dẹp xóa |
| 100602 | 14 | 15 lần 100603 trong 30 s | Sửa tệp hàng loạt (T1486) |
| 100800-100812 | 3-12 | xem nguyên văn | Thư lừa đảo PB-04 |

Nguyên văn rule:

Xem tệp [`files/local_rules.xml`](files/local_rules.xml).

## Integration

Xem tệp [`files/custom-tracecat`](files/custom-tracecat).

Xem tệp [`files/ossec-integration.xml`](files/ossec-integration.xml).

## Active Response

Xem tệp [`files/ossec-active-response.xml`](files/ossec-active-response.xml).

| Lệnh | Rule | Thời hạn | Việc làm trên agent 001 |
|---|---|---|---|
| remove-threat | 87105 | không | Chuyển tệp độc vào /var/quarantine |
| isolate-host | 100600, 100601, 100602 | 600 s | Cô lập mạng, hết hạn tự gỡ |
| mail-inspect | 100800, 100801, 100802 | không | Phân tích thư bị cách ly |
| !mail-decision.py | gọi qua Wazuh API | không | Xóa hoặc thả thư theo quyết định analyst |

## Cài đặt Agent DMZ-WebMail

```bash
wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.14.7-1_amd64.deb && sudo WAZUH_MANAGER='192.168.20.128' WAZUH_AGENT_NAME='DMZ-WebMail' dpkg -i ./wazuh-agent_4.14.7-1_amd64.deb
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable wazuh-agent
sudo systemctl start wazuh-agent
```

---
[← Về trang chính](../README.md)
