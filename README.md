# SOC tự động hóa phản ứng sự cố bằng mã nguồn mở

Mã nguồn, tệp cấu hình và hướng dẫn cài đặt đi kèm đồ án tốt nghiệp:

> **Nghiên cứu xây dựng mô hình SOC ứng dụng trong phản ứng sự cố tự động sử dụng mã nguồn mở**
> Sinh viên: Nguyễn Anh Tuấn (AT190356) · Học viện Kỹ thuật Mật mã

Hệ thống kết hợp tường lửa và IDS (pfSense, Snort), SIEM/XDR (Wazuh), SOAR (TraceCat), quản lý sự cố (DFIR-IRIS), tra cứu tình báo mối đe dọa (VirusTotal), phân tích bằng AI (Gemini) và sao lưu bất biến (Restic, Backblaze B2 Object Lock). Năm kịch bản PB-01 đến PB-05 được tự động hóa theo NIST SP 800-61 Rev. 3.

## Mô hình triển khai

![Mô hình triển khai](docs/mo-hinh-trien-khai.png)

| Thành phần | Địa chỉ | Vai trò |
|---|---|---|
| pfSense 2.7.2 + Snort | WAN 192.168.56.130 · LAN 192.168.20.1 · DMZ 192.168.10.1 · LAN2 192.168.30.1 | Tường lửa biên, IDS, chặn IP qua REST API |
| Wazuh Manager 4.14 | 192.168.20.128 | Thu thập log, tương quan, Active Response |
| TraceCat + DFIR-IRIS | 192.168.20.134 | Điều phối playbook, quản lý hồ sơ sự cố |
| Web + Mail Server | 192.168.10.129 | DVWA, Postfix, Dovecot, Rspamd, ClamAV, Wazuh agent, Restic |
| Máy thật (Windows) | 192.168.56.1 · 192.168.30.2 | Máy quản trị (WAN) và máy phân tích (LAN2) |
| Kali Linux | 192.168.56.163 | Máy tấn công |

## Hướng dẫn cài đặt

| STT | Thư mục | Nội dung |
|---|---|---|
| 1 | [01-pfsense](01-pfsense/) | Phân vùng mạng, alias WHITELIST/BLOCKLIST, luật tường lửa, đẩy log, REST API, DNS Resolver |
| 2 | [02-snort](02-snort/) | Cài gói Snort, bộ rule ET Open, giám sát WAN và DMZ |
| 3 | [03-wazuh-manager](03-wazuh-manager/) | Nhận syslog, decoder, rule tương quan, integration sang TraceCat và VirusTotal, Active Response |
| 4 | [04-web-mail-server](04-web-mail-server/) | Web DVWA, Wazuh agent (FIM), script phản ứng, sao lưu Restic lên B2, Postfix, Dovecot, Rspamd |
| 5 | [05-analyst-workstation](05-analyst-workstation/) | Định tuyến tới các vùng, cấu hình hộp thư nạn nhân |
| 6 | [06-soar-ims](06-soar-ims/) | DFIR-IRIS, Gemini, secret, 7 workflow TraceCat của PB-01 đến PB-05 |

## Các kịch bản phản ứng

| Kịch bản | Mối đe dọa | Mức tự động |
|---|---|---|
| PB-01 | Quét cổng từ bên ngoài | Tự động hoàn toàn: chặn IP trên pfSense |
| PB-02 | Tấn công web (SQL Injection) | Người phân tích phê duyệt rồi mới chặn IP |
| PB-03 | Mã độc tải lên máy chủ web | Tự động hoàn toàn: cách ly tệp |
| PB-04 | Thư lừa đảo | Tự động giữ thư, người phân tích quyết định xóa hoặc thả |
| PB-05 | Ransomware | Tự động cô lập máy chủ, người phân tích khôi phục dữ liệu từ bản sao lưu |

![Luồng phản ứng của các playbook](docs/luong-phan-ung-playbook.png)

## Lưu ý

- Toàn bộ khóa API, mật khẩu và chuỗi bí mật của webhook đã được thay bằng `***` hoặc `<KEY>`. Khi triển khai lại, điền giá trị của riêng bạn và không đưa chúng lên kho mã.
- Địa chỉ IP, tên miền `cyberlifter.vn` và các mật khẩu mẫu (ví dụ `dvwa_password`) chỉ dùng trong môi trường thí nghiệm khép kín.
- Mã nguồn phục vụ mục đích học tập và nghiên cứu. Chỉ thực hiện các kịch bản tấn công trong môi trường bạn có quyền kiểm soát.
