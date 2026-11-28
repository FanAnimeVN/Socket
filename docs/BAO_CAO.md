## Bảng thông tin thành viên

| MSSV | Họ và tên | Đóng góp | Tỷ lệ đóng góp | Chữ ký |
|:---:|---|---|---:|:---:|
| 24127102 | Trịnh Minh Phong | Giao diện console vẽ lại dòng nhập (`ui.py`), truyền tập tin (`filetransfer.py`) | 100% | ![Chữ ký Trịnh Minh Phong](img/signatures/sig_24127102_phong.png) |
| 25127198 | Lê Nhật Huy | Giao thức & framing (`protocol.py`), chat TCP (`tcp_chat.py`), điều phối (`lanchat.py`), tổng hợp báo cáo | 100% | ![Chữ ký Lê Nhật Huy](img/signatures/sig_25127198_huy.png) |
| 25127216 | Trần Nguyễn Hồng Ngọc | Phát hiện peer UDP (`discovery.py`), ma trận kiểm thử, hướng dẫn Wireshark & tài liệu | 100% | ![Chữ ký Trần Nguyễn Hồng Ngọc](img/signatures/sig_25127216_ngoc.png) |

<!-- pagebreak -->

<!-- toc -->

<!-- pagebreak -->

## Thông tin chung

#### Môi trường thực hiện

| Thành phần | Giá trị dùng trong toàn bộ đồ án |
|---|---|
| Nhóm thực hiện | **Nhóm 3.1 – Lớp 25C04** (Trịnh Minh Phong – 24127102, Lê Nhật Huy – 25127198, Trần Nguyễn Hồng Ngọc – 25127216) |
| Ngôn ngữ & thư viện | Python 3.11.9, chỉ dùng thư viện chuẩn (`socket`, `threading`, `argparse`, `os`, `sys`, `time`, `msvcrt`/`termios`), gọi trực tiếp Socket API gốc |
| Nút Windows 11 | Windows 11 (`172.30.160.1` và `10.19.255.248:5000`), chạy `lanchat.py` chế độ console thật (`msvcrt.getwch()`) |
| Nút Linux (WSL 2) | Ubuntu 26.04 LTS (`172.30.173.98:5000`), kiểm chứng nhánh `termios` qua `pty` và chạy test Wireshark |
| Nút macOS (máy thật) | MacBook (`10.19.255.168:5001`, `--port 5001` tránh AirPlay cổng `5000`), kiểm chứng Terminal thật (`termios`) & 61/61 test |
| Mạng thử nghiệm | Subnet `172.30.160.0/20` (`--bcast 172.30.175.255`) và mạng ZeroTier `10.19.255.0/24` (`--bcast 10.19.255.255`, UDP `9999`) |
| Bắt gói & phân tích | `dumpcap` trên `eth0` (không đặt capture filter) và **Wireshark 4.6.4** (thu `lanchat_2hosts.pcapng`, 553 gói) |
| Kiểm thử & minh chứng | 61 kiểm thử tự động đạt 100% trên Windows & macOS (27–28/11/2026); log thực địa tại `docs/evidence/` |

#### Quy ước đọc báo cáo

- Tài liệu trình bày thiết kế kỹ thuật, phân tích giao thức và minh chứng thực nghiệm (không trích mã nguồn theo quy chuẩn báo cáo).
- Các **khung đỏ đánh số** trên hình ảnh (`Hình X – ô Y`) tương ứng trực tiếp với phần giải thích chi tiết trong văn bản.
- Toàn bộ log kiểm thử tự động, tương tác console Windows/macOS, chạy 2 máy thật và đối chiếu byte trên dây được lưu tại `docs/evidence/` (`two_hosts_test.txt`, `macos_test.txt`).

<!-- pagebreak -->

## 1. Giới thiệu và đối chiếu yêu cầu

### 1.1 Bối cảnh và lựa chọn giao thức UDP/TCP

Đồ án xây dựng ứng dụng **LAN Chat & File Sharing** hoạt động theo mô hình ngang hàng (peer-to-peer) trên giao diện dòng lệnh (console). Mọi người dùng chạy cùng một chương trình; hệ thống tự động phát hiện các thành viên trong mạng nội bộ, cập nhật trạng thái `online`/`away`, cho phép mở hội thoại TCP song song với nhiều người và truyền tập tin dung lượng lớn mà không làm gián đoạn luồng chat. Hai giao thức tầng giao vận được phối hợp theo đúng đặc tính kỹ thuật của từng tác vụ:

| Giao thức | Nhiệm vụ trong hệ thống | Lý do lựa chọn |
|---|---|---|
| UDP (`SOCK_DGRAM`) | Phát hiện peer và trạng thái `online`/`away` | Không cần thiết lập kết nối, hỗ trợ gửi broadcast tới toàn mạng con trên cổng `9999`; mất một datagram không ảnh hưởng vì chu kỳ lặp lại mỗi 3 giây. |
| TCP (`SOCK_STREAM`) | Chat văn bản và truyền tập tin nhị phân | Bảo đảm tin cậy, đúng thứ tự byte, không mất mát hay trùng lặp dữ liệu nhờ cơ chế xác nhận và kiểm soát luồng. |

### 1.2 Đối chiếu yêu cầu đề bài

| Yêu cầu đề bài | Giải pháp hiện thực | Minh chứng |
|---|---|---|
| Quảng bá UDP mỗi 3s, timeout 10s, thông báo vào/ra | Luồng phát `HELLO` và luồng nghe `recvfrom` giới hạn 1s (`discovery.py`) | Hình 7 – ô 3, test đầu-cuối |
| Trạng thái `online` / `away` qua UDP | Trường trạng thái nằm trong gói `HELLO`, đánh thức gửi ngay khi đổi | Hình 7, `session_TestA.txt` |
| Chat TCP đa peer, đếm tin chưa đọc (`unread`) | Mỗi kết nối TCP 1 luồng nhận; kho trạng thái khóa đồng bộ | Hình 7 – ô 1, ô 2 |
| Gửi file có tiến độ %, lưu `downloads/`, chat vẫn chạy | Kết nối TCP riêng + luồng `file-sender` đọc khối 64 KB | Hình 6, so khớp SHA-256 |
| Tin đến không làm vỡ dòng đang gõ dở | Đọc từng phím vào bộ đệm; khóa màn hình xóa-in-vẽ lại | Hình 5 – ô 1, ô 2, ô 3 |
| Giao thức tự thiết kế, xử lý stream framing | Gói `HELLO` và 4 frame `HI`, `MSG`, `FILE`, `BYE` theo số byte | Hình 3, Hình 7 – ô 4, ô 5 |
| Lệnh dòng lệnh chuẩn (`/list`, `/chat`, `/send`, `/leave`, `/status`, `/help`, `/quit`) | Bộ điều phối bảng lệnh tập trung tại `lanchat.py` | Hình 7, `session_TestA.txt` |

<!-- pagebreak -->

## 2. Kiến trúc tổng thể

### 2.1 Tổ chức phân tầng 8 module

Chương trình được tổ chức theo kiến trúc phân tầng phẳng gồm **8 module** (tổng 1.464 dòng gồm khoảng 880 dòng mã lệnh và 585 dòng chú thích tài liệu; tệp dài nhất 240 dòng). Mỗi module đảm nhiệm một trách nhiệm duy nhất và chỉ gọi xuống các tầng phụ thuộc thấp hơn, tuyệt đối không gọi ngược hoặc tạo phụ thuộc vòng.

![Hình 1. Kiến trúc phân tầng 8 module và hướng phụ thuộc tới Socket API](img/hinh1_kien_truc.png)

*Hình 1. Kiến trúc phân tầng 8 module: giao diện và điều phối nằm ở tầng trên, nghiệp vụ mạng ở tầng giữa, giao thức và kho dữ liệu có khóa ở tầng nền.*

### 2.2 Vai trò và chiều phụ thuộc giữa các module

| Module | Vai trò duy nhất | Phụ thuộc cho phép |
|---|---|---|
| `lanchat.py` | Điểm vào CLI (`--name`, `--port`, `--bcast`), khởi động luồng và bảng lệnh | Toàn bộ 7 module còn lại |
| `ui.py` | Quản lý console: đọc từng phím, giữ bộ đệm dòng nhập, khóa màn hình | Độc lập (chỉ gọi thư viện chuẩn) |
| `discovery.py` | Quảng bá và lắng nghe gói UDP `HELLO`, kiểm tra trùng tên 3,5 giây | `config`, `state`, `ui` |
| `tcp_chat.py` | Cổng lắng nghe TCP, chấp nhận kết nối, luồng nhận tin, `/chat`, `/leave` | `config`, `filetransfer`, `protocol`, `state`, `ui` |
| `filetransfer.py` | Gửi/nhận file qua kết nối TCP riêng, báo tiến độ 10%, làm sạch tên file | `config`, `protocol`, `state`, `ui` |
| `protocol.py` | Đọc/ghi frame `HI`, `MSG`, `FILE`, `BYE`; vòng lặp `recv_exact` và `recv_until` | `config` |
| `state.py` | Lưu trữ dùng chung giữa các luồng (`peers`, `connections`, `unread`, `history`) | `config` |
| `config.py` | Tập trung hằng số hệ thống (cổng UDP `9999`, chu kỳ `3s`, timeout `10s`, khối `64 KB`) | Không phụ thuộc |

<!-- pagebreak -->

## 3. Mô hình luồng và đồng bộ

### 3.1 Phân tách 6 loại luồng xử lý song song

Vì thao tác nhập phím và thao tác `recv()` trên socket TCP đều là lời gọi chặn (blocking), hệ thống tách thành 6 loại luồng chạy song song (tương ứng mục 5.1 và bản cập nhật ngày 09/11/2026 của đề bài: *TCP receiver — one per connection*).

![Hình 2. Mô hình 6 luồng xử lý song song và ranh giới chống deadlock hai khóa](img/hinh2_mo_hinh_thread.png)

*Hình 2. Quan hệ giữa các luồng, hai khóa không lồng nhau (`state._lock`, `ui._screen_lock`) và vùng tài nguyên được bảo vệ.*

| Luồng | Số lượng | Sự kiện chờ | Trách nhiệm chính |
|---|---|---|---|
| `Main` | 1 | Phím bấm từ bàn phím | Đọc phím vào bộ đệm, thực thi lệnh khi nhấn Enter, gửi frame `MSG` và `BYE` |
| `udp-broadcaster` | 1 (daemon) | Đồng hồ 3s hoặc `Event` | Gửi datagram `HELLO` tới địa chỉ broadcast cổng `9999`; đánh thức gửi ngay khi đổi `/status` |
| `udp-listener` | 1 (daemon) | Datagram UDP (tối đa 1s) | Phân tích `HELLO`, cập nhật `peers`, dọn peer im lặng quá 10s, báo online/offline |
| `tcp-acceptor` | 1 (daemon) | `accept()` trên cổng TCP | Tiếp nhận kết nối TCP mới và khởi tạo một luồng `tcp-receiver` riêng |
| `tcp-receiver` / `chat-receiver` | 1 / kết nối | `recv()` trên socket kết nối | Đọc frame `HI` để phân loại: kết nối `chat` thì vòng lặp nhận tin; kết nối `file` thì lưu tập tin |
| `file-sender` | 1 / lần gửi | Đọc đĩa & gửi qua TCP | Mở kết nối TCP riêng, đọc từng khối 64 KB gửi đi và báo tiến độ mà không chặn chat |

### 3.2 Quy tắc chống deadlock với hai khóa độc lập

Do `threading.Lock` chuẩn của Python không cho phép một luồng xin lại khóa mà chính nó đang giữ (non-reentrant), chương trình áp dụng ba nguyên tắc bất biến được minh họa ở đường ranh giới đỏ trong Hình 2: (1) mọi hàm trong `state.py` tự lấy/nhả `state._lock`, không in ra màn hình và không gọi lẫn nhau khi đang giữ khóa; (2) hai khóa `state._lock` và `ui._screen_lock` không bao giờ bị giữ đồng thời; (3) khi người dùng nhấn Enter, `ui.py` chỉ trích dòng chữ ra trong khóa màn hình rồi nhả khóa ngay trước khi gọi `handle_line()`. Toàn bộ các luồng nền đều là `daemon=True` và kiểm tra cờ dừng chung khi `/quit`.

<!-- pagebreak -->

## 4. Thiết kế giao thức

### 4.1 Gói quảng bá UDP và 4 loại frame TCP

TCP truyền dữ liệu dưới dạng dòng byte liên tục (byte stream) không có ranh giới gói tin: hai lần gọi gửi liên tiếp có thể gộp thành một lần đọc (như đã kiểm chứng thực nghiệm ở mục 6), hoặc một thông điệp dài có thể bị phân mảnh qua nhiều lần `recv()`. Do đó tầng ứng dụng định nghĩa gói quảng bá UDP và 4 loại frame TCP phân tách trường bằng dấu gạch đứng `|`.

![Hình 3. Cấu trúc gói UDP HELLO, 4 frame TCP và bảng giải mã từng byte UTF-8](img/hinh3_giao_thuc.png)

*Hình 3. Đặc tả gói UDP `HELLO`, định dạng 4 frame TCP và cấu trúc từng byte thực tế của chuỗi `MSG|9|Xin chào`.*

**Hai quyết định thiết kế trọng tâm:**
1. **Độ dài tính bằng byte UTF-8 thay vì số ký tự:** Chuỗi `"Xin chào"` gồm 8 ký tự nhưng chiếm **9 byte** do ký tự `'à'` mã hóa thành 2 byte `c3 a0` (Hình 3 – phần C). Nếu header ghi số ký tự (`8`), bên nhận đọc thiếu 1 byte và làm sai lệch toàn bộ các frame phía sau trên cùng luồng TCP.
2. **Bổ sung trường `kind` (`chat` hoặc `file`) trong frame `HI`:** So với mẫu gợi ý của đề bài, nhóm thêm trường phân loại kết nối ngay tại frame đầu tiên. Khi luồng `tcp-acceptor` nhận một kết nối mới từ địa chỉ IP của đối phương (với cổng nguồn ngẫu nhiên), trường `kind` cho biết chính xác kết nối này phục vụ hội thoại hay truyền tập tin riêng biệt, tránh tình trạng kết nối gửi file ghi đè lên kết nối chat đang mở.

<!-- pagebreak -->

### 4.2 Luồng trao đổi 5 pha và đọc frame an toàn

![Hình 4. Biểu đồ tuần tự 5 pha hoạt động giữa Peer A và Peer B](img/hinh4_luong_hoat_dong.png)

*Hình 4. Luồng trao đổi đầy đủ từ phát hiện ngang hàng (UDP), bắt tay 3 bước TCP, chat hai chiều, truyền tập tin song song tới đóng kết nối.*

**Cách bên nhận đọc frame an toàn (`protocol.read_frame`):** Bên nhận đọc từng byte đến dấu `|` đầu tiên bằng `recv_until` để xác định loại frame, đọc tiếp các trường văn bản/số của header (giới hạn tối đa 1.024 byte chống tràn bộ nhớ), sau đó dùng vòng lặp `recv_exact(sock, length)` đọc đủ chính xác số byte đã khai báo (tối đa 1 MB với tin nhắn; phần nội dung tin được phép chứa ký tự `|` vì đọc theo độ dài). Với frame `FILE`, header chỉ dừng ở dấu `|` sau kích thước để `filetransfer.receive_file` đọc trực tiếp từng khối ghi xuống đĩa.

| Tình huống lỗi giao thức | Bên phát hiện | Cơ chế xử lý |
|---|---|---|
| Header vượt quá 1.024 byte, `length` không phải số, loại frame lạ, `MSG` > 1 MB | Bên nhận | Ném `ValueError`, đóng riêng kết nối lỗi, tiến trình chính tiếp tục chạy |
| Kết nối TCP mới không gửi frame `HI` trong 5 giây | `tcp-acceptor` | Timeout và đóng socket ngay để tránh treo luồng nền |
| Nhận file mà 30 giây không nhận thêm byte nào hoặc bị ngắt giữa chừng | `receive_file` | Đóng luồng ghi, **xóa ngay tệp dở dang**, thông báo lỗi lên console |
| Đối phương mở kết nối `chat` mới trong khi vẫn còn kết nối cũ cùng tên | `tcp_chat` | Kết nối mới thay thế kết nối cũ; đóng kết nối cũ âm thầm (không báo lỗi giả) |

<!-- pagebreak -->

## 5. Chi tiết hiện thực các chức năng

### 5.1 Phát hiện peer và trạng thái (UDP)
Luồng phát gửi gói `HELLO|<tên>|<cổng_tcp>|<trạng_thái>` tới địa chỉ broadcast cổng `9999` mỗi 3 giây. Luồng nghe đặt `settimeout(1.0)` trên `recvfrom()` để cứ sau tối đa 1 giây dù mạng im lặng vẫn thực hiện kiểm tra dọn những peer không gửi tin quá 10 giây và báo `went offline`. Để chạy nhiều tiến trình trên một máy, socket nghe bật `SO_REUSEADDR` (và `SO_REUSEPORT` nếu hệ điều hành hỗ trợ) trước khi `bind("", 9999)`. Do danh sách peer có thể cùng IP khi thử nghiệm trên một máy, hệ thống dùng tên hiển thị làm khóa duy nhất: trước khi bắt đầu phát, hàm `find_name_owner` lắng nghe 3,5 giây (lớn hơn chu kỳ 3 giây của mọi peer); nếu thấy tên trùng sẽ từ chối khởi động kèm địa chỉ IP đang giữ tên.

### 5.2 Chat TCP đa kết nối và hàng đợi tin chưa đọc
Mỗi cặp người dùng duy trì tối đa một kết nối chat hai chiều, cho phép gửi và nhận độc lập. Khi chuyển sang trò chuyện với người khác bằng `/chat <tên|số>`, kết nối cũ vẫn được giữ nguyên trong `state.connections`: tin nhắn đến từ người không phải đối tác hiện tại được lưu vào hàng đợi `unread`, đồng thời hiển thị thông báo kèm số tin chưa đọc. Khi người dùng quay lại `/chat` với họ, các tin chưa đọc được in bù theo thứ tự rồi đặt lại bộ đếm về 0. Để tránh hai luồng cùng gọi `sendall()` làm trộn byte, toàn bộ frame `MSG` và `BYE` đều chỉ do luồng chính gửi đi. Khi chủ động `/leave`, chương trình gỡ kết nối khỏi `state` trước rồi mới gọi `shutdown(SHUT_RDWR)` và `close()`, giúp luồng nhận phân biệt được thao tác đóng chủ ý với sự cố đứt mạng.

### 5.3 Giao diện console: giữ nguyên chữ gõ dở khi có tin đến
Thay vì dùng thư viện ngoài, nhóm chọn phương án đọc từng phím (`msvcrt.getwch()` trên Windows, `termios` trên Linux/macOS) lưu vào bộ đệm riêng. Khi có thông báo hoặc tin nhắn mới từ luồng nền, hàm `ui.show_message()` giữ `ui._screen_lock` và thực hiện tuần tự 3 bước: (1) xóa dòng nhập hiện tại bằng `\r\033[K`, (2) in dòng tin mới và xuống dòng, (3) vẽ lại dấu nhắc `> ` cùng toàn bộ chữ trong bộ đệm. Phím Backspace vẽ lại cả dòng nên hoạt động chính xác với ký tự tiếng Việt có dấu. Khi đầu vào là pipe (phục vụ kiểm thử tự động), UI chuyển sang chế độ đọc dòng bỏ qua mã ANSI.

![Hình 5. Cơ chế 3 bước vẽ lại dòng nhập và minh chứng trên console Windows thật](img/hinh5_console_redraw.png)

*Hình 5. Phía trên: chu trình 3 bước xóa-in-vẽ lại. Phía dưới: ảnh kết quả đọc từ bộ đệm màn hình console Windows thật khi tin đến giữa lúc đang gõ `"you can che"` (ô 1, ô 2) và sau khi nhấn Backspace sửa bằng tiếng Việt (ô 3).*

<!-- pagebreak -->

### 5.4 Truyền tập tin song song qua kết nối TCP riêng
Lệnh `/send <file>` khởi tạo một luồng `file-sender` riêng biệt mở kết nối TCP mới gửi `HI|<tên>|file|` kèm `FILE|<tên_file>|<kích_thước>|`, sau đó đọc tuần tự từng khối 64 KB từ đĩa để không tiêu tốn RAM với tệp lớn. Tiến độ chỉ in mỗi mốc 10% qua `show_message()` nhằm tránh làm trôi màn hình chat. Phía nhận lọc bỏ đường dẫn cha (`os.path.basename`), thay thế ký tự cấm của Windows và tên thiết bị dành riêng (`CON`, `NUL`, ...), mở tệp ở chế độ tạo mới độc quyền (`"xb"`) để tự động đánh số `tên(1).đuôi` nếu trùng tên mà không bao giờ ghi đè dữ liệu cũ. Nếu kết nối đứt hoặc thiếu byte so với `<kích_thước>`, tệp dở dang được xóa ngay lập tức.

![Hình 6. Truyền tập tin 3 MB song song với chat trên hai tiến trình thật](img/hinh6_gui_file.png)

*Hình 6. Truyền tệp 3,0 MB từ `TestA` sang `TestB`: tin nhắn chat `"chat during transfer"` đi qua bình thường trong khi tiến độ được cập nhật mỗi 10% (ô 1, ô 2) và bên nhận lưu an toàn vào `downloads/` (ô 3).*

### 5.5 Tổng hợp xử lý lỗi và ổn định
Mọi ngoại lệ mạng (`ConnectionError`, `TimeoutError`, `OSError`) đều được bắt cục bộ tại luồng xử lý kết nối hoặc luồng thực thi lệnh. Người dùng được thông báo rõ ràng khi: gõ sai lệnh (`/help`), mở chat với chính mình hoặc tên không tồn tại, kết nối tới peer vừa tắt đột ngột (quá thời gian chờ tối đa 3 giây), gửi tệp không tồn tại hoặc chưa chọn đối tác, khởi động trùng tên peer hoặc trùng cổng TCP (trên Windows bật `SO_EXCLUSIVEADDRUSE` để ngăn hai tiến trình cùng chiếm một cổng TCP gây lạc gói).

<!-- pagebreak -->

## 6. Kiểm thử và minh chứng thực nghiệm

### 6.1 Kiểm thử 4 lớp và thí nghiệm cơ sở

Hệ thống được kiểm chứng qua 4 lớp kiểm thử độc lập (tổng **61 kiểm thử tự động** chạy lại ngày 27/11/2026 đạt 100% trong 25,6 giây, chi tiết tại `docs/evidence/test_results.txt`):
1. **Kiểm thử đơn vị & quy tắc dự án (57 test):** Kiểm tra framing, `recv_exact`, `HELLO`, `state.py` dưới tranh chấp 8 luồng ghi đồng thời, làm sạch tên file, xóa file dở khi ngắt giữa chừng, giả lập UI và kiểm tra cấu trúc AST (`tests/test_project_rules.py`).
2. **Kiểm thử đầu-cuối 3 peer thật (3 test):** Chạy 3 tiến trình thật qua UDP/TCP thật, chat đa peer, gửi tệp 3 MB (kiểm tra trùng khớp mã băm SHA-256), tạo lỗi và tắt đột ngột một tiến trình.
3. **Quan sát byte trên dây & Thí nghiệm Milestone 1:** Dùng peer giả bắt từng byte thực tế gửi ra từ chương trình thật (`wire_format.txt`). Ngoài ra, hai thí nghiệm cơ sở cho thấy: (a) hai lần `sendall(b"Hello")` và `sendall(b"World")` liền nhau bị bên nhận gộp thành một lần `recv` trả về `b"HelloWorld"` (chứng minh nhu cầu framing); (b) bind 2 socket UDP cùng cổng không bật `SO_REUSEADDR` trên Windows gây lỗi `[WinError 10048]`.
4. **Kiểm thử tương tác console Windows thật & Thử nghiệm phá lỗi (5 mutation checks):** Bơm phím thật bằng Win32 API `WriteConsoleInputW` và đọc màn hình bằng `ReadConsoleOutputCharacterW`. Đã cố ý gây 5 lỗi kinh điển (đếm ký tự thay byte, đọc thiếu byte, giữ file dở, mất dòng gõ, bỏ đếm unread) và cả 5 lần bộ test đều phát hiện đỏ.

![Hình 7. Minh chứng phiên chạy thật 3 peer và các chuỗi byte thật bắt được trên dây](img/hinh7_phien_chat_wire.png)

*Hình 7. Trái: phiên chạy thật của `TestA` ghi nhận thông báo unread từ `TestC` (ô 1), đọc bù khi chuyển chat (ô 2) và đổi trạng thái. Phải: byte thật bắt được trên dây gồm gói `HELLO` (ô 3), `MSG|9|Xin chào` 9 byte (ô 4) và kết nối file riêng (ô 5).*

<!-- pagebreak -->

### 6.2 Ma trận kiểm chứng lỗi và thử nghiệm 2 máy khác HĐH

| # | Tình huống kiểm thử (Ma trận lỗi mục 9) | Phương pháp kiểm chứng | Kết quả |
|---|---|---|---|
| 1–2 | Peer thoát `/quit` hoặc bị tắt đột ngột | Đầu-cuối 3 peer (`test_end_to_end.py`) | Đạt |
| 3–4 | `/chat` người vừa offline, tên không tồn tại, chính mình | Đầu-cuối (timeout 3s / thông báo lỗi) | Đạt |
| 5–7 | `/send` file thiếu, chưa `/chat`, đứt giữa lúc nhận | Đơn vị + đầu-cuối (xóa file dở) | Đạt |
| 8–10 | Lệnh sai, unread peer thứ 3, tiếng Việt / `\|` / emoji | Đơn vị + byte thật trên dây | Đạt |
| 11–13 | Trùng tên peer, trùng cổng TCP, truyền file 3 MB khi chat | Đầu-cuối + đối chiếu SHA-256 | Đạt |
| 14 | Tin đến khi đang gõ dở trên console thật | Win32 `WriteConsoleInputW` (Hình 5), Linux `pty` & macOS Terminal thật (`termios`) | Đạt |
| 15 | Vận hành liên mạng **2 nút khác HĐH / khác máy** | Windows 11 ↔ Ubuntu 26.04 (5 MB SHA-256 `71bed473...edbe`) & 2 laptop thật Windows 11 (`10.19.255.248`) ↔ macOS (`10.19.255.168:5001`, gửi `6,4 MB` & nhận `2,8 MB` SHA-256 `25CE193D...03BB`) | **Đạt** |

<!-- pagebreak -->

## 7. Phân tích gói tin với Wireshark

Nhóm chạy đồng thời `Huy` trên **Windows 11 (`172.30.160.1:5000`)**, `Ngoc` và `Phong` trên **Ubuntu 26.04 (`172.30.173.98:5000` và `:5002`)**, dùng `dumpcap` trên `eth0` (không đặt capture filter) thu được `lanchat_2hosts.pcapng` (553 gói) và phân tích bằng **Wireshark 4.6.4**.

### 7.1 Phân tích gói tin UDP Broadcast (cổng 9999)

![Hình 8. Ảnh Wireshark bắt gói UDP broadcast HELLO trên cổng 9999](img/udp_broadcast.png)

*Hình 8. Filter `udp.port == 9999`: chu kỳ quảng bá 3 giây tới `172.30.175.255` (ô 1), địa chỉ nguồn/đích IPv4 (ô 2), cổng đích UDP `9999` (ô 3) và dữ liệu `HELLO|Ngoc|5000|online` 22 byte (ô 4).*

UDP là giao thức phi kết nối nên không có bước bắt tay; chỉ một datagram duy nhất gửi tới địa chỉ broadcast của mạng con (`172.30.175.255`, Hình 8 – ô 2) trên cổng `9999` (ô 3) là đủ thông báo hiện diện tới mọi peer cùng phân đoạn mạng mà không cần biết trước địa chỉ IP của họ (router cũng không chuyển tiếp broadcast ra ngoài mạng LAN). Trong danh sách gói (ô 1), cặp gói `#180–#182` (`t = 3,817 s`) lặp lại đúng sau 3 giây tại `#202–#204` (`t = 6,817 s`), còn gói `#221` (`t = 7,444 s`) gửi ngay khi đổi `/status away`. Chu kỳ 3 giây cân bằng giữa độ tươi danh sách và lưu lượng mạng; mất một gói UDP chấp nhận được vì 3 giây sau có gói mới.

### 7.2 Phân tích bắt tay 3 bước TCP và frame HI

![Hình 9. Ảnh Wireshark bắt tay 3 bước TCP (SYN, SYN-ACK, ACK) và gói dữ liệu HI](img/tcp_handshake.png)

*Hình 9. Filter `tcp.stream eq 8`: 3 gói bắt tay `#224–#226` (ô 1), gói `#227` mang frame `HI|Huy|chat|` ngay sau bắt tay (ô 2), cặp cổng `57540 → 5000` (ô 3) và `Seq=0`, cờ `0x002 (SYN)` của gói khởi tạo (ô 4).*

Khi `Huy` gõ `/chat Ngoc`, hệ điều hành thực hiện 3 gói bắt tay ở `tcp.stream eq 8` (ô 1): (1) gói `#224` (`t = 7,748568 s`) từ `172.30.160.1:57540 → 172.30.173.98:5000` mang cờ `SYN (0x002)`, `Seq = 0` (ô 3, ô 4); (2) gói `#225` (`t = 7,748614 s`) từ cổng `5000` trả lời `SYN, ACK` với `Ack = 1` và `Seq = 0` (chỉ số tương đối); (3) gói `#226` xác nhận `ACK` (`Seq = 1, Ack = 1`). Ba bước giúp đồng bộ hóa bộ đếm `Seq/Ack` hai chiều trước khi truyền byte. Ngay sau đó 16 ms, gói `#227` (`PSH, ACK`, `Len = 12`, ô 2) mang frame `HI|Huy|chat|`, và gói `#229` (`Len = 37`) mang `MSG|30|Xin chào Ngọc | test 2 máy`.

<!-- pagebreak -->

## 8. Khó khăn gặp phải và hướng giải quyết

| # | Khó khăn kỹ thuật | Nguyên nhân gốc rễ | Giải pháp đã áp dụng |
|---|---|---|---|
| 1 | Tin nhắn dính nhau hoặc cắt giữa chừng | TCP là luồng byte, không có ranh giới gói | Gắn header độ dài; dùng `recv_until` + `recv_exact(N)` |
| 2 | Tiếng Việt có dấu làm lệch khung tin | `len(str)` đếm ký tự nhỏ hơn byte UTF-8 | Header ghi `len(text.encode("utf-8"))`; `MSG\|9\|Xin chào` |
| 3 | Windows không báo lỗi bind trùng TCP | `SO_REUSEADDR` Windows cho phép bind trùng | Bật `SO_EXCLUSIVEADDRUSE` để từ chối cổng đã chiếm (`10048`) |
| 4 | Nhiều tiến trình cùng nghe UDP 9999 | Mặc định một cổng chỉ gắn cho một socket | Bật `SO_REUSEADDR` / `SO_REUSEPORT` (macOS/Linux) trước `bind` |
| 5 | Tự nhận broadcast mình; trùng tên | Broadcast quay vòng mọi socket cùng cổng | Bỏ gói trùng tên mình; nghe 3,5s lúc khởi động chặn trùng tên |
| 6 | Treo app nếu chạy lệnh trong khóa UI | `threading.Lock` không cho xin khóa lồng | Trong `ui._take_line`, lấy dòng ra rồi nhả khóa trước chạy lệnh |
| 7 | Luồng nhận báo lỗi giả khi `/leave` | Đóng socket từ luồng chính làm `recv()` lỗi | Gỡ kết nối khỏi `state` trước rồi mới `shutdown` + `close()` |
| 8 | Kết nối gửi file ghi đè kết nối chat | Cả hai kết nối đi vào cùng cổng TCP nghe | Thêm trường `kind` (`chat`/`file`) vào frame `HI` đầu kết nối |
| 9 | Kết nối rác / bên gửi im gây kẹt luồng | `recv()` mặc định chờ vô hạn | Timeout 5s chờ `HI`, 30s khi nhận file; xóa ngay tệp dở |
| 10 | Tên tệp độc hại (`../../`) ghi đè | Tin chuỗi tên tệp đến từ mạng | Lọc `os.path.basename`, thay ký tự cấm, mở `"xb"` không ghi đè |
| 11 | Broadcast lạc trên máy nhiều card ảo | `255.255.255.255` đi qua card mặc định | Truyền `--bcast` đúng subnet (WSL `.175.255`, ZeroTier `.255.255`) |
| 12 | Cổng TCP 5000 trên macOS báo đã chiếm | AirPlay Receiver (`ControlCenter`) giữ 5000 | Đổi `--port 5001`; gói `HELLO` tự quảng bá cổng thật cho Windows |

## 9. Hạn chế, hướng phát triển và tài liệu tham khảo

**Hạn chế đã biết:** (1) Vẽ lại dòng nhập thủ công chưa hỗ trợ dòng gõ dài tràn xuống dòng mới, phím mũi tên/Home/End và emoji độ rộng kép; (2) trên Windows (`cmd.exe`), `msvcrt.getwch()` coi `"\xe0"` là tiền tố phím đặc biệt 2 byte nhưng mã Unicode của `'à'` (`U+00E0`) đúng bằng `'\xe0'`, nên khi gõ trực tiếp `'à'` bị nuốt cùng phím kế tiếp (vd. `"vài"` thành `"v"`); (3) `"Done"` phía gửi nghĩa là đẩy hết byte vào buffer TCP chứ chưa chờ xác nhận ghi đĩa từ bên nhận; (4) dữ liệu truyền rõ, chưa mã hóa TLS.

**Hướng phát triển:** Bổ sung khung xác nhận hoàn tất tệp kèm SHA-256 (`FILE_OK`), phòng chat nhóm nhiều người, thay bộ đọc phím thô bằng `prompt_toolkit` (khắc phục triệt để xung đột `\xe0` / dòng dài / mũi tên), và mã hóa TCP bằng `ssl` (TLS).

**Tài liệu tham khảo:**
1. Đề bài đồ án *Socket Programming Project: LAN Chat & File Sharing* (cập nhật 09/11/2026) và mã mẫu tham khảo (`udp_broadcast_demo.py`, `option_b_manual_redraw.py`).
2. RFC 768 (*User Datagram Protocol*) & RFC 9293 (*Transmission Control Protocol*).
3. Hall, B., *Beej's Guide to Network Programming — Using Internet Sockets*.
4. Python 3.11 Standard Library Documentation (`socket`, `threading`, `msvcrt`, `termios`).
