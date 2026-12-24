#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md_to_gzh_html.py — V6.0 原创净室 MIT 版 Markdown → 纯白底纯黑白灰（R=G=B）极简公众号 HTML 渲染器

视觉骨架（对齐极简几何编辑风，零彩色、零圆角堆砌、零阴影、零顶部阅读条、零固定签名）：
- 全文严格纯黑白灰 R=G=B：#FFFFFF / #FAFAFA / #F2F2F2 / #E5E5E5 / #CCCCCC / #999999 / #666666 / #333333 / #1A1A1A / #000000
- **加粗**  → 克制的纯黑加粗 <strong>（绝不再把所有加粗刷成下划线！）
- <u>文字</u> 或 ++文字++ → 全篇精选 6–8 处的纯黑细下划线强调（border-bottom:1.5px solid #000000）
- ==标签== → 极浅灰底 #F2F2F2 小标签（可选）
- ## 章节标题 → 超大浅灰水印编号（01 / 02 / 03 / 04）+ 小号全大写英文标签 + 20px 纯黑标题 + 1px 细灰底线（每段 <p> 仅单一字号，适配微信编辑器）
- ### 小节标题 → 左侧 3px 纯黑竖条小标题
- ![说明](url) → 零圆角 1px #E5E5E5 细线框垂直居中独行大图 + 居中极简灰字说明（无说明则自动省略）
- [待补真实素材：...] → 极简纯白浅灰提示槽位框（绝不伪造假图）
- 装饰性空细线（章节线 / END 两侧短线）均内置 <span leaf=""><br></span>，防微信编辑器吞样式
- 文末仅 1px 细灰短线 + 居中 END（零免责小字、零固定签名模板）
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path
from typing import List, Tuple

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
INLINE_TOKEN_RE = re.compile(
    r"(<u>[^<]+</u>|\+\+[^+]+\+\+|\*\*[^*]+\*\*|==[^=]+==|~~[^~]+~~|`[^`]+`|!\[[^\]]*\]\([^)]+\)|\[[^\]]+\]\([^)]+\))"
)
PLACEHOLDER_RE = re.compile(r"^\[待补真实素材[:：]\s*(.+)\]$")

CHAPTER_TAGS = ["SCENE", "BREAKDOWN", "EVIDENCE", "VERDICT", "CHECK", "NOTES"]

# Strict R=G=B pure black-white-gray palette
C_BG = "#FFFFFF"
C_SUBTLE_BG = "#FAFAFA"
C_TAG_BG = "#F2F2F2"
C_RULE = "#E5E5E5"
C_WATERMARK = "#E5E5E5"
C_MUTED = "#999999"
C_CAPTION = "#666666"
C_BODY = "#333333"
C_DARK = "#1A1A1A"
C_BLACK = "#000000"


def normalize_zh_punct(text: str) -> str:
    """Normalize stray ASCII punctuation/quotes next to CJK chars without touching URLs/code."""
    if not CJK_RE.search(text):
        return text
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
    return f'<span leaf="">{esc}</span>' if mode == "copy" else esc


def br_leaf(mode: str) -> str:
    return '<span leaf=""><br></span>' if mode == "copy" else "<br>"


def render_inline(raw: str, mode: str) -> str:
    out: List[str] = []
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(raw):
        if m.start() > pos:
            plain = normalize_zh_punct(raw[pos:m.start()])
            if plain:
                out.append(leaf(plain, mode))
        tok = m.group(0)
        if tok.startswith("<u>") and tok.endswith("</u>"):
            inner = normalize_zh_punct(tok[3:-4])
            out.append(
                f'<span style="border-bottom:1.5px solid {C_BLACK};padding-bottom:1px;font-weight:600;color:{C_BLACK};">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("++") and tok.endswith("++"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="border-bottom:1.5px solid {C_BLACK};padding-bottom:1px;font-weight:600;color:{C_BLACK};">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("**") and tok.endswith("**"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(f'<strong style="color:{C_BLACK};font-weight:700;">{leaf(inner, mode)}</strong>')
        elif tok.startswith("==") and tok.endswith("=="):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="background:{C_TAG_BG};color:{C_DARK};padding:1px 6px;font-weight:600;">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("~~") and tok.endswith("~~"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="text-decoration:line-through;color:{C_MUTED};">{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("`") and tok.endswith("`"):
            code_txt = tok[1:-1]
            out.append(
                f'<span style="font-family:Consolas,Menlo,monospace;font-size:13.5px;background:{C_TAG_BG};'
                f'color:{C_DARK};padding:1px 5px;">{leaf(code_txt, mode)}</span>'
            )
        elif tok.startswith("!["):
            im = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", tok)
            if im:
                alt = normalize_zh_punct(im.group(1).strip())
                src = html.escape(im.group(2).strip(), quote=True)
                img_block = (
                    f'<section style="border:1px solid {C_RULE};padding:4px;margin:20px 10px '
                    f'{"8px" if alt else "24px"};background:{C_BG};">'
                    '<section style="margin:0;overflow:hidden;">'
                    f'<img src="{src}" alt="{html.escape(alt, quote=True)}" '
                    'style="width:100%;max-width:100%;height:auto;display:block;margin:0 auto;"/>'
                    '</section></section>'
                )
                if alt:
                    img_block += (
                        f'<p style="font-size:12px;color:{C_CAPTION};text-align:center;margin:0 10px 26px;'
                        f'line-height:1.6;letter-spacing:0.3px;">{leaf(alt, mode)}</p>'
                    )
                out.append(img_block)
        else:
            lm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            if lm:
                txt = normalize_zh_punct(lm.group(1))
                href = html.escape(lm.group(2), quote=True)
                out.append(
                    f'<a href="{href}" style="color:{C_DARK};text-decoration:none;border-bottom:1px solid {C_CAPTION};">'
                    f'{leaf(txt, mode)}</a>'
                )
        pos = m.end()
    if pos < len(raw):
        tail = normalize_zh_punct(raw[pos:])
        if tail:
            out.append(leaf(tail, mode))
    return "".join(out)


def parse_table(lines: List[str], mode: str) -> str:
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
        f'<th style="background:{C_DARK};color:{C_BG};font-size:13px;font-weight:700;'
        f'text-align:left;padding:9px 10px;border:1px solid {C_DARK};">{render_inline(c, mode)}</th>'
        for c in head
    )
    trs = []
    for ridx, r in enumerate(body):
        bg = C_BG if ridx % 2 == 0 else C_SUBTLE_BG
        tds = "".join(
            f'<td style="background:{bg};color:{C_BODY};font-size:13px;line-height:1.6;'
            f'padding:9px 10px;border-bottom:1px solid {C_RULE};vertical-align:top;">{render_inline(c, mode)}</td>'
            for c in r
        )
        trs.append(f"<tr>{tds}</tr>")
    return (
        '<section style="margin:22px 10px 26px;overflow-x:auto;">'
        f'<table style="width:100%;border-collapse:collapse;background:{C_BG};">'
        f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></section>'
    )


def convert_markdown(md: str, mode: str = "copy", accent_hex: str = "#000000") -> Tuple[str, str]:
    """Return (section_html, extracted_title). Strictly pure R=G=B grayscale."""
    _ = accent_hex  # Kept for signature backward compatibility; V6 enforces R=G=B pure grayscale.
    lines = md.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks: List[str] = []
    title = ""
    chapter_idx = 0
    i = 0

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue

        # Code block (subtle light gray, zero dark bg)
        if stripped.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            code_txt = "\n".join(buf)
            blocks.append(
                f'<section style="margin:20px 10px 24px;padding:14px 16px;background:{C_SUBTLE_BG};'
                f'border:1px solid {C_RULE};font-family:Consolas,Menlo,monospace;'
                f'font-size:13px;line-height:1.65;color:{C_DARK};word-break:break-word;">'
                f'{leaf(code_txt, mode)}</section>'
            )
            continue

        # Markdown table
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tlines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            blocks.append(parse_table(tlines, mode))
            continue

        # H1 title metadata (platform holds title outside body)
        if stripped.startswith("# ") and not title:
            title = normalize_zh_punct(stripped[2:].strip())
            i += 1
            continue

        # Honest material placeholder slot: [待补真实素材：...]
        pm = PLACEHOLDER_RE.match(stripped)
        if pm:
            desc = normalize_zh_punct(pm.group(1).strip())
            blocks.append(
                f'<section style="margin:20px 10px 24px;padding:16px 18px;background:{C_SUBTLE_BG};'
                f'border:1px solid #CCCCCC;border-left:3px solid {C_DARK};">'
                f'<p style="margin:0 0 6px;font-size:11px;font-weight:700;letter-spacing:1.5px;color:{C_CAPTION};">'
                f'{leaf("待补真实素材", mode)}</p>'
                f'<p style="margin:0;font-size:13.5px;line-height:1.7;color:{C_BODY};">{leaf(desc, mode)}</p>'
                '</section>'
            )
            i += 1
            continue

        # H2 giant watermark chapter number (clean-room geometric minimalism)
        if stripped.startswith("## "):
            chapter_idx += 1
            heading = normalize_zh_punct(stripped[3:].strip())
            num = f"{chapter_idx:02d}"
            eng_tag = CHAPTER_TAGS[(chapter_idx - 1) % len(CHAPTER_TAGS)]
            top_gap = "34px" if chapter_idx == 1 else "52px"
            # Hairline divider before chapter 2+
            if chapter_idx > 1:
                blocks.append(
                    '<section style="padding:0 10px;">'
                    f'<section style="height:1px;background:{C_RULE};margin:0;">{br_leaf(mode)}</section>'
                    '</section>'
                )
            blocks.append(
                f'<section style="margin:{top_gap} 10px 24px;padding-bottom:16px;border-bottom:1px solid {C_RULE};">'
                f'<p style="font-size:44px;font-weight:900;color:{C_WATERMARK};margin:0;line-height:1;letter-spacing:-2px;">'
                f'{leaf(num, mode)}</p>'
                f'<p style="font-size:10px;color:{C_MUTED};font-weight:500;letter-spacing:3px;margin:4px 0 6px;">'
                f'{leaf(eng_tag, mode)}</p>'
                f'<p style="font-size:20px;font-weight:800;color:{C_BLACK};margin:0;line-height:1.4;letter-spacing:0.3px;">'
                f'{leaf(heading, mode)}</p>'
                '</section>'
            )
            i += 1
            continue

        # H3 minimal left hairline subheading
        if stripped.startswith("### "):
            heading = normalize_zh_punct(stripped[4:].strip())
            blocks.append(
                f'<p style="margin:28px 10px 14px;padding-left:12px;border-left:3px solid {C_DARK};'
                f'font-size:16px;font-weight:700;line-height:1.45;color:{C_BLACK};">{leaf(heading, mode)}</p>'
            )
            i += 1
            continue

        # Horizontal hairline rule
        if re.match(r"^-{3,}$", stripped):
            blocks.append(
                '<section style="padding:18px 10px;">'
                f'<section style="height:1px;background:{C_RULE};margin:0;">{br_leaf(mode)}</section>'
                '</section>'
            )
            i += 1
            continue

        # Blockquote (no background fill, pure black left hairline)
        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            q_txt = " ".join(q_lines)
            blocks.append(
                f'<section style="margin:22px 10px 26px;padding:10px 0 10px 18px;border-left:2.5px solid {C_DARK};">'
                f'<p style="margin:0;font-size:15.5px;font-weight:600;line-height:1.8;color:{C_BLACK};">'
                f'{render_inline(q_txt, mode)}</p></section>'
            )
            continue

        # Standalone image line
        if re.match(r"^!\[[^\]]*\]\([^)]+\)$", stripped):
            blocks.append(render_inline(stripped, mode))
            i += 1
            continue

        # List item (plain minimal bullet)
        if re.match(r"^([-*+]|\d+[.、])\s+", stripped):
            item_txt = re.sub(r"^([-*+]|\d+[.、])\s+", "", stripped)
            blocks.append(
                f'<p style="margin:0 10px 12px;padding-left:14px;font-size:15px;line-height:1.8;color:{C_BODY};text-align:justify;">'
                f'{leaf("· ", mode)}{render_inline(item_txt, mode)}</p>'
            )
            i += 1
            continue

        # Regular paragraph
        blocks.append(
            f'<p style="margin:0 10px 20px;font-size:15px;line-height:1.8;color:{C_BODY};'
            f'text-align:justify;letter-spacing:0.3px;">{render_inline(stripped, mode)}</p>'
        )
        i += 1

    # Pure geometric END hairline footer (no disclaimer, no signature template)
    blocks.append(
        '<section style="margin:40px 10px 16px;text-align:center;">'
        '<section style="display:flex;align-items:center;justify-content:center;">'
        f'<span style="height:1px;width:48px;background:{C_RULE};margin-right:16px;">{br_leaf(mode)}</span>'
        f'<span style="font-size:10px;color:{C_MUTED};letter-spacing:4px;font-weight:500;">{leaf("END", mode)}</span>'
        f'<span style="height:1px;width:48px;background:{C_RULE};margin-left:16px;">{br_leaf(mode)}</span>'
        '</section></section>'
    )

    root = (
        f'<section style="background:{C_BG};color:{C_BODY};max-width:677px;margin:0 auto;'
        'padding:18px 0 28px;font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,Microsoft YaHei,sans-serif;'
        'font-size:15px;line-height:1.8;letter-spacing:0.3px;overflow-x:hidden;">\n'
        + "\n".join(blocks)
        + "\n</section>"
    )
    return root, title


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown → 纯白底纯黑白灰（R=G=B）极简公众号 HTML（V6.0）")
    ap.add_argument("input", help="输入 Markdown 草稿路径")
    ap.add_argument("-o", "--output", default="", help="输出纯 <section> HTML 路径")
    ap.add_argument("--mode", choices=["copy", "canvas"], default="copy", help="copy=Mode A(<span leaf>)；canvas=Mode B(纯静态)")
    ap.add_argument("--accent", default="#000000", help="保留参数（V6.0 默认严格纯黑白灰 R=G=B）")
    args = ap.parse_args()

    src = Path(args.input)
    md = src.read_text(encoding="utf-8-sig")
    html_out, title = convert_markdown(md, mode=args.mode, accent_hex=args.accent)
    out_path = Path(args.output) if args.output else src.with_suffix(".gzh.html")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    print(f"[md_to_gzh_html V6.0] OK ({args.mode}) -> {out_path} | title={title or '(none)'} | bytes={len(html_out.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
