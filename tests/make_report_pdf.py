"""
tests/make_report_pdf.py - Xuất docs/report_cover.html + docs/BAO_CAO.md thành docs/BAO_CAO.pdf chuẩn HCMUS.

Cách làm: ghép trang bìa chuẩn HCMUS (docs/report_cover.html) với nội dung docs/BAO_CAO.md,
đổi Markdown sang HTML kèm bảng, chữ ký thành viên, hình PNG và hook ảnh Wireshark tự động,
in ra PDF bằng Microsoft Edge/Chrome headless rồi đóng dấu số trang bằng PyMuPDF (bìa không số).

Chạy: python tests/make_report_pdf.py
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

import fitz

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SOURCE = DOCS / "BAO_CAO.md"
COVER = DOCS / "report_cover.html"
CSS_PATH = DOCS / "report_style.css"
OUTPUT = DOCS / "BAO_CAO.pdf"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "msedge", "google-chrome", "chromium",
]
INLINE_IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
ORDERED_RE = re.compile(r"^\d+\.\s+")


def plain_text(md_text):
    text = re.sub(r"`([^`]*)`", r"\1", md_text)
    return re.sub(r"\*\*(.+?)\*\*|\*(.+?)\*", r"\1\2", text).strip()


def to_uri(src):
    return (DOCS / src).resolve().as_uri()


def inline(text):
    """Định dạng trong dòng: `code`, ảnh nhỏ trong bảng (chữ ký), **đậm**, *nghiêng*."""
    saved = []

    def stash_code(m):
        saved.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(saved) - 1}\x00"

    def stash_img(m):
        saved.append(f'<img class="inline-img" src="{to_uri(m.group(2))}" alt="{html.escape(m.group(1))}">')
        return f"\x00{len(saved) - 1}\x00"

    safe = re.sub(r"`([^`]*)`", stash_code, text)
    safe = INLINE_IMG.sub(stash_img, safe)
    safe = html.escape(safe, quote=False)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", safe)
    return re.sub(r"\x00(\d+)\x00", lambda m: saved[int(m.group(1))], safe)


def split_row(line):
    cells = line.strip().strip("|").replace("\\|", "\0").split("|")
    return [cell.strip().replace("\0", "|") for cell in cells]


def render_table(rows):
    aligns = []
    for spec in split_row(rows[1]):
        if spec.startswith(":") and spec.endswith(":"):
            aligns.append("center")
        elif spec.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")

    def row_html(cells, tag):
        tds = "".join(f'<{tag} style="text-align:{aligns[i] if i < len(aligns) else "left"}">{inline(c)}</{tag}>'
                      for i, c in enumerate(cells))
        return f"<tr>{tds}</tr>"

    head_cells = split_row(rows[0])
    head = row_html(head_cells, "th")
    body = "".join(row_html(split_row(r), "td") for r in rows[2:])
    cls = ' class="members-table"' if (head_cells and head_cells[0] == "MSSV") else ""
    return f"<table{cls}><thead>{head}</thead><tbody>{body}</tbody></table>"


def is_block_start(line):
    s = line.strip()
    return bool(re.match(r"(#|\||>|- |\d+\. |!\[|---|<!--)", s))


def convert(markdown):
    """Đổi Markdown sang HTML đồng thời thu thập danh sách mục (h2/h3) và hình minh họa."""
    lines, out, headings, figures, seen_toc, i = markdown.splitlines(), [], [], [], False, 0
    sec_no = fig_no = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
        elif s.startswith("<!--"):
            if "pagebreak" in s:
                out.append('<div class="page-break"></div>')
            elif re.match(r"<!--\s*toc\s*-->", s):
                seen_toc = True
                out.append("<!--TOC_SLOT-->")
            i += 1
        elif s.startswith("#"):
            level = len(s) - len(s.lstrip("#"))
            raw_title = s[level:].strip()
            plain = plain_text(raw_title)
            if level in (2, 3):
                sec_no += 1
                anchor = f"sec-{sec_no}"
                headings.append((level, raw_title, plain, anchor, seen_toc))
                cls = ' class="plain-head"' if (level == 2 and plain in ("Bảng thông tin thành viên", "Thông tin chung")) else ""
                out.append(f'<h{level} id="{anchor}"{cls}>{inline(raw_title)}</h{level}>')
            else:
                out.append(f"<h{level}>{inline(raw_title)}</h{level}>")
            i += 1
        elif s == "---":
            out.append("<hr>")
            i += 1
        elif s.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(render_table(rows))
        elif s.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(inline(lines[i].strip()[1:].strip()))
                i += 1
            out.append("<blockquote>" + "<br>".join(quote) + "</blockquote>")
        elif s.startswith("- ") or ORDERED_RE.match(s):
            ordered = bool(ORDERED_RE.match(s))
            items = []
            while i < len(lines) and (lines[i].strip().startswith("- ") or ORDERED_RE.match(lines[i].strip())):
                item = ORDERED_RE.sub("", lines[i].strip(), count=1) if ordered else lines[i].strip()[2:]
                items.append(f"<li>{inline(item)}</li>")
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
        elif s.startswith("!["):
            m = INLINE_IMG.match(s)
            cls = ' class="ws-img"' if ("udp_broadcast" in m.group(2) or "tcp_handshake" in m.group(2)) else ""
            img_tag = f'<img{cls} src="{to_uri(m.group(2))}" alt="{html.escape(m.group(1))}">'
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            cap = ""
            if i < len(lines) and lines[i].strip().startswith("*"):
                cap_raw = lines[i].strip()
                cap = f"<figcaption>{inline(cap_raw)}</figcaption>"
                i += 1
            fig_no += 1
            anchor = f"fig-{fig_no}"
            fig_label = m.group(1).strip()
            fig_key = re.match(r"^(Hình\s+\d+\w*\.)", fig_label).group(1)
            figures.append((fig_label, fig_key, anchor))
            out.append(f'<figure id="{anchor}">{img_tag}{cap}</figure>')
        else:
            para = []
            while i < len(lines) and lines[i].strip() and (not para or not is_block_start(lines[i])):
                para.append(inline(lines[i].strip()))
                i += 1
            out.append("<p>" + " ".join(para) + "</p>")
    return "\n".join(out), headings, figures


def toc_row(cls, anchor, label_html, page_num):
    return (f'<a class="toc-row {cls}" href="#{anchor}"><span class="toc-label">{label_html}</span>'
            f'<span class="toc-dots"></span><span class="toc-page">{page_num}</span></a>')


def render_toc(headings, figures, pages):
    rows = [toc_row("lvl1" if lvl == 2 else "lvl2", anchor, inline(raw), pages.get(("h", key), "00"))
            for lvl, raw, key, anchor, _ in headings]
    fig_rows = [toc_row("fig", anchor, html.escape(label), pages.get(("f", key), "00"))
                for label, key, anchor in figures]
    fig_block = f'<div class="toc-sub">DANH MỤC HÌNH ẢNH</div><div class="toc-list">{"".join(fig_rows)}</div>' if fig_rows else ""
    return f'<div class="toc-title">MỤC LỤC</div><div class="toc-list">{"".join(rows)}</div>{fig_block}'


def norm_pdf_text(text):
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"\s+([,.:;)])", r"\1", text).replace("( ", "(")


def resolve_pages(pdf_path, headings, figures):
    doc = fitz.open(pdf_path)
    raw_lines = [p.get_text("text").splitlines() for p in doc]
    texts = [norm_pdf_text(p.get_text("text")) for p in doc]
    doc.close()
    toc_pages = [i for i, t in enumerate(texts) if "MỤC LỤC" in t and "DANH MỤC HÌNH ẢNH" in t]
    if len(toc_pages) != 1:
        raise RuntimeError(f"Mục lục phải nằm gọn trên 1 trang riêng (hiện tại chiếm {len(toc_pages)} trang: {toc_pages}).")
    toc_idx, pages, search_from, first_post = toc_pages[0], {}, 1, None
    for _, _, key, _, after_toc in headings:
        if after_toc and first_post is None:
            first_post = key
            search_from = toc_idx + 1
        lo, hi = (search_from, toc_idx) if not after_toc else (max(search_from, toc_idx + 1), len(texts))
        needle = norm_pdf_text(key)
        found = next((i for i in range(lo, hi) if needle in texts[i]), None)
        if found is None:
            raise RuntimeError(f"Không tìm thấy mục trong PDF: {needle}")
        pages[("h", key)] = found
        search_from = found
    if first_post is None or pages[("h", first_post)] != toc_idx + 1:
        raise RuntimeError(f"Mục lục bị tràn sang trang {toc_idx + 1} trước mục '{first_post}'.")
    fig_from = toc_idx + 1
    for _, fig_key, _ in figures:
        found = next((i for i in range(fig_from, len(raw_lines))
                      if any(line.lstrip().startswith(fig_key) for line in raw_lines[i])), None)
        if found is None:
            raise RuntimeError(f"Không tìm thấy hình trong PDF: {fig_key}")
        pages[("f", fig_key)] = found
        fig_from = found
    return pages, toc_idx


def print_pdf(browser, html_text, html_file, out_pdf, profile_dir):
    html_file.write_text(html_text, encoding="utf-8")
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer",
           f"--user-data-dir={profile_dir}", f"--print-to-pdf={out_pdf}", html_file.as_uri()]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not out_pdf.exists():
        raise RuntimeError("Không tạo được PDF: " + res.stderr[-500:])


def find_browser():
    for cand in BROWSERS:
        found = cand if os.path.isfile(cand) else shutil.which(cand)
        if found:
            return found
    return None


def add_page_numbers(raw_pdf, final_pdf):
    doc = fitz.open(raw_pdf)
    total = doc.page_count
    for idx, page in enumerate(doc):
        if idx == 0:
            continue
        num = str(idx)
        w, h = page.rect.width, page.rect.height
        tw = fitz.get_text_length(num, fontname="tiro", fontsize=11.5)
        page.insert_text(((w - tw) / 2, h - 28), num, fontname="tiro", fontsize=11.5)
    doc.save(final_pdf)
    doc.close()
    return total


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    browser = find_browser()
    if browser is None:
        print("Không tìm thấy Edge hoặc Chrome.")
        return 1
    cover_html = re.sub(r'src="(?!file:|https?:)([^"]+)"', lambda m: f'src="{to_uri(m.group(1))}"',
                        COVER.read_text(encoding="utf-8"))
    body_html, headings, figures = convert(SOURCE.read_text(encoding="utf-8"))
    css_text = CSS_PATH.read_text(encoding="utf-8")
    tpl = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Báo cáo đồ án Socket</title>'
           f'<style>{css_text}</style></head><body>{cover_html}<div class="page-break"></div>{body_html}</body></html>')
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        html_file, pass1_pdf, raw_pdf, profile = td_path / "report.html", td_path / "_p1.pdf", td_path / "_raw.pdf", td_path / "profile"
        print_pdf(browser, tpl.replace("<!--TOC_SLOT-->", render_toc(headings, figures, {})), html_file, pass1_pdf, profile)
        pages, toc_idx = resolve_pages(pass1_pdf, headings, figures)
        print_pdf(browser, tpl.replace("<!--TOC_SLOT-->", render_toc(headings, figures, pages)), html_file, raw_pdf, profile)
        total = add_page_numbers(raw_pdf, OUTPUT)
    print(f"Đã tạo {OUTPUT.relative_to(ROOT)}: {total} trang (1 bìa + {total - 1} trang nội dung, mục lục ở trang {toc_idx}), {OUTPUT.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
