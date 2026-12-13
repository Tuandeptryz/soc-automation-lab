# Cài đặt, cấu hình SOAR/IMS (192.168.20.134)

TraceCat 1.0.1 chạy 7 workflow: 5 workflow nhận webhook từ Wazuh và 2 workflow để analyst duyệt (PB-02 Approve Block, PB-04 Mail Decision). Mọi workflow dùng môi trường default, action chỉ chạy một lần (max_attempts: 1, timeout 300 s). TraceCat (~/tracecat) và DFIR-IRIS 2.4.29 (~/iris-web) chạy Docker trên cùng máy

## DFIR-IRIS và Gemini

| Thành phần | Cấu hình |
|---|---|
| Tạo alert | POST https://192.168.20.134/alerts/add, header Authorization: Bearer ${{ SECRETS.iris.API_KEY }}, verify_ssl: false |
| Cập nhật alert | POST https://192.168.20.134/alerts/update/${{ ACTIONS.create_iris_alert.result.data.data.alert_id }} (alert_note, alert_tags) |
| Trường chung | alert_customer_id: 1, alert_status_id: 2, alert_source: Wazuh, alert_source_content: ${{ TRIGGER }} |
| Mức độ | PB-02: 4 (Medium) · PB-01, PB-03, PB-04: 5 (High) · PB-05: 6 (Critical) |
| Gemini | POST https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-lite-latest:generateContent, header x-goog-api-key: ${{ SECRETS.gemini.API_KEY }}, timeout 120 |
| Cấu trúc payload Gemini | systemInstruction.parts[].text (vai trò), contents[].parts[].text (dữ liệu), generationConfig: {maxOutputTokens: 1024, thinkingConfig: {thinkingLevel: low}} |
| Lấy kết quả AI | ${{ ACTIONS.ai_triage.result.data.candidates[0].content.parts[0].text }} |

IRIS ghi giờ tạo alert theo UTC; cộng 7 tiếng khi đối chiếu. AI chỉ viết nhận định vào IRIS, không quyết định hành động.

### Secrets

| Secret | Key | Dùng ở |
|---|---|---|
| iris | API_KEY | Mọi workflow có IRIS |
| pfsense | PFSENSE_API_KEY | PB-01, PB-02 Approve Block |
| gemini | API_KEY | Mọi workflow có ai_triage |

## Tổng quan 7 workflow

| Workflow | Trigger | Chuỗi action | Thẻ IRIS |
|---|---|---|---|
| PB01-SCAN | 100110, 100302 | reshape → [create_iris_alert → ai_triage → update_iris_alert] ∥ [get_alias → block_ip → apply_changes] → tag_iris_blocked | wazuh,&lt;srcip&gt; → pb01,scan,blocked |
| PB-02 Web Attack | 100411, 31103-31106, 100210, 100419 | reshape → create_iris_alert (kèm IOC srcip) → ai_triage → update_iris_alert | pb02,web → pb02,web,ai-triaged |
| PB-02 Approve Block | analyst gọi | reshape → get_alias → block_ip → apply_changes | – |
| PB-03 Malware | 87105, 100092 | reshape → create_iris_alert → ai_triage → update_iris_alert → tag_iris_malware | pb03,malware,&lt;agent&gt; → pb03,malware |
| PB-04 Mail Phishing | 100810, 100811, 100812 | reshape → [create_iris_alert ∥ vt_lookup] → ai_triage → update_iris_alert | pb04,phishing,quarantined → pb04,phishing,quarantined,ai-triaged |
| PB-04 Mail Decision | analyst gọi | reshape → wazuh_auth → run_decision | – |
| PB-05 Ransomware | 100600, 100601, 100602 | reshape → create_iris_alert → ai_triage → update_iris_alert | pb05,ransomware,isolated → …,ai-triaged |

### PB01-SCAN

Nhánh chặn chỉ chạy khi đủ điều kiện run_if của get_alias; IP quản trị bị bỏ qua dù có cảnh báo.

![Hình 1](images/01.png)

Xem tệp [`workflows/pb01-scan.yaml`](workflows/pb01-scan.yaml).

### PB-02 Web Attack và PB-02 Approve Block

![Hình 2](images/02.png)

![Hình 3](images/03.png)

Xem tệp [`workflows/pb02-web-attack.yaml`](workflows/pb02-web-attack.yaml).

### PB-03 Malware

![Hình 4](images/04.png)

Xem tệp [`workflows/pb03-malware.yaml`](workflows/pb03-malware.yaml).

### PB-04 Mail Phishing và PB-04 Mail Decision

![Hình 5](images/05.png)

![Hình 6](images/06.png)

Xem tệp [`workflows/pb04-mail.yaml`](workflows/pb04-mail.yaml).

### PB-05 Ransomware

![Hình 7](images/07.png)

Xem tệp [`workflows/pb05-ransomware.yaml`](workflows/pb05-ransomware.yaml).

---
[← Về trang chính](../README.md)
