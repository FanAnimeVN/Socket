"""
tests/make_terminal_figures.py - Dựng ảnh minh chứng học thuật từ log thật trong docs/evidence/ (PNG 2x DPI + khung đỏ chuẩn xác).

Tạo các hình trong docs/img/:
    - hinh5_console_redraw.png     (Cơ chế 3 bước vẽ lại dòng nhập + log console Windows thật)
    - hinh6_gui_file.png           (Minh chứng truyền file 3 MB song song với chat)
    - hinh7_phien_chat_wire.png    (Minh chứng phiên chat 3 peer & byte thật bắt được trên dây)

Chạy: python tests/make_terminal_figures.py
"""
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "evidence"
IMG_DIR = ROOT / "docs" / "img"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def read_lines(filename):
    return (EVIDENCE / filename).read_text(encoding="utf-8").splitlines()


def slice_between(lines, first_pattern, last_pattern):
    start = next(i for i, line in enumerate(lines) if re.search(first_pattern, line))
    end = next(i for i in range(start, len(lines)) if re.search(last_pattern, lines[i]))
    return lines[start:end + 1]


def find_browser():
    for p in BROWSERS:
        if os.path.isfile(p):
            return p
    raise RuntimeError("Không tìm thấy Microsoft Edge hoặc Chrome.")


def render_html(html_body, out_path, width=1020, height=960):
    browser = find_browser()
    css = (
        "* { box-sizing: border-box; margin: 0; padding: 0; }"
        "body { background: #fff; font-family: 'Segoe UI', Arial, sans-serif; color: #111827; padding: 10px; }"
        ".grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; width: 960px; align-items: start; }"
        ".panel { border: 1.5px solid #8FA3BF; border-radius: 3px; background: #F8FAFC; overflow: hidden; }"
        ".phead { background: #D9E2F3; border-bottom: 1px solid #8FA3BF; padding: 5px 10px; "
        "font-size: 11.5px; font-weight: 700; color: #1F3864; }"
        ".pbody { padding: 7px 9px; font-family: Consolas, 'Courier New', monospace; font-size: 10.8px; "
        "line-height: 1.44; color: #0F172A; }"
        ".ln { white-space: pre-wrap; word-break: break-word; }"
        ".hi { font-weight: 700; color: #1F3864; }"
        ".err { font-weight: 700; color: #B91C1C; }"
        ".cmd { font-weight: 700; color: #92400E; }"
        ".rbox { position: relative; border: 2px solid #DC2626; background: rgba(220,38,38,0.055); "
        "border-radius: 3px; padding: 2px 5px; margin: 3px -4px; display: flex; justify-content: space-between; align-items: flex-start; gap: 6px; }"
        ".rbox-lines { flex: 1; min-width: 0; }"
        ".rbadge { background: #DC2626; color: #fff; font-family: 'Segoe UI', Arial, sans-serif; "
        "font-size: 10px; font-weight: 700; padding: 1px 6px; border-radius: 3px; white-space: nowrap; flex-shrink: 0; margin-top: 1px; }"
    )
    doc = f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><style>{css}</style></head><body>{html_body}</body></html>"
    with tempfile.TemporaryDirectory() as td:
        hf = Path(td) / "fig.html"
        hf.write_text(doc, encoding="utf-8")
        raw = Path(td) / "raw.png"
        prof = Path(td) / "prof"
        cmd = [
            browser, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}",
            "--force-device-scale-factor=2", f"--window-size={width},{height}",
            f"--screenshot={raw}", hf.as_uri(),
        ]
        subprocess.run(cmd, check=True, capture_output=True, timeout=60)
        im = Image.open(raw).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bbox = ImageChops.difference(im, bg).getbbox()
        if bbox:
            pad = 12
            im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                          min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
        im.save(out_path, optimize=True)
        print(f"wrote {out_path.relative_to(ROOT)} ({im.width}x{im.height})")


def line_div(line):
    esc = html.escape(line) or " "
    cls = "ln"
    if line.startswith("[!]"):
        cls += " err"
    elif line.startswith("> "):
        cls += " cmd"
    elif line.startswith("[") and not line.startswith("[*]"):
        cls += " hi"
    return f'<div class="{cls}">{esc}</div>'


def render_annotated_lines(lines, groups):
    """Nhóm các khoảng dòng (start, end, label) vào khung đỏ có nhãn gắn gọn bên phải, không che chữ."""
    groups = sorted(groups, key=lambda g: g[0])
    out, i = [], 0
    g_idx = 0
    while i < len(lines):
        if g_idx < len(groups) and i == groups[g_idx][0]:
            s, e, badge = groups[g_idx]
            inner = "".join(line_div(lines[k]) for k in range(s, e + 1))
            out.append(f'<div class="rbox"><div class="rbox-lines">{inner}</div>'
                       f'<span class="rbadge">{html.escape(badge)}</span></div>')
            i = e + 1
            g_idx += 1
        else:
            out.append(line_div(lines[i]))
            i += 1
    return "".join(out)


def find_range(lines, pat_start, pat_end=None):
    s = next(i for i, l in enumerate(lines) if re.search(pat_start, l))
    e = s if pat_end is None else next(i for i in range(s, len(lines)) if re.search(pat_end, l := lines[i]))
    return s, e


def make_hinh5():
    """Hình 5: Cơ chế vẽ lại 3 bước + kết quả đọc lại từ console Windows thật."""
    console = read_lines("console_typing_while_receiving.txt")
    s2 = slice_between(console, r"^\[2\]", r"^> you can che")[1:]
    s3 = slice_between(console, r"^\[3\]", r"^>")[1:]
    g2 = [
        (*find_range(s2, r"^\[Peer\] ok"), "1. Tin chèn lên trên"),
        (*find_range(s2, r"^> you can che"), "2. Giữ nguyên chữ gõ dở"),
    ]
    g3 = [(*find_range(s3, r"^\[Con\]"), "3. Backspace + UTF-8")]
    body = f"""
    <div style="width:960px; margin-bottom:10px;">
      <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:8px;">
        <div class="panel"><div class="phead">0. Đang gõ dở</div><div class="pbody"><div class="ln">[Peer] ...</div><div class="ln cmd">&gt; you can che_</div></div></div>
        <div class="panel"><div class="phead">1. Xóa dòng (\\r\\033[K)</div><div class="pbody"><div class="ln">[Peer] ...</div><div class="ln" style="color:#64748B;">(xóa dòng nhập hiện tại)</div></div></div>
        <div class="panel"><div class="phead">2. In tin vừa đến</div><div class="pbody"><div class="ln">[Peer] ...</div><div class="ln hi">[Peer] ok, which part?</div></div></div>
        <div class="panel"><div class="phead">3. Vẽ lại từ bộ đệm</div><div class="pbody"><div class="ln hi">[Peer] ok, which part?</div><div class="ln cmd">&gt; you can che_</div></div></div>
      </div>
    </div>
    <div class="grid2">
      <div class="panel"><div class="phead">Minh chứng thật [2]: Tin đến khi đang gõ "you can che"</div>
        <div class="pbody">{render_annotated_lines(s2, g2)}</div></div>
      <div class="panel"><div class="phead">Minh chứng thật [3]: Backspace 2 lần + gõ tiếng Việt</div>
        <div class="pbody">{render_annotated_lines(s3, g3)}</div></div>
    </div>
    """
    render_html(body, IMG_DIR / "hinh5_console_redraw.png", width=1020, height=760)


def make_hinh6():
    """Hình 6: Truyền file 3 MB song song với chat (TestA gửi, TestB nhận)."""
    sa = read_lines("session_TestA.txt")[2:]
    sb = read_lines("session_TestB.txt")[2:]
    sending = slice_between(sa, r"chat during transfer", r"100%  Done")
    receiving = slice_between(sb, r"chat during transfer", r"Received")
    ga = [
        (*find_range(sending, r"chat during transfer"), "1. Chat vẫn chạy"),
        (*find_range(sending, r"10%", r"93%"), "2. Tiến độ mỗi 10%"),
    ]
    gb = [
        (*find_range(receiving, r"chat during transfer"), "1. Bên nhận vẫn nhận chat"),
        (*find_range(receiving, r"Received bao cao"), "3. Lưu vào downloads/"),
    ]
    body = f"""
    <div class="grid2">
      <div class="panel"><div class="phead">Máy gửi (TestA) — thread file-sender (kết nối TCP riêng)</div>
        <div class="pbody">{render_annotated_lines(sending, ga)}</div></div>
      <div class="panel"><div class="phead">Máy nhận (TestB) — đọc đúng size byte, lưu downloads/</div>
        <div class="pbody">{render_annotated_lines(receiving, gb)}</div></div>
    </div>
    """
    render_html(body, IMG_DIR / "hinh6_gui_file.png", width=1020, height=680)


def make_hinh7():
    """Hình 7: Phiên chat 3 peer (unread, chuyển partner) & byte thật bắt được trên dây."""
    sa = read_lines("session_TestA.txt")[2:]
    chat = slice_between(sa, r"Checking that the name", r"Your status is now away")
    wire = [line for line in read_lines("wire_format.txt")[2:] if "hex :" not in line]
    gc = [
        (*find_range(chat, r"New message from TestC", r"\[1 unread\]"), "1. Unread từ peer thứ 3"),
        (*find_range(chat, r"Switched to TestC", r"hi from C"), "2. Đọc bù khi chuyển chat"),
    ]
    gw = [
        (*find_range(wire, r"^\[UDP\]", r"size: 23 bytes"), "3. Gói UDP HELLO (23 B)"),
        (*find_range(wire, r"Xin ch", r"size: 15 bytes"), "4. MSG|9|Xin ch\\xc3\\xa0o (9 B)"),
        (*find_range(wire, r"\[TCP #3\]", r"size: 41 bytes"), "5. Kết nối TCP riêng gửi file"),
    ]
    body = f"""
    <div class="grid2">
      <div class="panel"><div class="phead">Phiên chạy thật 3 peer (TestA — /list, unread, /status)</div>
        <div class="pbody">{render_annotated_lines(chat, gc)}</div></div>
      <div class="panel"><div class="phead">Byte THẬT bắt trên dây (peer giả ghi nhận)</div>
        <div class="pbody">{render_annotated_lines(wire, gw)}</div></div>
    </div>
    """
    render_html(body, IMG_DIR / "hinh7_phien_chat_wire.png", width=1020, height=880)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    make_hinh5()
    make_hinh6()
    make_hinh7()
    return 0


if __name__ == "__main__":
    sys.exit(main())
