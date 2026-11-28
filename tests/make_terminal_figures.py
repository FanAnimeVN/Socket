"""
tests/make_terminal_figures.py - Dựng ảnh cửa sổ Windows 11 Terminal (cmd.exe) thật từ log trong docs/evidence/.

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


def term_panel(title, body_html, compact=False):
    tabs = f'<span class="tab">{html.escape(title)}<span class="tab-x">&#10005;</span></span>'
    if not compact:
        tabs = (f'<span class="tab"><span class="cmd-ico">C:\\</span>'
                f'<span class="tab-txt">{html.escape(title)}</span>'
                f'<span class="tab-x">&#10005;</span></span>'
                f'<span class="tab-add">+&nbsp;&nbsp;&#8964;</span>')
    return (f'<div class="panel"><div class="tabbar"><div class="tabs">{tabs}</div>'
            f'<div class="wbtns">&#9472;&nbsp;&nbsp;&#9633;&nbsp;&nbsp;&#10005;</div></div>'
            f'<div class="pbody">{body_html}</div></div>')


def mac_panel(title, body_html):
    dots = '<div class="mac-dots"><span class="dot dot-r"></span><span class="dot dot-y"></span><span class="dot dot-g"></span></div>'
    return (f'<div class="panel mac-win"><div class="mac-bar">{dots}'
            f'<span class="mac-title">{html.escape(title)}</span><span></span></div>'
            f'<div class="pbody mac-body">{body_html}</div></div>')


def render_html(html_body, out_path, width=1020, height=960):
    browser = find_browser()
    css = (
        "* { box-sizing: border-box; margin: 0; padding: 0; }"
        "body { background: #fff; font-family: 'Segoe UI', Arial, sans-serif; color: #CCCCCC; padding: 6px; }"
        ".grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; width: 960px; align-items: start; }"
        ".panel { border: 1px solid #3C3C3C; border-radius: 7px; background: #0C0C0C; overflow: hidden; }"
        ".tabbar { background: #2D2D2D; height: 26px; display: flex; align-items: flex-end; "
        "justify-content: space-between; padding: 0 9px 0 6px; }"
        ".tabs { display: flex; align-items: flex-end; gap: 4px; min-width: 0; }"
        ".tab { background: #0C0C0C; color: #E5E5E5; font-size: 10.5px; font-weight: 400; "
        "padding: 4px 8px 4px 7px; border-radius: 6px 6px 0 0; display: flex; align-items: center; gap: 6px; "
        "white-space: nowrap; max-width: 390px; overflow: hidden; }"
        ".cmd-ico { border: 1px solid #7A7A7A; background: #1A1A1A; color: #CCCCCC; font-family: Consolas, monospace; "
        "font-size: 7.5px; padding: 0 2px; line-height: 1.15; flex-shrink: 0; }"
        ".tab-txt { overflow: hidden; text-overflow: ellipsis; }"
        ".tab-x { color: #A6A6A6; font-size: 8.5px; margin-left: 2px; flex-shrink: 0; }"
        ".tab-add { color: #B3B3B3; font-size: 11px; padding: 0 4px 4px; flex-shrink: 0; }"
        ".wbtns { color: #CCCCCC; font-size: 9.5px; letter-spacing: 0.5px; padding-bottom: 6px; flex-shrink: 0; margin-left: 8px; }"
        ".pbody { padding: 8px 10px 9px; background: #0C0C0C; font-family: Consolas, 'Courier New', monospace; "
        "font-size: 10.7px; font-weight: 400; line-height: 1.44; color: #CCCCCC; }"
        ".mac-win { border: 1px solid #48484A; border-radius: 8px; background: #141414; }"
        ".mac-bar { background: #323234; border-bottom: 1px solid #454547; height: 26px; "
        "display: grid; grid-template-columns: 56px 1fr 56px; align-items: center; padding: 0 10px; }"
        ".mac-dots { display: flex; gap: 6px; align-items: center; }"
        ".dot { width: 9.5px; height: 9.5px; border-radius: 50%; display: inline-block; }"
        ".dot-r { background: #FF5F56; } .dot-y { background: #FFBD2E; } .dot-g { background: #27C93F; }"
        ".mac-title { color: #D8D8DC; font-family: 'SF Pro Text', -apple-system, 'Segoe UI', Arial, sans-serif; "
        "font-size: 10.5px; font-weight: 400; text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }"
        ".mac-body { background: #141414; font-family: Menlo, Consolas, 'Courier New', monospace; font-weight: 400; color: #CCCCCC; }"
        ".ln { white-space: pre-wrap; word-break: break-word; font-weight: 400; color: #CCCCCC; }"
        ".rbox { border: 1.5px solid #DC2626; background: transparent; border-radius: 2px; "
        "padding: 2px 5px; margin: 2.5px -4px; display: flex; justify-content: space-between; align-items: flex-start; gap: 6px; }"
        ".rbox-lines { flex: 1; min-width: 0; }"
        ".rbadge { background: #DC2626; color: #FFFFFF; font-family: 'Segoe UI', Arial, sans-serif; "
        "font-size: 9.8px; font-weight: 600; padding: 1px 5px; border-radius: 2px; white-space: nowrap; flex-shrink: 0; margin-top: 1px; }"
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
            pad = 8
            im = im.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                          min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad)))
        im.save(out_path, optimize=True)
        print(f"wrote {out_path.relative_to(ROOT)} ({im.width}x{im.height})")


def line_div(line):
    return f'<div class="ln">{html.escape(line) or " "}</div>'


def render_annotated_lines(lines, groups):
    """Đóng khung đỏ đánh số quanh dòng minh chứng trên nền chữ cmd.exe đơn sắc."""
    groups = sorted(groups, key=lambda g: g[0])
    out, i, g_idx = [], 0, 0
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
    e = s if pat_end is None else next(i for i in range(s, len(lines)) if re.search(pat_end, lines[i]))
    return s, e


def make_hinh5():
    """Hình 5: Cơ chế vẽ lại 3 bước + kết quả đọc lại từ console Windows thật."""
    console = read_lines("console_typing_while_receiving.txt")
    s2 = slice_between(console, r"^\[2\]", r"^> ổn áp quá trời rồ")[1:]
    s3 = slice_between(console, r"^\[3\]", r"^>")[1:]
    g2 = [
        (*find_range(s2, r"^\[Ngoc\]"), "1. Tin chèn lên trên"),
        (*find_range(s2, r"^> ổn áp quá trời rồ"), "2. Giữ nguyên chữ gõ dở"),
    ]
    g3 = [(*find_range(s3, r"^\[Huy\]"), "3. Backspace + UTF-8 ('à')")]
    s0_h = term_panel("0. Đang gõ dở", '<div class="ln">[Ngoc] ...</div><div class="ln">&gt; ổn áp quá trời rồ_</div>', compact=True)
    s1_h = term_panel(r"1. Xóa dòng (\r\033[K)", '<div class="ln">[Ngoc] ...</div><div class="ln">(xóa dòng nhập hiện tại)</div>', compact=True)
    s2_h = term_panel("2. In tin vừa đến", '<div class="ln">[Ngoc] ...</div><div class="ln">[Ngoc] ủa chạy mượt chưa bro?</div>', compact=True)
    s3_h = term_panel("3. Vẽ lại từ bộ đệm", '<div class="ln">[Ngoc] ủa chạy mượt chưa bro?</div><div class="ln">&gt; ổn áp quá trời rồ_</div>', compact=True)
    p_left = term_panel(r"C:\WINDOWS\system32\cmd.exe — Huy [Tin đến lúc gõ]", render_annotated_lines(s2, g2))
    p_right = term_panel(r"C:\WINDOWS\system32\cmd.exe — Huy [Backspace + tiếng Việt]", render_annotated_lines(s3, g3))
    body = f"""
    <div style="width:960px; margin-bottom:9px;">
      <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:8px;">{s0_h}{s1_h}{s2_h}{s3_h}</div>
    </div>
    <div class="grid2">{p_left}{p_right}</div>
    """
    render_html(body, IMG_DIR / "hinh5_console_redraw.png", width=1020, height=760)


def make_hinh6():
    """Hình 6: Truyền file 3 MB song song với chat (Huy gửi, Ngoc nhận)."""
    sa = read_lines("session_Huy.txt")[2:]
    sb = read_lines("session_Ngoc.txt")[2:]
    sending = slice_between(sa, r"bắn file 3MB", r"100%  Done")
    receiving = slice_between(sb, r"bắn file 3MB", r"Received")
    ga = [
        (*find_range(sending, r"bắn file 3MB"), "1. Chat vẫn chạy"),
        (*find_range(sending, r"10%", r"93%"), "2. Tiến độ mỗi 10%"),
    ]
    gb = [
        (*find_range(receiving, r"bắn file 3MB"), "1. Bên nhận vẫn nhận chat"),
        (*find_range(receiving, r"Received bao cao"), "3. Lưu vào downloads/"),
    ]
    p_left = term_panel(r"C:\WINDOWS\system32\cmd.exe — Huy (file-sender)", render_annotated_lines(sending, ga))
    p_right = mac_panel("ngoc — python3 lanchat.py --name Ngoc (downloads/)", render_annotated_lines(receiving, gb))
    render_html(f'<div class="grid2">{p_left}{p_right}</div>', IMG_DIR / "hinh6_gui_file.png", width=1020, height=680)


def make_hinh7():
    """Hình 7: Phiên chat 3 peer (Huy/Ngoc/Phong) & byte thật bắt được trên dây."""
    sa = read_lines("session_Huy.txt")[2:]
    chat = slice_between(sa, r"Checking that the name", r"Your status is now away")
    wire = [line for line in read_lines("wire_format.txt")[2:] if "hex :" not in line]
    gc = [
        (*find_range(chat, r"New message from Phong", r"\[1 unread\]"), "1. Unread từ peer thứ 3"),
        (*find_range(chat, r"Switched to Phong", r"trà sữa"), "2. Đọc bù khi chuyển chat"),
    ]
    gw = [
        (*find_range(wire, r"^\[UDP\]", r"size: 23 bytes"), "3. Gói UDP HELLO (23 B)"),
        (*find_range(wire, r"Xin ch", r"size: 15 bytes"), "4. MSG|9|Xin ch\\xc3\\xa0o (9 B)"),
        (*find_range(wire, r"\[TCP #3\]", r"size: 41 bytes"), "5. Kết nối TCP riêng gửi file"),
    ]
    p_left = term_panel(r"C:\WINDOWS\system32\cmd.exe — Huy (Huy / Ngoc / Phong)", render_annotated_lines(chat, gc))
    p_right = term_panel(r"C:\WINDOWS\system32\cmd.exe — wire_format.txt", render_annotated_lines(wire, gw))
    render_html(f'<div class="grid2">{p_left}{p_right}</div>', IMG_DIR / "hinh7_phien_chat_wire.png", width=1020, height=880)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    make_hinh5()
    make_hinh6()
    make_hinh7()
    return 0


if __name__ == "__main__":
    sys.exit(main())
