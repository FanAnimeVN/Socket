"""
tests/make_diagrams.py - Sinh Hình 1 và Hình 2 cho báo cáo (PNG 2x DPI, bố cục trực giao sạch, không cắt chéo).

Tạo:
    - docs/img/hinh1_kien_truc.png       (Kiến trúc phân tầng 8 module & hướng phụ thuộc)
    - docs/img/hinh2_mo_hinh_thread.png  (Mô hình 6 luồng & ranh giới chống deadlock 2 khóa)
Cũng cung cấp hàm render_html_to_png() cho tests/make_diagrams_proto.py.

Chạy: python tests/make_diagrams.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "docs" / "img"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
BASE_CSS = (
    "* { box-sizing: border-box; margin: 0; padding: 0; }"
    "body { background: #fff; font-family: 'Segoe UI', Arial, sans-serif; color: #111827; padding: 8px; }"
    ".wrap { width: 960px; background: #fff; }"
    ".mono { font-family: Consolas, 'Courier New', monospace; }"
)


def find_browser():
    for p in BROWSERS:
        if os.path.isfile(p):
            return p
    raise RuntimeError("Không tìm thấy Microsoft Edge hoặc Chrome.")


def render_html_to_png(html_body, out_path, width=1020, height=900):
    """Render HTML thành PNG nét cao (2x DPI) rồi cắt gọn viền trắng."""
    browser = find_browser()
    doc = f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><style>{BASE_CSS}</style></head><body>{html_body}</body></html>"
    with tempfile.TemporaryDirectory() as td:
        html_file = Path(td) / "fig.html"
        html_file.write_text(doc, encoding="utf-8")
        raw_png = Path(td) / "raw.png"
        prof = Path(td) / "profile"
        cmd = [
            browser, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}",
            "--force-device-scale-factor=2", f"--window-size={width},{height}",
            f"--screenshot={raw_png}", html_file.as_uri(),
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=60)
        im = Image.open(raw_png).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bbox = ImageChops.difference(im, bg).getbbox()
        if bbox:
            pad = 12
            im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                          min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
        im.save(out_path, optimize=True)
        print(f"wrote {out_path.relative_to(ROOT)} ({im.width}x{im.height})")


def build_hinh1():
    """Hình 1: Kiến trúc phân tầng 8 module — bus trực giao 90°, không đường chéo cắt chữ."""
    html = r"""
    <div class="wrap">
      <svg viewBox="0 0 960 460" width="960" height="460" xmlns="http://www.w3.org/2000/svg"
           style="font-family:'Segoe UI',Arial,sans-serif;background:#fff;">
        <defs>
          <marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#1F4E9D"/>
          </marker>
          <marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#475569"/>
          </marker>
        </defs>
        <rect x="6" y="8" width="948" height="84" rx="4" fill="#F8FAFC" stroke="#CBD5E1"/>
        <rect x="6" y="8" width="108" height="84" rx="4" fill="#E2E8F0" stroke="#CBD5E1"/>
        <text x="60" y="46" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">TẦNG 1</text>
        <text x="60" y="62" text-anchor="middle" font-size="10" fill="#334155">Giao diện &amp;</text>
        <text x="60" y="75" text-anchor="middle" font-size="10" fill="#334155">Điều phối</text>
        <rect x="6" y="114" width="948" height="92" rx="4" fill="#F8FAFC" stroke="#CBD5E1"/>
        <rect x="6" y="114" width="108" height="92" rx="4" fill="#E2E8F0" stroke="#CBD5E1"/>
        <text x="60" y="156" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">TẦNG 2</text>
        <text x="60" y="172" text-anchor="middle" font-size="10" fill="#334155">Nghiệp vụ</text>
        <text x="60" y="185" text-anchor="middle" font-size="10" fill="#334155">mạng</text>
        <rect x="6" y="232" width="948" height="118" rx="4" fill="#F8FAFC" stroke="#CBD5E1"/>
        <rect x="6" y="232" width="108" height="118" rx="4" fill="#E2E8F0" stroke="#CBD5E1"/>
        <text x="60" y="286" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">TẦNG 3</text>
        <text x="60" y="302" text-anchor="middle" font-size="10" fill="#334155">Giao thức &amp;</text>
        <text x="60" y="315" text-anchor="middle" font-size="10" fill="#334155">Kho dữ liệu</text>
        <rect x="6" y="372" width="948" height="80" rx="4" fill="#EEF3FA" stroke="#1F4E9D" stroke-dasharray="5,4"/>
        <rect x="6" y="372" width="108" height="80" rx="4" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="60" y="408" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">HỆ ĐIỀU</text>
        <text x="60" y="423" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">HÀNH</text>
        <rect x="134" y="20" width="290" height="60" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <rect x="134" y="20" width="290" height="21" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="279" y="35" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">ui.py</text>
        <text x="279" y="55" text-anchor="middle" font-size="10.5" fill="#1E293B">Đọc từng phím · giữ buffer gõ dở</text>
        <text x="279" y="70" text-anchor="middle" font-size="10" fill="#475569">show_message() · \r\033[K · _screen_lock</text>
        <rect x="520" y="20" width="414" height="60" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <rect x="520" y="20" width="414" height="21" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="727" y="35" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">lanchat.py (Điểm vào &amp; Điều phối)</text>
        <text x="727" y="55" text-anchor="middle" font-size="10.5" fill="#1E293B">CLI (--name, --port, --bcast) · khởi động các thread</text>
        <text x="727" y="70" text-anchor="middle" font-size="10" fill="#475569">Bảng lệnh: /list /chat /send /leave /status /help /quit</text>
        <rect x="134" y="126" width="248" height="68" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <rect x="134" y="126" width="248" height="21" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="258" y="141" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">discovery.py (UDP)</text>
        <text x="258" y="162" text-anchor="middle" font-size="10.5" fill="#1E293B">Phát HELLO mỗi 3s · nghe tối đa 1s</text>
        <text x="258" y="179" text-anchor="middle" font-size="10" fill="#475569">Timeout 10s · trùng tên 3,5s · /status</text>
        <rect x="410" y="126" width="248" height="68" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <rect x="410" y="126" width="248" height="21" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="534" y="141" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">tcp_chat.py (TCP)</text>
        <text x="534" y="162" text-anchor="middle" font-size="10.5" fill="#1E293B">Acceptor · 1 thread nhận / kết nối</text>
        <text x="534" y="179" text-anchor="middle" font-size="10" fill="#475569">/chat · /leave · bộ đếm unread</text>
        <rect x="686" y="126" width="248" height="68" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <rect x="686" y="126" width="248" height="21" fill="#D9E2F3" stroke="#1F4E9D"/>
        <text x="810" y="141" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">filetransfer.py (TCP)</text>
        <text x="810" y="162" text-anchor="middle" font-size="10.5" fill="#1E293B">Kết nối TCP riêng ở thread file-sender</text>
        <text x="810" y="179" text-anchor="middle" font-size="10" fill="#475569">Khối 64 KB · tiến độ 10% · xóa file dở</text>
        <rect x="410" y="242" width="524" height="44" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.6"/>
        <text x="672" y="260" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">protocol.py — Framing TCP</text>
        <text x="672" y="277" text-anchor="middle" font-size="10.5" fill="#334155">Đóng/đọc frame HI · MSG · FILE · BYE | recv_until('|') + recv_exact(N)</text>
        <rect x="134" y="298" width="506" height="42" rx="3" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.6"/>
        <text x="387" y="315" text-anchor="middle" font-size="11.5" font-weight="700" fill="#991B1B" font-family="Consolas,monospace">state.py — Kho dữ liệu dùng chung (Thread-safe Lock)</text>
        <text x="387" y="331" text-anchor="middle" font-size="10" fill="#334155">peers{} · connections{} · unread{} · history{} · cờ dừng (Mọi tầng trên truy cập qua API khóa)</text>
        <rect x="662" y="298" width="272" height="42" rx="3" fill="#fff" stroke="#64748B" stroke-width="1.4"/>
        <text x="798" y="315" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">config.py — Hằng số</text>
        <text x="798" y="331" text-anchor="middle" font-size="10" fill="#475569">UDP 9999 · 3s · 10s · 64 KB · 1 MB max</text>
        <rect x="134" y="384" width="248" height="56" rx="3" fill="#fff" stroke="#475569" stroke-width="1.4"/>
        <text x="258" y="403" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1F3864">UDP Socket (SOCK_DGRAM :9999)</text>
        <text x="258" y="420" text-anchor="middle" font-size="10" fill="#334155">SO_BROADCAST · SO_REUSEADDR · Bind ""</text>
        <text x="258" y="433" text-anchor="middle" font-size="9.5" fill="#475569">Broadcast 255.255.255.255 / subnet .255</text>
        <rect x="410" y="384" width="524" height="56" rx="3" fill="#fff" stroke="#475569" stroke-width="1.4"/>
        <text x="672" y="403" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1F3864">TCP Stream Socket (SOCK_STREAM · Port --port)</text>
        <text x="672" y="420" text-anchor="middle" font-size="10" fill="#334155">SO_EXCLUSIVEADDRUSE (Windows) · listen() / accept() / connect()</text>
        <text x="672" y="433" text-anchor="middle" font-size="9.5" fill="#475569">Kết nối chat hai chiều + Kết nối TCP riêng cho mỗi lần truyền tập tin</text>
        <line x1="520" y1="50" x2="426" y2="50" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <text x="473" y="44" text-anchor="middle" font-size="9.5" fill="#1F4E9D">nhập / in</text>
        <line x1="727" y1="80" x2="727" y2="103" stroke="#1F4E9D" stroke-width="1.6"/>
        <line x1="258" y1="103" x2="810" y2="103" stroke="#1F4E9D" stroke-width="1.6"/>
        <line x1="258" y1="103" x2="258" y2="124" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <line x1="534" y1="103" x2="534" y2="124" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <line x1="810" y1="103" x2="810" y2="124" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <line x1="658" y1="160" x2="684" y2="160" stroke="#1F4E9D" stroke-width="1.5" marker-end="url(#ab)"/>
        <line x1="534" y1="194" x2="534" y2="240" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <line x1="810" y1="194" x2="810" y2="240" stroke="#1F4E9D" stroke-width="1.6" marker-end="url(#ab)"/>
        <polyline points="258,194 258,218 122,218 122,360 258,360 258,382" fill="none" stroke="#475569" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#ag)"/>
        <line x1="651" y1="286" x2="651" y2="382" stroke="#475569" stroke-width="1.5" stroke-dasharray="4,3" marker-end="url(#ag)"/>
      </svg>
    </div>"""
    render_html_to_png(html, IMG_DIR / "hinh1_kien_truc.png", width=1020, height=520)


def build_hinh2():
    """Hình 2: Mô hình 6 luồng & 2 khóa tách đôi trái/phải — 0 mũi tên cắt qua ranh giới đỏ."""
    html = r"""
    <div class="wrap">
      <svg viewBox="0 0 960 365" width="960" height="365" xmlns="http://www.w3.org/2000/svg"
           style="font-family:'Segoe UI',Arial,sans-serif;background:#fff;">
        <defs>
          <marker id="ab2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#1F4E9D"/>
          </marker>
          <marker id="ao2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#B45309"/>
          </marker>
        </defs>
        <rect x="8" y="6" width="944" height="22" fill="#D9E2F3" stroke="#8FA3BF"/>
        <text x="480" y="21" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">HÀNG 1 — CÁC LUỒNG CHẠY SONG SONG &amp; SỰ KIỆN ĐANG CHỜ</text>
        <g font-size="10">
          <rect x="8" y="34" width="150" height="72" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.4"/>
          <text x="83" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">1. Main (1)</text>
          <text x="83" y="66" text-anchor="middle" fill="#475569">Chờ phím bấm</text>
          <text x="83" y="79" text-anchor="middle" fill="#475569">Chạy lệnh, gửi MSG</text>
          <text x="83" y="97" text-anchor="middle" font-size="9.5" fill="#1F4E9D">● state   <tspan fill="#B45309">● ui</tspan></text>
          <rect x="167" y="34" width="150" height="72" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.4"/>
          <text x="242" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">2. udp-broadcaster</text>
          <text x="242" y="66" text-anchor="middle" fill="#475569">Chờ đồng hồ 3s</text>
          <text x="242" y="79" text-anchor="middle" fill="#475569">Gửi HELLO :9999</text>
          <text x="242" y="97" text-anchor="middle" font-size="9.5" fill="#1F4E9D">● state</text>
          <rect x="326" y="34" width="150" height="72" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.4"/>
          <text x="401" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">3. udp-listener</text>
          <text x="401" y="66" text-anchor="middle" fill="#475569">Chờ UDP (1s)</text>
          <text x="401" y="79" text-anchor="middle" fill="#475569">Cập nhật &amp; dọn 10s</text>
          <text x="401" y="97" text-anchor="middle" font-size="9.5" fill="#1F4E9D">● state   <tspan fill="#B45309">● ui</tspan></text>
          <rect x="485" y="34" width="150" height="72" rx="3" fill="#F8FAFC" stroke="#64748B" stroke-width="1.3"/>
          <text x="560" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#334155">4. tcp-acceptor</text>
          <text x="560" y="66" text-anchor="middle" fill="#475569">Chờ accept()</text>
          <text x="560" y="79" text-anchor="middle" fill="#475569">Tạo thread nhận mới</text>
          <text x="560" y="97" text-anchor="middle" font-size="9.5" fill="#64748B">(không dùng khóa)</text>
          <rect x="644" y="34" width="150" height="72" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.4"/>
          <text x="719" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">5. tcp/chat-receiver</text>
          <text x="719" y="66" text-anchor="middle" fill="#475569">1 thread / kết nối</text>
          <text x="719" y="79" text-anchor="middle" fill="#475569">Đọc HI/MSG/FILE/BYE</text>
          <text x="719" y="97" text-anchor="middle" font-size="9.5" fill="#1F4E9D">● state   <tspan fill="#B45309">● ui</tspan></text>
          <rect x="803" y="34" width="149" height="72" rx="3" fill="#fff" stroke="#1F4E9D" stroke-width="1.4"/>
          <text x="877" y="50" text-anchor="middle" font-size="11" font-weight="700" fill="#1F3864">6. file-sender</text>
          <text x="877" y="66" text-anchor="middle" fill="#475569">1 thread / lần gửi</text>
          <text x="877" y="79" text-anchor="middle" fill="#475569">Gửi khối 64 KB</text>
          <text x="877" y="97" text-anchor="middle" font-size="9.5" fill="#1F4E9D">● state   <tspan fill="#B45309">● ui</tspan></text>
        </g>
        <line x1="65" y1="106" x2="65" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="242" y1="106" x2="242" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="383" y1="106" x2="383" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="701" y1="106" x2="701" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="859" y1="106" x2="859" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="65" y1="124" x2="859" y2="124" stroke="#1F4E9D" stroke-width="1.5"/>
        <line x1="205" y1="124" x2="205" y2="152" stroke="#1F4E9D" stroke-width="1.8" marker-end="url(#ab2)"/>
        <line x1="101" y1="106" x2="101" y2="138" stroke="#B45309" stroke-width="1.5" stroke-dasharray="3,2"/>
        <line x1="419" y1="106" x2="419" y2="138" stroke="#B45309" stroke-width="1.5" stroke-dasharray="3,2"/>
        <line x1="737" y1="106" x2="737" y2="138" stroke="#B45309" stroke-width="1.5" stroke-dasharray="3,2"/>
        <line x1="895" y1="106" x2="895" y2="138" stroke="#B45309" stroke-width="1.5" stroke-dasharray="3,2"/>
        <line x1="101" y1="138" x2="895" y2="138" stroke="#B45309" stroke-width="1.5" stroke-dasharray="3,2"/>
        <line x1="755" y1="138" x2="755" y2="152" stroke="#B45309" stroke-width="1.8" marker-end="url(#ao2)"/>
        <rect x="18" y="154" width="374" height="98" rx="4" fill="#EEF3FA" stroke="#1F4E9D" stroke-width="1.8"/>
        <text x="205" y="174" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864" font-family="Consolas,monospace">state._lock (Khóa dữ liệu)</text>
        <text x="32" y="193" font-size="10.5" fill="#1E293B">• Tự lấy &amp; tự nhả gọn trong hàm của state.py</text>
        <text x="32" y="210" font-size="10.5" fill="#1E293B">• Không gọi show_message() khi đang giữ khóa</text>
        <text x="32" y="227" font-size="10.5" fill="#1E293B">• Luôn trả bản sao (copy) để duyệt ngoài khóa</text>
        <line x1="480" y1="154" x2="480" y2="356" stroke="#DC2626" stroke-width="2" stroke-dasharray="6,4"/>
        <rect x="404" y="178" width="152" height="52" rx="4" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.5"/>
        <text x="480" y="196" text-anchor="middle" font-size="10.5" font-weight="700" fill="#B91C1C">CHỐNG DEADLOCK</text>
        <text x="480" y="211" text-anchor="middle" font-size="9.5" fill="#7F1D1D">Không giữ 2 khóa cùng lúc</text>
        <text x="480" y="224" text-anchor="middle" font-size="9.5" fill="#7F1D1D">Không gọi lồng khóa</text>
        <rect x="568" y="154" width="374" height="98" rx="4" fill="#FFFBEB" stroke="#B45309" stroke-width="1.8"/>
        <text x="755" y="174" text-anchor="middle" font-size="12" font-weight="700" fill="#92400E" font-family="Consolas,monospace">ui._screen_lock (Khóa màn hình)</text>
        <text x="582" y="193" font-size="10.5" fill="#1E293B">• Mọi thread đều in qua ui.show_message()</text>
        <text x="582" y="210" font-size="10.5" fill="#1E293B">• Giữ thứ tự: xóa dòng (\r\033[K) → in → vẽ lại</text>
        <text x="582" y="227" font-size="10.5" fill="#1E293B">• Enter: lấy chuỗi rồi NHẢ KHÓA trước khi chạy lệnh</text>
        <line x1="205" y1="252" x2="205" y2="278" stroke="#1F4E9D" stroke-width="1.8" marker-end="url(#ab2)"/>
        <line x1="755" y1="252" x2="755" y2="278" stroke="#B45309" stroke-width="1.8" marker-end="url(#ao2)"/>
        <rect x="18" y="280" width="374" height="74" rx="3" fill="#fff" stroke="#64748B" stroke-width="1.4"/>
        <text x="205" y="299" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1F3864">Tài nguyên: Kho trạng thái (state.py)</text>
        <text x="205" y="318" text-anchor="middle" font-size="10.5" fill="#1E293B" font-family="Consolas,monospace">peers{} · connections{} · unread{}</text>
        <text x="205" y="336" text-anchor="middle" font-size="10.5" fill="#475569" font-family="Consolas,monospace">history{} · current_partner · my_status · stop</text>
        <rect x="568" y="280" width="374" height="74" rx="3" fill="#fff" stroke="#64748B" stroke-width="1.4"/>
        <text x="755" y="299" text-anchor="middle" font-size="11.5" font-weight="700" fill="#92400E">Tài nguyên: Console Terminal (ui.py)</text>
        <text x="755" y="318" text-anchor="middle" font-size="10.5" fill="#1E293B" font-family="Consolas,monospace">_typed: bộ đệm chữ đang gõ dở</text>
        <text x="755" y="336" text-anchor="middle" font-size="10.5" fill="#475569">Dòng cuối giữ nguyên "&gt; ...", phần trên không bị trộn chữ</text>
      </svg>
    </div>"""
    render_html_to_png(html, IMG_DIR / "hinh2_mo_hinh_thread.png", width=1020, height=440)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    build_hinh1()
    build_hinh2()
    return 0


if __name__ == "__main__":
    sys.exit(main())
