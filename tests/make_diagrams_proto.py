"""
tests/make_diagrams_proto.py - Sinh Hình 3 và Hình 4 cho báo cáo (PNG 2x DPI) dùng chung renderer từ make_diagrams.

Tạo:
    - docs/img/hinh3_giao_thuc.png       (Định dạng gói UDP HELLO, 4 frame TCP & bảng byte UTF-8)
    - docs/img/hinh4_luong_hoat_dong.png (Biểu đồ tuần tự 5 pha giữa Peer A và Peer B)

Chạy: python tests/make_diagrams_proto.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_diagrams import IMG_DIR, render_html_to_png  # noqa: E402


def build_hinh3():
    """Hình 3: Định dạng gói UDP HELLO, 4 frame TCP và bảng phân giải từng byte UTF-8."""
    html = """
    <div class="wrap" style="border:1px solid #CBD5E1; padding:12px 14px; background:#fff;">
      <div style="font-size:12px; font-weight:700; color:#1F3864; margin-bottom:6px; border-bottom:1.5px solid #1F4E9D; padding-bottom:3px;">
        A. ĐỊNH DẠNG GÓI UDP QUẢNG BÁ (PORT 9999 · MỖI 3 GIÂY · KHÔNG CẦN BẮT TAY)
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:11px; margin-bottom:10px;">
        <tr>
          <td style="border:1.5px solid #1F4E9D; background:#D9E2F3; padding:5px 8px; text-align:center; width:16%; font-weight:700;" class="mono">HELLO</td>
          <td style="border:1.5px solid #1F4E9D; background:#fff; padding:5px; text-align:center; width:4%;" class="mono">|</td>
          <td style="border:1.5px solid #1F4E9D; background:#F8FAFC; padding:5px 8px; text-align:center; width:28%;" class="mono"><b>&lt;name&gt;</b> (tối đa 20 ký tự, không '|')</td>
          <td style="border:1.5px solid #1F4E9D; background:#fff; padding:5px; text-align:center; width:4%;" class="mono">|</td>
          <td style="border:1.5px solid #1F4E9D; background:#F8FAFC; padding:5px 8px; text-align:center; width:22%;" class="mono"><b>&lt;tcp_port&gt;</b> (1..65535)</td>
          <td style="border:1.5px solid #1F4E9D; background:#fff; padding:5px; text-align:center; width:4%;" class="mono">|</td>
          <td style="border:1.5px solid #1F4E9D; background:#F8FAFC; padding:5px 8px; text-align:center; width:22%;" class="mono"><b>&lt;status&gt;</b> (online|away)</td>
        </tr>
      </table>
      <div style="font-size:12px; font-weight:700; color:#1F3864; margin:8px 0 6px; border-bottom:1.5px solid #1F4E9D; padding-bottom:3px;">
        B. CẤU TRÚC 4 KHUNG TIN TCP (STREAM FRAMING — ĐỌC TỪNG BYTE ĐẾN '|', SAU ĐÓ recv_exact(N))
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:11px; margin-bottom:10px;">
        <tr>
          <td style="width:15%; font-weight:700; padding:5px; border:1px solid #A6A6A6; background:#EEF3FA;">1. Giới thiệu</td>
          <td style="padding:5px 8px; border:1px solid #A6A6A6;" class="mono">
            <span style="background:#D9E2F3;padding:2px 6px;border:1px solid #1F4E9D;font-weight:700;">HI</span> |
            <span style="background:#F8FAFC;padding:2px 6px;border:1px solid #64748B;">&lt;name&gt;</span> |
            <span style="background:#FEF2F2;padding:2px 6px;border:1px solid #DC2626;font-weight:700;color:#991B1B;">&lt;kind: chat|file&gt;</span> |
            <span style="font-family:'Segoe UI',sans-serif;color:#475569;margin-left:6px;">(Frame đầu tiên: phân biệt kết nối chat với file)</span>
          </td>
        </tr>
        <tr>
          <td style="font-weight:700; padding:5px; border:1px solid #A6A6A6; background:#EEF3FA;">2. Tin nhắn</td>
          <td style="padding:5px 8px; border:1px solid #A6A6A6;" class="mono">
            <span style="background:#D9E2F3;padding:2px 6px;border:1px solid #1F4E9D;font-weight:700;">MSG</span> |
            <span style="background:#FEF2F2;padding:2px 6px;border:1px solid #DC2626;font-weight:700;color:#991B1B;">&lt;length (bytes)&gt;</span> |
            <span style="background:#F8FAFC;padding:2px 6px;border:1px solid #64748B;">&lt;đúng length byte UTF-8&gt;</span>
            <span style="font-family:'Segoe UI',sans-serif;color:#475569;margin-left:6px;">(Tối đa 1 MB; nội dung được chứa '|')</span>
          </td>
        </tr>
        <tr>
          <td style="font-weight:700; padding:5px; border:1px solid #A6A6A6; background:#EEF3FA;">3. Truyền file</td>
          <td style="padding:5px 8px; border:1px solid #A6A6A6;" class="mono">
            <span style="background:#D9E2F3;padding:2px 6px;border:1px solid #1F4E9D;font-weight:700;">FILE</span> |
            <span style="background:#F8FAFC;padding:2px 6px;border:1px solid #64748B;">&lt;filename&gt;</span> |
            <span style="background:#FEF2F2;padding:2px 6px;border:1px solid #DC2626;font-weight:700;color:#991B1B;">&lt;size (bytes)&gt;</span> |
            <span style="background:#F0FDF4;padding:2px 6px;border:1px solid #15803D;">&lt;raw bytes (64 KB/khối)&gt;</span>
          </td>
        </tr>
        <tr>
          <td style="font-weight:700; padding:5px; border:1px solid #A6A6A6; background:#EEF3FA;">4. Đóng chat</td>
          <td style="padding:5px 8px; border:1px solid #A6A6A6;" class="mono">
            <span style="background:#D9E2F3;padding:2px 6px;border:1px solid #1F4E9D;font-weight:700;">BYE</span> |
            <span style="font-family:'Segoe UI',sans-serif;color:#475569;margin-left:6px;">(Rời chat lịch sự khi /leave hoặc /quit)</span>
          </td>
        </tr>
      </table>
      <div style="font-size:12px; font-weight:700; color:#1F3864; margin:8px 0 6px; border-bottom:1.5px solid #1F4E9D; padding-bottom:3px;">
        C. VÍ DỤ PHÂN TÁCH TỪNG BYTE TRÊN DÂY: <span class="mono">MSG|9|Xin chào</span> (8 ký tự = 9 byte UTF-8, tổng 15 byte)
      </div>
      <table style="width:100%; border-collapse:collapse; font-size:10.5px; text-align:center;" class="mono">
        <tr style="background:#D9E2F3; font-weight:700; color:#1F3864;">
          <td style="border:1px solid #8FA3BF; padding:3px; width:12%; font-family:'Segoe UI',sans-serif;">Vị trí byte</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">0..2</td><td style="border:1px solid #8FA3BF; padding:3px;">3</td>
          <td style="border:1px solid #8FA3BF; padding:3px; background:#FEE2E2; color:#991B1B;">4</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">5</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">6</td><td style="border:1px solid #8FA3BF; padding:3px;">7</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">8</td><td style="border:1px solid #8FA3BF; padding:3px;">9</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">10</td><td style="border:1px solid #8FA3BF; padding:3px;">11</td>
          <td style="border:1px solid #8FA3BF; padding:3px; background:#FEE2E2; color:#991B1B;" colspan="2">12..13</td>
          <td style="border:1px solid #8FA3BF; padding:3px;">14</td>
        </tr>
        <tr>
          <td style="border:1px solid #A6A6A6; padding:3px; font-weight:700; background:#F8FAFC; font-family:'Segoe UI',sans-serif;">Hex (wire)</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">4d 53 47</td><td style="border:1px solid #A6A6A6; padding:3px;">7c</td>
          <td style="border:1px solid #DC2626; padding:3px; font-weight:700; color:#991B1B;">39</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">7c</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">58</td><td style="border:1px solid #A6A6A6; padding:3px;">69</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">6e</td><td style="border:1px solid #A6A6A6; padding:3px;">20</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">63</td><td style="border:1px solid #A6A6A6; padding:3px;">68</td>
          <td style="border:1px solid #DC2626; padding:3px; font-weight:700; color:#991B1B;" colspan="2">c3 a0</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">6f</td>
        </tr>
        <tr style="font-family:'Segoe UI',sans-serif; color:#334155;">
          <td style="border:1px solid #A6A6A6; padding:3px; font-weight:700; background:#F8FAFC;">Giải mã</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">"MSG"</td><td style="border:1px solid #A6A6A6; padding:3px;">'|'</td>
          <td style="border:1px solid #A6A6A6; padding:3px; color:#991B1B; font-weight:700;">'9' (9 B)</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">'|'</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">X</td><td style="border:1px solid #A6A6A6; padding:3px;">i</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">n</td><td style="border:1px solid #A6A6A6; padding:3px;">␣</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">c</td><td style="border:1px solid #A6A6A6; padding:3px;">h</td>
          <td style="border:1px solid #A6A6A6; padding:3px; color:#991B1B; font-weight:700;" colspan="2">'à' (2 byte UTF-8)</td>
          <td style="border:1px solid #A6A6A6; padding:3px;">o</td>
        </tr>
      </table>
    </div>"""
    render_html_to_png(html, IMG_DIR / "hinh3_giao_thuc.png", width=1020, height=560)


def build_hinh4():
    """Hình 4: Biểu đồ tuần tự 5 pha giữa Peer A và Peer B."""
    html = """
    <div class="wrap">
      <svg viewBox="0 0 960 440" width="960" height="440" xmlns="http://www.w3.org/2000/svg"
           style="font-family:'Segoe UI',Arial,sans-serif;background:#fff;">
        <defs>
          <marker id="m1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#1F4E9D"/>
          </marker>
          <marker id="m2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#B45309"/>
          </marker>
          <marker id="m3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L10,5 L0,9 z" fill="#15803D"/>
          </marker>
        </defs>
        <rect x="85" y="6" width="190" height="32" rx="3" fill="#D9E2F3" stroke="#1F4E9D" stroke-width="1.5"/>
        <text x="180" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864">Peer A (Huy · TCP 5001)</text>
        <rect x="685" y="6" width="190" height="32" rx="3" fill="#D9E2F3" stroke="#1F4E9D" stroke-width="1.5"/>
        <text x="780" y="26" text-anchor="middle" font-size="12" font-weight="700" fill="#1F3864">Peer B (Ngoc · TCP 5002)</text>
        <line x1="180" y1="38" x2="180" y2="432" stroke="#64748B" stroke-width="1.5" stroke-dasharray="4,3"/>
        <line x1="780" y1="38" x2="780" y2="432" stroke="#64748B" stroke-width="1.5" stroke-dasharray="4,3"/>
        <rect x="18" y="46" width="924" height="66" fill="#FFFBEB" stroke="#FDE68A"/>
        <text x="26" y="60" font-size="10.5" font-weight="700" fill="#92400E">1. Phát hiện ngang hàng qua UDP broadcast (cổng 9999, lặp mỗi 3 giây)</text>
        <line x1="180" y1="80" x2="778" y2="80" stroke="#B45309" stroke-width="1.5" marker-end="url(#m2)"/>
        <text x="480" y="76" text-anchor="middle" font-size="11" font-family="Consolas,monospace" fill="#92400E">UDP Broadcast: HELLO|Huy|5001|online</text>
        <line x1="780" y1="101" x2="182" y2="101" stroke="#B45309" stroke-width="1.5" marker-end="url(#m2)"/>
        <text x="480" y="97" text-anchor="middle" font-size="11" font-family="Consolas,monospace" fill="#92400E">UDP Broadcast: HELLO|Ngoc|5002|online</text>
        <rect x="18" y="116" width="924" height="90" fill="#EEF3FA" stroke="#BFDBFE"/>
        <text x="26" y="130" font-size="10.5" font-weight="700" fill="#1F3864">2. Huy gõ /chat Ngoc → Bắt tay 3 bước TCP &amp; frame định danh HI</text>
        <line x1="180" y1="145" x2="778" y2="145" stroke="#1F4E9D" stroke-width="1.4" marker-end="url(#m1)"/>
        <text x="480" y="141" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#1F3864">TCP SYN (seq=x)</text>
        <line x1="780" y1="163" x2="182" y2="163" stroke="#1F4E9D" stroke-width="1.4" marker-end="url(#m1)"/>
        <text x="480" y="159" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#1F3864">TCP SYN-ACK (seq=y, ack=x+1)</text>
        <line x1="180" y1="181" x2="778" y2="181" stroke="#1F4E9D" stroke-width="1.4" marker-end="url(#m1)"/>
        <text x="480" y="177" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#1F3864">TCP ACK (ack=y+1)</text>
        <line x1="180" y1="199" x2="778" y2="199" stroke="#1F4E9D" stroke-width="1.8" marker-end="url(#m1)"/>
        <text x="480" y="195" text-anchor="middle" font-size="11" font-weight="700" font-family="Consolas,monospace" fill="#1F3864">HI|Huy|chat|   (kết nối #1 dùng để chat 2 chiều)</text>
        <rect x="18" y="212" width="924" height="58" fill="#F8FAFC" stroke="#CBD5E1"/>
        <text x="26" y="227" font-size="10.5" font-weight="700" fill="#1F3864">3. Chat hai chiều trên cùng kết nối TCP #1</text>
        <line x1="180" y1="241" x2="778" y2="241" stroke="#1F4E9D" stroke-width="1.5" marker-end="url(#m1)"/>
        <text x="480" y="237" text-anchor="middle" font-size="11" font-family="Consolas,monospace" fill="#111827">MSG|9|Xin chào</text>
        <line x1="780" y1="260" x2="182" y2="260" stroke="#1F4E9D" stroke-width="1.5" marker-end="url(#m1)"/>
        <text x="480" y="256" text-anchor="middle" font-size="11" font-family="Consolas,monospace" fill="#111827">MSG|3|Chào!</text>
        <rect x="18" y="276" width="924" height="92" fill="#F0FDF4" stroke="#BBF7D0"/>
        <text x="26" y="291" font-size="10.5" font-weight="700" fill="#166534">4. Huy gõ /send bao_cao.pdf → Mở kết nối TCP #2 RIÊNG ở thread file-sender (chat vẫn chạy bình thường)</text>
        <line x1="180" y1="306" x2="778" y2="306" stroke="#15803D" stroke-width="1.4" stroke-dasharray="4,2" marker-end="url(#m3)"/>
        <text x="480" y="302" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#166534">TCP 3-way handshake (kết nối #2)</text>
        <line x1="180" y1="325" x2="778" y2="325" stroke="#15803D" stroke-width="1.6" marker-end="url(#m3)"/>
        <text x="480" y="321" text-anchor="middle" font-size="11" font-weight="700" font-family="Consolas,monospace" fill="#166534">HI|Huy|file|FILE|bao_cao.pdf|3145728|</text>
        <line x1="180" y1="344" x2="778" y2="344" stroke="#15803D" stroke-width="1.6" marker-end="url(#m3)"/>
        <text x="480" y="340" text-anchor="middle" font-size="10.5" font-family="Consolas,monospace" fill="#166534">&lt;3,145,728 byte dữ liệu (khối 64 KB, báo tiến độ 10%..100%)&gt; → đóng kết nối #2</text>
        <text x="480" y="359" text-anchor="middle" font-size="10" font-style="italic" fill="#166534">Ngọc kiểm tra đủ size byte và lưu an toàn vào downloads/bao_cao.pdf</text>
        <rect x="18" y="374" width="924" height="48" fill="#FEF2F2" stroke="#FECACA"/>
        <text x="26" y="389" font-size="10.5" font-weight="700" fill="#991B1B">5. Huy gõ /leave (hoặc /quit) → Đóng phiên chat lịch sự</text>
        <line x1="180" y1="408" x2="778" y2="408" stroke="#DC2626" stroke-width="1.5" marker-end="url(#m1)"/>
        <text x="480" y="404" text-anchor="middle" font-size="11" font-family="Consolas,monospace" fill="#991B1B">BYE|   →   TCP FIN / ACK</text>
      </svg>
    </div>"""
    render_html_to_png(html, IMG_DIR / "hinh4_luong_hoat_dong.png", width=1020, height=520)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    build_hinh3()
    build_hinh4()
    return 0


if __name__ == "__main__":
    sys.exit(main())
