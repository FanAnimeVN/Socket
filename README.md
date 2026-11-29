# LAN Chat & File Sharing (TCP + UDP Sockets)

Ứng dụng chat và truyền tập tin ngang hàng (peer-to-peer) chạy trên giao diện console, viết bằng **Python thuần (chỉ dùng thư viện chuẩn, không cần `pip install`)**.

- **UDP (`SOCK_DGRAM`)**: tự động phát hiện peer trong mạng LAN/VPN (broadcast mỗi 3 giây trên cổng `9999`), đồng bộ trạng thái `online` / `away`, phát hiện offline sau 10 giây.
- **TCP (`SOCK_STREAM`)**: chat đa kết nối đồng thời (lưu tin nhắn của người khác vào hàng đợi `unread`) và truyền tập tin song song ở thread riêng kèm tiến độ %.
- **Console UI**: giữ nguyên dòng chữ đang gõ dở khi có tin nhắn mới đến (`msvcrt` trên Windows, `termios` trên Linux/macOS).

**Nhóm 3.1 (Lớp 25C04):**
- Lê Nhật Huy (`25127198`) — Giao thức & framing, chat TCP, điều phối CLI, tổng hợp báo cáo
- Trần Nguyễn Hồng Ngọc (`25127216`) — Phát hiện peer UDP, kiểm thử liên máy macOS, Wireshark & tài liệu
- Trịnh Minh Phong (`24127102`) — Giao diện console giữ nguyên dòng nhập, truyền tập tin

## Cấu trúc dự án

Cấu trúc phân tầng **8 module gốc** gọn nhẹ (chạy trực tiếp bằng `python lanchat.py`, mỗi tệp `<= 300` dòng):

```
Socket/
├─ lanchat.py        Điểm vào CLI (--name, --port, --bcast), khởi động luồng và bảng lệnh
├─ config.py         Hằng số hệ thống (cổng UDP 9999, chu kỳ 3s, timeout 10s, khối 64 KB)
├─ state.py          Kho trạng thái dùng chung bảo vệ bằng Lock (peers, connections, unread)
├─ protocol.py       Khung tin TCP (HI / MSG / FILE / BYE) và vòng lặp đọc đủ byte
├─ discovery.py      UDP broadcast phát hiện peer, trạng thái online/away, kiểm tra trùng tên
├─ tcp_chat.py       TCP acceptor, mỗi kết nối 1 luồng nhận, /chat, /leave, bộ đếm unread
├─ filetransfer.py   Gửi/nhận file qua kết nối TCP riêng, báo tiến độ 10%, làm sạch tên file
├─ ui.py             Đọc từng phím vào bộ đệm và cơ chế 3 bước vẽ lại dòng nhập
├─ downloads/        Thư mục mặc định lưu các tập tin nhận được
├─ exercises/        Bài tập Milestone 1 (TCP echo, UDP broadcast thử nghiệm)
├─ tests/            64 kiểm thử tự động + script dựng sơ đồ và xuất báo cáo PDF
└─ docs/
   ├─ BAO_CAO.pdf    Báo cáo đồ án hoàn chỉnh (16 trang chuẩn HCMUS, đủ ảnh Wireshark)
   ├─ BAO_CAO.md     Mã nguồn Markdown của báo cáo (kèm report_cover.html & report_style.css)
   ├─ PROTOCOL.md    Đặc tả chi tiết giao thức UDP HELLO & 4 frame TCP
   ├─ img/           Sơ đồ kiến trúc, minh họa terminal và 2 ảnh chụp Wireshark 4.6.4
   └─ evidence/      Log kiểm thử tự động, console thật, byte trên dây và chạy 2 máy thật
```

## Cài đặt & Yêu cầu

Chỉ cần **Python 3.8+** (đã kiểm chứng trên Python 3.11.9 – Windows 11 và Python 3.9.6 – macOS; trên macOS/Linux dùng `python3`), **không cần cài thêm gói ngoài**.

```bash
python --version
```

*(Để xuất lại PDF từ `docs/BAO_CAO.md` cần thêm `pymupdf` và Microsoft Edge / Google Chrome: `python tests/make_report_pdf.py`.)*

## Hướng dẫn chạy

### 1. Chạy nhiều tiến trình trên một máy (Windows / macOS / Linux)
Mở 2–3 cửa sổ terminal, mỗi cửa sổ dùng một `--name` và `--port` khác nhau:

```bash
python lanchat.py --name Huy   --port 5001
python lanchat.py --name Ngoc  --port 5002
python lanchat.py --name Phong --port 5003
```

*(Nếu máy đang offline, thêm `--bcast 127.255.255.255`; trên macOS dùng `python3` và lưu ý cổng `5000` mặc định thường bị AirPlay Receiver chiếm sẵn nên dùng `--port 5001` trở lên.)*

### 2. Chạy trên 2 máy thật (LAN / Hotspot / ZeroTier)
1. Đặt hai máy vào cùng một phân đoạn mạng (Wi-Fi/hotspot điện thoại hoặc ZeroTier LAN).
2. Chạy chương trình với tên khác nhau trên hai máy; nếu máy có nhiều card ảo (WSL, VPN, ZeroTier) hoặc trên macOS, chỉ rõ địa chỉ broadcast của đúng mạng dùng `--bcast`:
   - Windows: `python lanchat.py --name Huy --bcast 10.19.255.255`
   - macOS: `python3 lanchat.py --name Ngoc --port 5001 --bcast 10.19.255.255`
3. Lần đầu chạy, bấm **Allow** nếu Windows Firewall hoặc macOS Local Network hỏi quyền.
4. Tìm địa chỉ broadcast nhanh: `ipconfig` (Windows) hoặc `ifconfig en0 | grep broadcast` (macOS).

| Tham số CLI | Ý nghĩa |
|---|---|
| `--name` | Tên hiển thị, bắt buộc, duy nhất, không dấu cách, không chứa `\|`, tối đa 20 ký tự |
| `--port` | Cổng TCP lắng nghe của máy mình (mặc định `5000`) |
| `--bcast` | Địa chỉ broadcast UDP (mặc định `255.255.255.255`) |

## Các lệnh trong chương trình

| Lệnh | Chức năng |
|---|---|
| `/list` | Hiển thị danh sách peer online (số thứ tự, tên, IP, trạng thái, số tin chưa đọc) |
| `/chat <tên\|số>` | Mở hoặc chuyển sang cửa sổ chat với peer; kết nối cũ vẫn giữ ngầm |
| `<văn bản>` | Gửi tin nhắn tới đối tác đang chat |
| `/send <file>` | Gửi tập tin tới đối tác đang chat qua kết nối TCP riêng kèm tiến độ % |
| `/leave` | Đóng cuộc trò chuyện hiện tại |
| `/status <online\|away>` | Đổi trạng thái hiện diện và quảng bá ngay qua UDP |
| `/help` | Hiển thị danh sách lệnh |
| `/quit` | Thoát chương trình an toàn |

## Kiểm thử

Chạy toàn bộ **64 kiểm thử tự động** (đơn vị, kiến trúc AST, xử lý `'à'`/`\xe0`, đầu-cuối 3 peer và byte trên dây):

```bash
python -m unittest discover -s tests -t . -v
```

Nếu cổng UDP `9999` đang có tiến trình chat thật chạy ngầm, có thể chạy nhanh 60 test không cần mạng:

```powershell
$env:SKIP_NETWORK_TESTS="1"; python -m unittest discover -s tests -t . -v
```

Dựng lại minh chứng và ảnh báo cáo:

```bash
python tests/make_diagrams.py
python tests/make_diagrams_proto.py
python tests/make_terminal_figures.py
python tests/make_report_pdf.py
```

## Tổng hợp kết quả đạt được

- **64/64 test tự động** đạt trên cả **Windows 11** và **macOS** (`tests/`).
- **Kiểm chứng thực địa 2 máy khác HĐH:** Windows 11 ↔ Ubuntu 26.04 (truyền file `5 MB` khớp SHA-256) và 2 laptop vật lý **Windows 11 ↔ macOS** qua ZeroTier (chat tiếng Việt, `termios` giữ nguyên dòng gõ dở trên Terminal thật, Windows → macOS `6,4 MB` & macOS → Windows `2,8 MB` khớp SHA-256 `25CE193D...03BB`).
- **Phân tích Wireshark 4.6.4:** đã bắt và chú thích đầy đủ gói UDP broadcast `HELLO` (`udp.port == 9999`) và bắt tay 3 bước TCP (`SYN`, `SYN-ACK`, `ACK`) + frame `HI` trong [docs/BAO_CAO.pdf](docs/BAO_CAO.pdf).
- **Phạm vi thiết kế & hướng mở rộng:** Phiên bản thuần thư viện chuẩn dùng bộ vẽ lại 1 dòng theo phương án `option_b` của đề (đã khắc phục gõ `'à'`/`\xe0` trên Windows qua `msvcrt.kbhit()`); định hướng mở rộng gồm `FILE_OK` + SHA-256, chat nhóm nhiều người, `prompt_toolkit` (dòng dài/dán Unicode) và bọc TLS (`ssl`).
