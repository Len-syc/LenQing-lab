#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Obsidian 笔记 → 微信公众号排版 HTML（全内联样式，可直接粘贴）。

用法:
    python wechat_format.py <笔记.md> [输出.html]

原则: 只做排版兼容，不改写任何文字内容。
- ![[图片.png]] 内嵌 → base64 data URL（粘贴到公众号时随富文本自动上传）
- 代码块 → pygments 内联高亮（公众号会剥离 class，只保留内联 style）
- 围栏外的 ASCII/框线示意图 → 自动识别并放入等宽文本块，防止错行
- 表格/标题/分割线/行内代码 → 公众号安全样式
"""
import base64
import html
import mimetypes
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import markdown as md_lib
from bs4 import BeautifulSoup, NavigableString
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer
from pygments import highlight as pyg_highlight

ACCENT = "#1e80ff"
FONT_BODY = ('-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",'
             '"Hiragino Sans GB","Microsoft YaHei",sans-serif')
FONT_MONO = 'Consolas,Menlo,"Courier New",monospace'

# 框线/流程示意字符，用于识别围栏之外的 ASCII 图
BOX_CHARS = set("─│┌┐└┘├┤┬┴┼▼►◄▲")

# ---------- 各元素内联样式（公众号安全） ----------
ST_WRAPPER = (f"font-size:15px;color:#3e3e3e;line-height:1.8;letter-spacing:0.5px;"
              f"word-break:break-word;font-family:{FONT_BODY};")
ST_P = "margin:14px 0;"
ST_H1 = (f"margin:34px 0 18px;font-size:20px;font-weight:bold;line-height:1.4;"
         f"color:#1a1a1a;border-left:5px solid {ACCENT};padding-left:12px;")
ST_H2 = (f"margin:30px 0 16px;font-size:17px;font-weight:bold;line-height:1.4;"
         f"color:#1a1a1a;border-left:4px solid {ACCENT};padding-left:10px;")
ST_H3 = (f"margin:26px 0 14px;font-size:16px;font-weight:bold;line-height:1.4;"
         f"color:#1a1a1a;")
ST_H4 = "margin:20px 0 12px;font-size:15px;font-weight:bold;color:#1a1a1a;"
ST_STRONG = "font-weight:bold;color:#1a1a1a;"
ST_EM = "font-style:italic;"
ST_CODE_INLINE = (f"background:#f7f7f7;color:#c7254e;padding:2px 5px;"
                  f"border-radius:3px;font-size:14px;font-family:{FONT_MONO};")
ST_PRE_SEC = ("margin:18px 0;background:#f8f8f8;border:1px solid #eaeaea;"
              "border-radius:6px;")
ST_PRE = ("margin:0;padding:12px 14px;overflow-x:auto;background:transparent;"
          "border:none;")
ST_CODE_PY = (f"font-family:{FONT_MONO};font-size:13px;line-height:1.7;"
              f"white-space:pre-wrap;word-wrap:break-word;background:transparent;"
              f"padding:0;color:#333;")
ST_CODE_TEXT = (f"font-family:{FONT_MONO};font-size:12px;line-height:1.6;"
                f"white-space:pre;background:transparent;padding:0;color:#333;")
ST_UL = "margin:14px 0;padding-left:1.6em;list-style:disc;"
ST_OL = "margin:14px 0;padding-left:1.6em;list-style:decimal;"
ST_LI = "margin:6px 0;"
ST_BLOCKQUOTE = (f"margin:16px 0;border-left:3px solid {ACCENT};background:#f7f9fc;"
                 "padding:10px 12px;color:#666;")
ST_HR = ("margin:26px 0;border:none;border-top:1px dashed #dcdcdc;")
ST_TABLE = "border-collapse:collapse;width:100%;margin:18px 0;font-size:13.5px;"
ST_TH = ("border:1px solid #dcdcdc;padding:8px 10px;background:#f2f6fc;"
         "font-weight:600;color:#333;")
ST_TD = "border:1px solid #e5e5e5;padding:8px 10px;color:#3e3e3e;"
ST_IMG_FULL = "max-width:100%;height:auto;border-radius:4px;width:100%;"
ST_IMG_ROW = "max-width:100%;height:auto;border-radius:4px;width:32%;"
ST_IMG_INLINE = "max-width:100%;height:auto;border-radius:4px;vertical-align:middle;"

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — 公众号排版</title>
<style>
  body {{ margin:0; background:#eceef1; }}
  .toolbar {{
    position:sticky; top:0; z-index:10; background:#fff;
    border-bottom:1px solid #e3e5e8; padding:10px 16px;
    display:flex; align-items:center; gap:12px; flex-wrap:wrap;
    font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
    color:#555;
  }}
  .toolbar button {{
    background:{accent}; color:#fff; border:none; border-radius:6px;
    padding:8px 18px; font-size:14px; cursor:pointer;
  }}
  .toolbar button:active {{ opacity:.85; }}
  .page {{
    max-width:640px; margin:20px auto 60px; background:#fff;
    padding:28px 22px 40px; box-shadow:0 1px 6px rgba(0,0,0,.08);
  }}
</style>
</head>
<body>
<div class="toolbar">
  <button id="copyBtn">📋 复制正文（粘贴到公众号编辑器）</button>
  <span>点击按钮后到公众号后台 Ctrl+V 即可；截图会自动上传，若个别图片没上传，按图片 alt 文件名手动补插。</span>
</div>
<div class="page">
<section id="content" style="{wrapper}">
{article}
</section>
</div>
<script>
document.getElementById('copyBtn').addEventListener('click', function () {{
  var el = document.getElementById('content');
  var range = document.createRange();
  range.selectNodeContents(el);
  var sel = window.getSelection();
  sel.removeAllRanges();
  sel.addRange(range);
  var ok = false;
  try {{ ok = document.execCommand('copy'); }} catch (e) {{}}
  sel.removeAllRanges();
  this.textContent = ok ? '✅ 已复制，去公众号编辑器粘贴' : '❌ 复制失败，请手动全选正文复制';
  var btn = this;
  setTimeout(function () {{ btn.textContent = '📋 复制正文（粘贴到公众号编辑器）'; }}, 2600);
}});
</script>
</body>
</html>
"""


def wrap_ascii_blocks(src: str) -> str:
    """把围栏代码块之外、含框线字符的连续文字块包进 ```text 围栏，
    使其按等宽 + 保留空格渲染（Obsidian 里它们本来就是按行显示的示意图）。"""
    lines = src.split("\n")
    out, i, in_fence = [], 0, False
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            i += 1
            continue
        if in_fence:
            out.append(line)
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].strip():
            j += 1
        run = lines[i:j]
        has_fence = any(x.lstrip().startswith("```") for x in run)
        boxish = sum(1 for x in run if any(c in BOX_CHARS for c in x))
        if not has_fence and len(run) >= 3 and boxish >= 3:
            out.append("```text")
            out.extend(run)
            out.append("```")
        else:
            out.extend(run)
        i = j
        while i < len(lines) and not lines[i].strip():
            out.append(lines[i])
            i += 1
    return "\n".join(out)


def add_style(el, extra: str) -> None:
    old = (el.get("style") or "").strip().rstrip(";")
    el["style"] = (old + ";" + extra) if old else extra


def fix_tables(src: str) -> str:
    """Obsidian 允许表格紧贴上一行文字，标准 markdown 不行——补空行。"""
    out, in_fence = [], False
    row = re.compile(r"^\s*\|.*\|\s*$")
    for line in src.split("\n"):
        is_fence = line.lstrip().startswith("```")
        if not in_fence and row.match(line) and out and out[-1].strip() \
                and not row.match(out[-1]):
            out.append("")
        if not in_fence and is_fence and out and row.match(out[-1]):
            out.append("")  # 表格后紧跟围栏，也补空行
        if is_fence:
            in_fence = not in_fence
        out.append(line)
    return "\n".join(out)


def img_to_data_uri(src: str, base: Path) -> str:
    path = Path(unquote(src.replace("file:///", "").replace("file://", "")))
    if not path.exists():
        # Obsidian 附件目录回退：![[xx.png]] 实际存放在笔记同级的 image/ 子文件夹
        alt = base / "image" / path.name
        if not alt.exists():
            raise FileNotFoundError(f"图片未找到（笔记目录和 image/ 下都没有）: {path.name}")
        path = alt
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def convert(md_path: Path, out_path: Path) -> None:
    base_dir = md_path.parent
    src = md_path.read_text(encoding="utf-8")
    src = fix_tables(wrap_ascii_blocks(src))

    # ![[xx.png]] → 标准 markdown 图片（file URI，稍后统一转 base64）
    def repl(m):
        name = m.group(1).strip()
        uri = (base_dir / name).resolve().as_uri()
        return f"![{Path(name).name}]({uri})"

    src = re.sub(r"!\[\[([^\]]+)\]\]", repl, src)

    raw_html = md_lib.markdown(
        src, extensions=["tables", "fenced_code", "nl2br", "sane_lists"])
    soup = BeautifulSoup(raw_html, "html.parser")

    # div → section（公众号更友好）
    for d in soup.find_all("div"):
        d.name = "section"

    # 图片：file URI → base64（保留 alt=文件名，便于粘贴失败时手动补插）
    for img in soup.find_all("img"):
        img["src"] = img_to_data_uri(img["src"], base_dir)

    # 仅含图片的段落 → 每行一组：单图居中整宽，同一行多图横排
    for p in soup.find_all("p"):
        imgs = p.find_all("img")
        if not imgs or p.get_text(strip=True):
            for img in imgs:
                img["style"] = ST_IMG_INLINE
            continue
        groups, cur = [], []
        for child in p.children:
            if isinstance(child, NavigableString):
                continue
            if child.name == "br":
                groups.append(cur)
                cur = []
            elif child.name == "img":
                cur.append(child)
        if cur:
            groups.append(cur)
        holder = BeautifulSoup("<div></div>", "html.parser")
        for group in groups:
            if not group:
                continue
            sec = soup.new_tag("section")
            if len(group) == 1:
                sec["style"] = "margin:16px 0;text-align:center;"
                group[0]["style"] = ST_IMG_FULL
            else:
                sec["style"] = "margin:16px 0;display:flex;justify-content:space-between;"
                for img in group:
                    img["style"] = ST_IMG_ROW
            for img in group:
                sec.append(img.extract())
            holder.div.append(sec)
        p.replace_with(holder.div.extract())

    # 代码块 → 内联高亮
    for pre in soup.find_all("pre"):
        code = pre.find("code")
        classes = (code.get("class") if code else None) or []
        lang = ""
        for c in classes:
            if c.startswith("language-"):
                lang = c[len("language-"):]
        text = code.get_text() if code else pre.get_text()
        if lang in ("py", "python"):
            inner = pyg_highlight(text, PythonLexer(),
                                  HtmlFormatter(nowrap=True, noclasses=True))
            code_style = ST_CODE_PY
        else:
            inner = html.escape(text)
            code_style = ST_CODE_TEXT
        frag = BeautifulSoup("<section><pre><code></code></pre></section>",
                             "html.parser")
        frag.find("section")["style"] = ST_PRE_SEC
        frag.find("pre")["style"] = ST_PRE
        code_el = frag.find("code")
        code_el["style"] = code_style
        code_el.append(BeautifulSoup(inner, "html.parser"))
        pre.replace_with(frag)

    # 行内代码（跳过代码块里的 <code>，那里已带高亮样式）
    for code in soup.find_all("code"):
        if code.find_parent("pre"):
            continue
        code.attrs = {}
        add_style(code, ST_CODE_INLINE)

    # 常规元素样式
    for el in soup.find_all(["h1", "h2", "h3", "h4"]):
        el.attrs = {"style": {"h1": ST_H1, "h2": ST_H2, "h3": ST_H3,
                              "h4": ST_H4}[el.name]}
    for el in soup.find_all("p"):
        el.attrs = {}
        add_style(el, ST_P)
    for el in soup.find_all("strong"):
        add_style(el, ST_STRONG)
    for el in soup.find_all("em"):
        add_style(el, ST_EM)
    for el in soup.find_all("ul"):
        el.attrs = {"style": ST_UL}
    for el in soup.find_all("ol"):
        el.attrs = {"style": ST_OL}
    for el in soup.find_all("li"):
        add_style(el, ST_LI)
    for el in soup.find_all("blockquote"):
        el.attrs = {"style": ST_BLOCKQUOTE}
    for el in soup.find_all("hr"):
        el.attrs = {"style": ST_HR}
    for el in soup.find_all("table"):
        el.attrs = {"style": ST_TABLE}
    for el in soup.find_all("th"):
        add_style(el, ST_TH)
    for el in soup.find_all("td"):
        add_style(el, ST_TD)
    for el in soup.find_all("a"):
        add_style(el, f"color:{ACCENT};")

    # 清掉空段落
    for p in soup.find_all("p"):
        if not p.get_text(strip=True) and not p.find(["img", "br", "code"]):
            p.decompose()

    article = soup.decode()
    page = PAGE_TEMPLATE.format(
        title=md_path.stem, accent=ACCENT, wrapper=ST_WRAPPER, article=article)
    out_path.write_text(page, encoding="utf-8")
    print(f"OK -> {out_path}  ({out_path.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    md_file = Path(sys.argv[1])
    out_file = Path(sys.argv[2]) if len(sys.argv) > 2 else \
        md_file.with_name(f"{md_file.stem} - 公众号.html")
    convert(md_file, out_file)
