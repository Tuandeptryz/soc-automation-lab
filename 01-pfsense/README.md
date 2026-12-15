# Cài đặt, cấu hình pfSense

Các dải mạng sẽ dùng trong mô hình bao gồm: 3 mạng ảo vmnet1, vmnet2, vmnet3, 1 mạng NAT vmnet8:

![Hình 1](images/01.png)

![Hình 2](images/02.png)

Sau khi gán địa chỉ IP cho các dải mạng ta có kết quả

![Hình 3](images/03.png)

Password mặc định là pfsense.

## Interface và cài đặt chung

- WAN 192.168.56.130/24 (VMnet8, gateway 192.168.56.2), LAN 192.168.20.1/24, OPT1 đổi tên DMZ 192.168.10.1/24, OPT2 đổi tên LAN2 192.168.30.1/24.
- Wizard: bỏ tick Block private networks và Block bogon networks trên WAN, vì WAN là mạng lab 192.168.x.x.
- Aliases (kiểu Host): WHITELIST = 192.168.56.1, 192.168.56.2, 192.168.56.130. BLOCKLIST chỉ chứa địa chỉ giữ chỗ 192.0.2.1, TraceCat tự thêm IP.
- Status → System Logs → Settings: tick Log packets matched from the default block rules. Remote Logging tới 192.168.20.128:514, nội dung Everything, định dạng BSD (RFC 3164).
- REST API v2.4.3: cài bằng Diagnostics → Command Prompt, bật xác thực API Key. Key lưu vào secret pfsense của TraceCat.

## NAT và luật tường lửa

Nguyên tắc: mặc định chặn, chỉ mở đúng cổng cần thiết.

**NAT Port Forward:** WAN chỉ vào DMZ qua 3 cổng 25 (SMTP), 22 (SSH), 80 (HTTP) → 192.168.10.129. Cổng 22 dùng để mô phỏng tấn công ở PB-03; triển khai thực tế nên chỉ mở cho WHITELIST hoặc qua VPN.

![Hình 4 – NAT Port Forward](images/04.png)

**LAN2** (người dùng + máy phân tích 192.168.30.2), xét từ trên xuống:
1. Chặn SSDP 239.255.255.250:1900 (giảm nhiễu log).
2. LAN2 → máy chủ thư 25, 143: gửi/nhận thư.
3. 192.168.30.2 → pfSense 443: giao diện quản trị.
4. Chặn LAN2 → DMZ (các cổng còn lại).
5. 192.168.30.2 → LAN SOC: giao diện Wazuh, TraceCat, IRIS.
6. Chặn LAN2 → LAN SOC (các máy còn lại).

![Hình 5 – Luật LAN2](images/05.png)

**DMZ:** DMZ chỉ gửi log agent 1514–1515 tới Wazuh; chặn chủ động kết nối vào LAN, LAN2; cho phép ra Internet (cập nhật, sao lưu lên B2).

![Hình 6 – Luật DMZ](images/06.png)

**WAN:** thứ tự WHITELIST (cho qua) → BLOCKLIST (chặn) → luật NAT. TraceCat chỉ cần thêm IP vào BLOCKLIST là chặn được cả cổng đang mở; WHITELIST trên cùng nên máy quản trị không bị khóa nhầm.

![Hình 7 – Luật WAN](images/07.png)

**LAN (LAN SOC):** giữ 3 luật mặc định của pfSense: Anti-Lockout (không tự khóa giao diện quản trị), cho phép LAN đi mọi nơi (IPv4, IPv6). LAN SOC là vùng quản trị nên được chủ động kết nối ra: gọi API pfSense, Gemini, VirusTotal, sao lưu lên B2. Lưu lượng vào LAN SOC đã bị giới hạn ở tab DMZ và LAN2. Triển khai thực tế nên thu hẹp: ra Internet chỉ cổng 443, vào DMZ chỉ cổng quản trị.

![Hình 11 – Luật LAN](images/11.png)

Tạo Aliases: WHITELIST gồm 192.168.56.1 (máy thật), 192.168.56.2 (gateway VMnet8) và 192.168.56.130 (địa chỉ WAN của pfSense). BLOCKLIST chỉ chứa địa chỉ giữ chỗ 192.0.2.1

![Hình 8](images/08.png)

Cài đặt đẩy log về Wazuh

![Hình 9](images/09.png)

![Hình 10](images/10.png)

Lệnh cài REST API và lệnh kiểm tra từ máy SOAR:

```
# pfSense: Diagnostics -> Command Prompt
pkg-static add https://github.com/jaredhendrickson13/pfsense-api/releases/download/v2.4.3/pfSense-2.7.2-pkg-RESTAPI.pkg
# Máy SOAR 192.168.20.134: trả về 200 là được
curl -k -H "X-API-Key: <KEY>" "https://192.168.20.1/api/v2/firewall/aliases?name=BLOCKLIST"
```

## Cấu hình DNS Resolver

```
server:
local-zone: "cyberlifter.vn." transparent
local-data: "cyberlifter.vn. IN A 192.168.10.129"
local-data: "mail.cyberlifter.vn. IN A 192.168.10.129"
local-data: "cyberlifter.vn. IN MX 10 mail.cyberlifter.vn."
local-data: 'cyberlifter.vn. IN TXT "v=spf1 ip4:192.168.10.129 -all"'
local-data: '_dmarc.cyberlifter.vn. IN TXT "v=DMARC1; p=reject; adkim=s; aspf=s"'
local-data: 'dkim._domainkey.cyberlifter.vn. IN TXT "v=DKIM1; k=rsa; p=<KHÓA_CÔNG_KHAI>"'
```

---
[← Về trang chính](../README.md)
