# Cấu hình máy thật (Windows): máy quản trị và máy phân tích

Máy thật có 2 vai trò: quản trị từ phía WAN (192.168.56.1) và nạn nhân tuan ở LAN2 (192.168.30.2). Hai route tĩnh cho máy thật đi qua pfSense bằng cổng LAN2.

```bat
route -p add 192.168.20.0 mask 255.255.255.0 192.168.30.1
route -p add 192.168.10.0 mask 255.255.255.0 192.168.30.1
```

![Hình 1](images/01.png)

Thunderbird, tài khoản nạn nhân:

| Trường | IMAP (nhận) | SMTP (gửi) |
|---|---|---|
| Server | 192.168.10.129 | 192.168.10.129 |
| Cổng | 143 | 25 |
| Bảo mật kết nối | None | None |
| Xác thực | Normal password | No authentication |
| Username | tuan | (trống) |
| Mật khẩu | Matkhau@123 |  |

---
[← Về trang chính](../README.md)
