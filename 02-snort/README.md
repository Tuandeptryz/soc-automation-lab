# Cài đặt, cấu hình Snort

![Hình 1](images/01.png)

System → Package Manager → Available Packages: tìm gói snort và cài đặt.

![Hình 2](images/02.png)

![Hình 3](images/03.png)

| Mục đã tick | Ý nghĩa |
|---|---|
| Enable ET Open | Cho phép tải bộ rule Emerging Threats Open – open-source, rất mạnh về malware / exploit / APT |
| Enable OpenAppID | Kích hoạt tính năng nhận diện ứng dụng dựa trên DPI (Deep Packet Inspection), ví dụ: phát hiện traffic là Facebook, Skype, SSH, Dropbox… thay vì chỉ dựa vào port |
| Enable AppID Open Text Rules | Tải rule bổ sung để AppID nhận diện chính xác hơn |
| <br>Enable FEODO Tracker Botnet C2 IP Rules | Bật rule theo dõi và chặn các kết nối tới IP thuộc về botnet Feodo / Emotet / Geodo – cực kỳ giá trị để phát hiện máy bị nhiễm malware đang kết nối về C2 (Command and Control) |

![Hình 4](images/04.png)

Tại tab Snort Interfaces nhấn Add, thêm Snort cho các giao diện cần theo dõi (WAN, DMZ).

![Hình 5](images/05.png)

Chuyển sang mục Categories, ở đây sẽ chứa những rule muốn thêm vào cho interface này

![Hình 6](images/06.png)

Ở đây bao gồm các danh sách các rules

![Hình 7](images/07.png)

Chọn các rule cần thiết để điều chỉnh, nhấn enable all rồi apply.

![Hình 8](images/08.png)

Thử nmap qua WAN

![Hình 9](images/09.png)

![Hình 10](images/10.png)

Có thể thấy rất nhiều thông báo về nmap.

---
[← Về trang chính](../README.md)
