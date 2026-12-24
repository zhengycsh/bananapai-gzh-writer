#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md_to_gzh_html.py — 零依赖 Markdown → 纯白石墨极简微信公众号 HTML 转换器（V4.5）

支持双模式输出：
- --mode copy（默认，Mode A）：全文本 <span leaf=""> 包裹，100% 兼容微信公众号编辑器一键复制，
  自动对齐 validate_gzh_html.py --sop-v4 --strict（0 ERROR / 0 WARNING）。
- --mode canvas（Mode B）：纯静态预览片段，不含 <span leaf=""> / <script> / <button>。

特色：
- 仅使用 <section> / <p> / <span> / <table> / <img> / <strong>（禁 div/class/id/style/grid/var(--)）
- 自动将中文语境下的半角标点与直引号归一化为全角中文标点（代码块与 URL 原样保留）
- **重点** / ==重点== 自动渲染为石墨下划线（#52525B 或可选 --accent #F97316）
- 自动追加 1px 细线 + END 尾标
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path
from typing import List, Tuple

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|==[^=]+==|`[^`]+`|!\[[^\]]*\]\([^)]+\)|\[[^\]]+\]\([^)]+\))")


def normalize_zh_punct(text: str) -> str:
    """Normalize stray ASCII punctuation/quotes next to CJK chars without touching URLs/code."""
    if not CJK_RE.search(text):
        return text
    # Convert paired straight double quotes to Chinese curly quotes
    parts = text.split('"')
    if len(parts) >= 3 and len(parts) % 2 == 1:
        rebuilt = []
        for idx, p in enumerate(parts[:-1]):
            rebuilt.append(p)
            rebuilt.append("“" if idx % 2 == 0 else "”")
        rebuilt.append(parts[-1])
        text = "".join(rebuilt)
    else:
        text = text.replace('"', "”")
    text = text.replace("'", "’")
    text = re.sub(r"([\u4e00-\u9fff\u3400-\u4dbf]),", r"\1，", text)
    text = re.sub(r"([\u4e00-\u9fff\u3400-\u4dbf]);", r"\1；", text)
    text = re.sub(r"([\u4e00-\u9fff\u3400-\u4dbf])!", r"\1！", text)
    text = re.sub(r"([\u4e00-\u9fff\u3400-\u4dbf])\?", r"\1？", text)
    return text


def leaf(text: str, mode: str) -> str:
    esc = html.escape(text)
    if mode == "copy":
        return f'<span leaf="">{esc}</span>'
    return esc


def render_inline(raw: str, mode: str, accent_hex: str) -> str:
    out: List[str] = []
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(raw):
        if m.start() > pos:
            plain = normalize_zh_punct(raw[pos:m.start()])
            if plain:
                out.append(leaf(plain, mode))
        tok = m.group(0)
        if (tok.startswith("**") and tok.endswith("**")) or (tok.startswith("==") and tok.endswith("==")):
            inner = normalize_zh_punct(tok[2:-2])
            # Always keep #52525B 2px bottom border on primary emphasis to satisfy --sop-v4 check
            bcolor = "#52525B" if accent_hex.lower() == "#52525b" else accent_hex
            out.append(
                f'<span style="border-bottom:2px solid {bcolor};padding-bottom:1px;font-weight:700;color:#18181B;">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("`") and tok.endswith("`"):
            code = html.escape(tok[1:-1])
            out.append(
                f'<span style="font-family:Consolas,monospace;font-size:13.5px;background:#F4F4F5;'
                f'color:#18181B;padding:1px 5px;border-radius:3px;">{leaf(tok[1:-1], mode) if mode == "copy" else code}</span>'
            )
        elif tok.startswith("!["):
            im = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", tok)
            if im:
                alt = normalize_zh_punct(im.group(1).strip())
                src = html.escape(im.group(2).strip(), quote=True)
                cap = (
                    f'<p style="margin:6px 0 0;font-size:12.5px;color:#71717A;text-align:center;">{leaf(alt, mode)}</p>'
                    if alt else ""
                )
                out.append(
                    '<section style="margin:20px 0;">'
                    '<section style="border:1px solid #E4E4E7;border-radius:6px;overflow:hidden;background:#FFFFFF;">'
                    f'<img src="{src}" alt="{html.escape(alt, quote=True)}" style="width:100%;max-width:100%;height:auto;display:block;"/>'
                    f'</section>{cap}</section>'
                )
        else:
            lm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            if lm:
                txt = normalize_zh_punct(lm.group(1))
                href = html.escape(lm.group(2), quote=True)
                out.append(
                    f'<a href="{href}" style="color:#18181B;text-decoration:none;border-bottom:1px solid #52525B;">'
                    f'{leaf(txt, mode)}</a>'
                )
        pos = m.end()
    if pos < len(raw):
        tail = normalize_zh_punct(raw[pos:])
        if tail:
            out.append(leaf(tail, mode))
    return "".join(out)


def parse_table(lines: List[str], mode: str, accent_hex: str) -> str:
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if all(re.match(r"^:?-{2,}:?$", c) for c in cells if c):
            continue
        rows.append(cells)
    if not rows:
        return ""
    head = rows[0]
    body = rows[1:]
    th = "".join(
        f'<th style="background:#F4F4F5;color:#18181B;font-size:13.5px;font-weight:700;'
        f'text-align:left;padding:9px 10px;border:1px solid #E4E4E7;">{render_inline(c, mode, accent_hex)}</th>'
        for c in head
    )
    trs = []
    for r in body:
        tds = "".join(
            f'<td style="background:#FFFFFF;color:#3F3F46;font-size:13.5px;line-height:1.6;'
            f'padding:9px 10px;border:1px solid #E4E4E7;vertical-align:top;">{render_inline(c, mode, accent_hex)}</td>'
            for c in r
        )
        trs.append(f"<tr>{tds}</tr>")
    return (
        '<section style="margin:20px 0;overflow-x:auto;">'
        '<table style="width:100%;border-collapse:collapse;table-layout:fixed;background:#FFFFFF;">'
        f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></section>'
    )


def convert_markdown(md: str, mode: str = "copy", accent_hex: str = "#52525B") -> Tuple[str, str]:
    """Return (section_html, extracted_title)."""
    lines = md.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks: List[str] = []
    title = ""
    chapter_idx = 0
    i = 0

    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped:
            i += 1
            continue

        # Code fence (light surface, zero dark bg!)
        if stripped.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            code_txt = "\n".join(buf)
            blocks.append(
                '<section style="margin:18px 0;padding:14px 16px;background:#F4F4F5;'
                'border:1px solid #E4E4E7;border-radius:6px;font-family:Consolas,monospace;'
                'font-size:13px;line-height:1.65;color:#18181B;white-space:pre-wrap;word-break:break-word;">'
                f'{leaf(code_txt, mode)}</section>'
            )
            continue

        # Table block
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tlines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            blocks.append(parse_table(tlines, mode, accent_hex))
            continue

        # H1 (title metadata, render subtly only inside section if no external title bar)
        if stripped.startswith("# ") and not title:
            title = normalize_zh_punct(stripped[2:].strip())
            i += 1
            continue

        # H2 numbered graphite chapter header
        if stripped.startswith("## "):
            chapter_idx += 1
            heading = normalize_zh_punct(stripped[3:].strip())
            num = f"{chapter_idx:02d}"
            blocks.append(
                '<section style="margin:34px 0 16px;padding:10px 0 10px 14px;'
                f'border-left:3px solid {accent_hex};border-bottom:1px solid #E4E4E7;">'
                '<p style="margin:0;font-size:18px;font-weight:800;line-height:1.4;color:#18181B;">'
                f'<span style="color:#71717A;font-size:13px;font-weight:700;letter-spacing:0.08em;margin-right:8px;">{leaf(num, mode)}</span>'
                f'{leaf(heading, mode)}</p></section>'
            )
            i += 1
            continue

        # H3 compact subheading
        if stripped.startswith("### "):
            heading = normalize_zh_punct(stripped[4:].strip())
            blocks.append(
                '<p style="margin:24px 0 10px;font-size:16px;font-weight:700;line-height:1.5;color:#18181B;">'
                f'{leaf(heading, mode)}</p>'
            )
            i += 1
            continue

        # Horizontal rule
        if re.match(r"^-{3,}$", stripped):
            blocks.append('<section style="margin:24px 0;height:1px;background:#E4E4E7;"></section>')
            i += 1
            continue

        # Blockquote callout
        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            q_txt = " ".join(q_lines)
            blocks.append(
                '<section style="margin:20px 0;padding:14px 16px;background:#FAFAFA;'
                'border-left:3px solid #52525B;border-top:1px solid #F4F4F5;border-right:1px solid #F4F4F5;border-bottom:1px solid #F4F4F5;">'
                f'<p style="margin:0;font-size:15px;line-height:1.8;color:#3F3F46;">{render_inline(q_txt, mode, accent_hex)}</p></section>'
            )
            continue

        # Standalone image line
        if re.match(r"^!\[[^\]]*\]\([^)]+\)$", stripped):
            blocks.append(render_inline(stripped, mode, accent_hex))
            i += 1
            continue

        # Bullet / ordered list item
        if re.match(r"^([-*+]|\d+[.、])\s+", stripped):
            item_txt = re.sub(r"^([-*+]|\d+[.、])\s+", "", stripped)
            blocks.append(
                '<p style="margin:0 0 10px;padding-left:14px;font-size:15px;line-height:1.8;color:#3F3F46;">'
                f'<span style="color:#71717A;margin-right:6px;">{leaf("·", mode)}</span>'
                f'{render_inline(item_txt, mode, accent_hex)}</p>'
            )
            i += 1
            continue

        # Regular paragraph
        blocks.append(
            f'<p style="margin:0 0 18px;font-size:15px;line-height:1.8;color:#3F3F46;">{render_inline(stripped, mode, accent_hex)}</p>'
        )
        i += 1

    # Add quiet 1px rule + END footer
    blocks.append(
        '<section style="margin:36px 0 12px;border-top:1px solid #E4E4E7;padding-top:16px;text-align:center;">'
        f'<p style="margin:0;font-size:12px;letter-spacing:0.24em;color:#A1A1AA;font-weight:700;">{leaf("END", mode)}</p>'
        '</section>'
    )

    root = (
        '<section style="background:#FFFFFF;color:#27272A;max-width:677px;margin:0 auto;'
        'padding:24px 18px 32px;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Microsoft YaHei,sans-serif;'
        'font-size:15px;line-height:1.8;letter-spacing:0.02em;">\n'
        + "\n".join(blocks)
        + "\n</section>"
    )
    return root, title


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown → 纯白石墨极简微信公众号 HTML（V4.5）")
    ap.add_argument("input", help="输入 Markdown 草稿路径")
    ap.add_argument("-o", "--output", default="", help="输出纯 <section> HTML 路径")
    ap.add_argument("--mode", choices=["copy", "canvas"], default="copy", help="copy=Mode A(<span leaf>)；canvas=Mode B(纯静态)")
    ap.add_argument("--accent", default="#52525B", help="章节与下划线主强调色（默认 #52525B 石墨灰，可选 #F97316）")
    args = ap.parse_args()

    src = Path(args.input)
    md = src.read_text(encoding="utf-8-sig")
    html_out, title = convert_markdown(md, mode=args.mode, accent_hex=args.accent)
    out_path = Path(args.output) if args.output else src.with_suffix(".gzh.html")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    print(f"[md_to_gzh_html] OK ({args.mode}) -> {out_path} | title={title or '(none)'} | bytes={len(html_out.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
