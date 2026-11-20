"""
tests/make_report_pdf.py - Xuất báo cáo docs/BAO_CAO.md ra docs/BAO_CAO.pdf (khổ A4, kèm hình).

Cách làm: đổi Markdown sang HTML bằng bộ chuyển đổi nhỏ trong file này (chỉ hỗ trợ đúng những gì báo cáo dùng:
tiêu đề, đoạn văn, bảng, danh sách, trích dẫn, ảnh có chú thích), rồi nhờ trình duyệt Edge hoặc Chrome có sẵn trên máy
"in" ra PDF ở chế độ không giao diện. Không cần cài thêm thư viện nào.

Chạy:   python tests/make_report_pdf.py
Sau khi sửa báo cáo hoặc chèn ảnh Wireshark vào docs/BAO_CAO.md, chạy lại lệnh này để có PDF mới.
Không có tên test_*.py nên "unittest discover" không chạy file này.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "BAO_CAO.md"
OUTPUT = ROOT / "docs" / "BAO_CAO.pdf"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "msedge", "google-chrome", "chromium",
]

CSS = """
@page { size: A4; margin: 14mm 15mm 15mm 15mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 9.6pt; line-height: 1.4; color: #1f2937; }
h1 { font-size: 19pt; margin: 0 0 6pt; color: #111827; border-bottom: 2px solid #2563eb; padding-bottom: 4pt; }
h2 { font-size: 13pt; margin: 12pt 0 4pt; color: #1d4ed8; page-break-after: avoid; }
h3 { font-size: 11pt; margin: 11pt 0 4pt; color: #111827; page-break-after: avoid; }
p { margin: 4pt 0; }
hr { border: 0; border-top: 1px solid #d1d5db; margin: 10pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-size: 8.6pt; }
th, td { border: 1px solid #d1d5db; padding: 3pt 5pt; vertical-align: top; text-align: left; }
th { background: #eff6ff; }
tr { page-break-inside: avoid; }
blockquote { margin: 6pt 0; padding: 5pt 10pt; background: #fffbeb; border-left: 4px solid #f59e0b; }
ul, ol { margin: 4pt 0 4pt 18pt; padding: 0; }
li { margin: 2pt 0; }
figure { margin: 8pt 0; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 215mm; }
figure img[src*="hinh6"], figure img[src*="hinh8"], figure img[src*="hinh9"] { max-width: 62%; }
figure img[src*="hinh1"], figure img[src*="hinh2"], figure img[src*="hinh3"], figure img[src*="hinh4"] { max-width: 94%; }
figcaption { font-size: 8.5pt; font-style: italic; color: #4b5563; margin-top: 3pt; text-align: left; }
"""


def inline(text):
    """Định dạng trong một dòng: **đậm**, *nghiêng*, ảnh. Escape HTML trước để chữ như < > không bị hiểu nhầm."""
    text = html.escape(text, quote=False)
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img alt="\1" src="\2">', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    return text


def split_row(line):
    """'| a | b |' -> ['a', 'b']  (dấu \\| trong ô là dấu | thật)."""
    cells = line.strip().strip("|").replace("\\|", "\0").split("|")
    return [cell.strip().replace("\0", "|") for cell in cells]


def render_table(rows):
    header, body = split_row(rows[0]), [split_row(row) for row in rows[2:]]
    head = "".join(f"<th>{inline(cell)}</th>" for cell in header)
    lines = "".join("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in body)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{lines}</tbody></table>"


def is_block_start(line):
    return bool(re.match(r"(#|\||>|- |\d+\. |!\[|---$)", line))


def convert(markdown):
    """Markdown -> nội dung HTML."""
    lines, out, i = markdown.splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            out.append(f"<h{level}>{inline(line[level:].strip())}</h{level}>")
            i += 1
        elif line.strip() == "---":
            out.append("<hr>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(render_table(rows))
        elif line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(inline(lines[i][1:].strip()))
                i += 1
            out.append("<blockquote>" + "<br>".join(quote) + "</blockquote>")
        elif re.match(r"(- |\d+\. )", line):
            ordered = line[0].isdigit()
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                item_text = re.sub(r"^(- |\d+\. )", "", lines[i])
                items.append(f"<li>{inline(item_text)}</li>")
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
        elif line.startswith("!["):
            figure = inline(line)
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            caption = ""
            if i < len(lines) and lines[i].startswith("*"):          # dòng chú thích nghiêng ngay dưới ảnh
                caption = f"<figcaption>{inline(lines[i])}</figcaption>"
                i += 1
            out.append(f"<figure>{figure}{caption}</figure>")
        else:
            paragraph = []
            while i < len(lines) and lines[i].strip() and (not paragraph or not is_block_start(lines[i])):
                paragraph.append(inline(lines[i]))
                i += 1
            out.append("<p>" + "<br>".join(paragraph) + "</p>")
    return "\n".join(out)


def find_browser():
    for candidate in BROWSERS:
        found = candidate if os.path.isfile(candidate) else shutil.which(candidate)
        if found:
            return found
    return None


def main():
    browser = find_browser()
    if browser is None:
        print("Không tìm thấy Edge hoặc Chrome. Cách khác: mở docs/BAO_CAO.md bằng VS Code (xem trước Markdown) rồi in ra PDF.")
        return 1
    body = convert(SOURCE.read_text(encoding="utf-8"))
    page = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Báo cáo đồ án Socket</title>'
            f'<base href="{(ROOT / "docs").as_uri()}/"><style>{CSS}</style></head><body>{body}</body></html>')
    with tempfile.TemporaryDirectory() as workdir:
        html_file = Path(workdir) / "report.html"
        html_file.write_text(page, encoding="utf-8")
        command = [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={workdir}/profile",
                   f"--print-to-pdf={OUTPUT}", html_file.as_uri()]
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    if not OUTPUT.exists():
        print("Không tạo được PDF:", result.stderr[-500:])
        return 1
    print(f"Đã tạo {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
