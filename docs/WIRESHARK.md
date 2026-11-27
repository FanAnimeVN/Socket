# Hướng dẫn chụp Wireshark cho báo cáo

**Phụ trách:** Ngọc (cả nhóm hiểu để giải thích). Đề yêu cầu (mục 7): ảnh chụp cho thấy **gói UDP broadcast**
và **bắt tay 3 bước của TCP**, kèm giải thích ngắn.

## 0. Hai cách tạo ảnh Wireshark

### Cách A — Chụp trên 2 máy Windows thật (ưu tiên nếu demo trên 2 laptop)
1. Cài Wireshark + **Npcap** trên 1 trong 2 máy.
2. Mở Wireshark, chọn card Wi-Fi hoặc Ethernet đang kết nối cùng mạng (hotspot điện thoại / router riêng).
3. Chụp theo mục 1 và 2 bên dưới, khoanh đỏ (hoặc chạy `capture_wireshark_wsl.py --pcap <file.pcapng>`).

### Cách B — Tự động hóa bằng script qua WSL (khi WSL trên máy đã bật lại bình thường)
1. Nếu có file `.pcapng` đã bắt trên 2 máy thật, chạy:
   `python tests/capture_wireshark_wsl.py --pcap duong/dan/file.pcapng`
2. Hoặc bắt trực tiếp trong WSL:
   `python tests/capture_wireshark_wsl.py --capture`
Script sẽ tự mở Wireshark 4.6.4, chụp `docs/img/udp_broadcast.png` và `docs/img/tcp_handshake.png`, khoanh khung đỏ rồi gọi `python tests/make_report_pdf.py` để chèn ảnh vào mục 7 của `docs/BAO_CAO.pdf`.

## 1. Chụp UDP broadcast
1. Filter: `udp.port == 9999`
2. Chạy `lanchat.py` trên máy. Cứ mỗi 3 giây phải thấy một gói `HELLO|<tên>|<port>|<status>`.
3. Bấm vào một gói và mở 3 vùng chi tiết:
   - *Internet Protocol*: **Destination** là địa chỉ broadcast (`255.255.255.255` hoặc `x.x.x.255`).
   - *User Datagram Protocol*: **Destination Port: 9999**.
   - *Data*: chuỗi `HELLO|...`.

## 2. Chụp TCP three-way handshake
1. **Bắt đầu capture TRƯỚC khi gõ `/chat`.** Filter: `tcp.port == 5000` (hoặc cổng máy nghe) hay `tcp.flags.syn == 1`.
2. Trên máy A gõ `/chat B`. Phải thấy **3 gói đầu tiên**:
   - `#1`: A → B (`SYN`)
   - `#2`: B → A (`SYN, ACK`)
   - `#3`: A → B (`ACK`)
   - `#4`: A → B (`PSH, ACK` chứa `HI|A|chat|`)
3. Tùy chọn: chuột phải gói dữ liệu → *Follow → TCP Stream* để thấy rõ khung `HI` và `MSG|<bytes>|`.

## 3. Lưu ảnh và xuất lại PDF
Lưu đúng hai đường dẫn:
- `docs/img/udp_broadcast.png`
- `docs/img/tcp_handshake.png`

Sau đó chạy:
```powershell
python tests/make_report_pdf.py
```
Báo cáo `docs/BAO_CAO.md` đã gắn sẵn hook tự động nhận hai ảnh này và chèn vào Mục 7 của `docs/BAO_CAO.pdf`.
