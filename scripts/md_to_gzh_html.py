#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md_to_gzh_html.py — V6.5 双主题净室 MIT 版 Markdown → 微信公众号内联 HTML 渲染器

支持两套完全独立原创的净室 MIT 排版皮肤（零第三方 AGPL 代码拷贝）：
1. --theme mono-rgb（默认）：
   严格纯黑白灰 R=G=B（#FFFFFF / #FAFAFA / #F2F2F2 / #E5E5E5 / #999999 / #666666 / #333333 / #1A1A1A / #000000），
   适配 1,600–2,200 字高密度快节奏科技评测，零彩色、零顶部阅读条、零固定签名模板。
2. --theme graphite-orange（深度长评可选）：
   #F4F4F5 浅灰纸面外框 + 677px 纯白正文卡片 + #27272A 深炭标题/表头 + #F97316 橘色细下划线与重点竖条，
   适配 2,500–3,500+ 字多模型横向压测长文。

语法约定：
- **加粗**  → 克制的加粗 <strong>（绝不再把所有加粗自动刷下划线！）
- <u>文字</u> 或 ++文字++ → 精选 6–8 处重点下划线强调
- ==标签== → 浅灰/浅橘底色小标签（可选）
- ## 章节标题 → 01/02/03/04 编号章节头
- ### 小节标题 → 左侧细竖条小标题
- ![说明](url) → 1px 细线框垂直居中独行大图 + 居中说明（无说明则自动省略）
- [待补真实素材：...] → 极简浅灰诚实待补槽位框（绝不伪造假图）
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path
from typing import Dict, List, Tuple

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
INLINE_TOKEN_RE = re.compile(
    r"(<u>[^<]+</u>|\+\+[^+]+\+\+|\*\*[^*]+\*\*|==[^=]+==|~~[^~]+~~|`[^`]+`|!\[[^\]]*\]\([^)]+\)|\[[^\]]+\]\([^)]+\))"
)
PLACEHOLDER_RE = re.compile(r"^\[待补真实素材[:：]\s*(.+)\]$")

CHAPTER_TAGS = ["SCENE", "BREAKDOWN", "EVIDENCE", "VERDICT", "CHECK", "NOTES"]

THEMES: Dict[str, Dict[str, str]] = {
    "mono-rgb": {
        "outer_bg": "#FFFFFF",
        "card_bg": "#FFFFFF",
        "card_border": "0",
        "subtle_bg": "#FAFAFA",
        "tag_bg": "#F2F2F2",
        "tag_fg": "#1A1A1A",
        "rule": "#E5E5E5",
        "watermark": "#E5E5E5",
        "muted": "#999999",
        "caption": "#666666",
        "body": "#333333",
        "dark": "#1A1A1A",
        "black": "#000000",
        "accent": "#000000",
        "accent_soft": "#FAFAFA",
        "placeholder_border": "#CCCCCC",
        "th_bg": "#1A1A1A",
        "th_fg": "#FFFFFF",
    },
    "graphite-orange": {
        "outer_bg": "#F4F4F5",
        "card_bg": "#FFFFFF",
        "card_border": "1px solid #E4E4E7",
        "subtle_bg": "#FAFAFA",
        "tag_bg": "#FFF7ED",
        "tag_fg": "#C2410C",
        "rule": "#E4E4E7",
        "watermark": "#E4E4E7",
        "muted": "#71717A",
        "caption": "#52525B",
        "body": "#27272A",
        "dark": "#18181B",
        "black": "#18181B",
        "accent": "#F97316",
        "accent_soft": "#FFF7ED",
        "placeholder_border": "#D4D4D8",
        "th_bg": "#27272A",
        "th_fg": "#FFFFFF",
    },
}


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


def render_inline(raw: str, mode: str, t: Dict[str, str]) -> str:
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
                f'<span style="border-bottom:1.5px solid {t["accent"]};padding-bottom:1px;font-weight:600;color:{t["black"]};">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("++") and tok.endswith("++"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="border-bottom:1.5px solid {t["accent"]};padding-bottom:1px;font-weight:600;color:{t["black"]};">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("**") and tok.endswith("**"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(f'<strong style="color:{t["black"]};font-weight:700;">{leaf(inner, mode)}</strong>')
        elif tok.startswith("==") and tok.endswith("=="):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="background:{t["tag_bg"]};color:{t["tag_fg"]};padding:1px 6px;font-weight:600;">'
                f'{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("~~") and tok.endswith("~~"):
            inner = normalize_zh_punct(tok[2:-2])
            out.append(
                f'<span style="text-decoration:line-through;color:{t["muted"]};">{leaf(inner, mode)}</span>'
            )
        elif tok.startswith("`") and tok.endswith("`"):
            code_txt = tok[1:-1]
            out.append(
                f'<span style="font-family:Consolas,Menlo,monospace;font-size:13.5px;background:{t["subtle_bg"]};'
                f'border:1px solid {t["rule"]};color:{t["dark"]};padding:1px 5px;">{leaf(code_txt, mode)}</span>'
            )
        elif tok.startswith("!["):
            im = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", tok)
            if im:
                alt = normalize_zh_punct(im.group(1).strip())
                src = html.escape(im.group(2).strip(), quote=True)
                img_block = (
                    f'<section style="border:1px solid {t["rule"]};padding:4px;margin:20px 10px '
                    f'{"8px" if alt else "24px"};background:{t["card_bg"]};">'
                    '<section style="margin:0;overflow:hidden;">'
                    f'<img src="{src}" alt="{html.escape(alt, quote=True)}" '
                    'style="width:100%;max-width:100%;height:auto;display:block;margin:0 auto;"/>'
                    '</section></section>'
                )
                if alt:
                    img_block += (
                        f'<p style="font-size:12px;color:{t["caption"]};text-align:center;margin:0 10px 26px;'
                        f'line-height:1.6;letter-spacing:0.3px;">{leaf(alt, mode)}</p>'
                    )
                out.append(img_block)
        else:
            lm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", tok)
            if lm:
                txt = normalize_zh_punct(lm.group(1))
                href = html.escape(lm.group(2), quote=True)
                out.append(
                    f'<a href="{href}" style="color:{t["dark"]};text-decoration:none;border-bottom:1px solid {t["accent"]};">'
                    f'{leaf(txt, mode)}</a>'
                )
        pos = m.end()
    if pos < len(raw):
        tail = normalize_zh_punct(raw[pos:])
        if tail:
            out.append(leaf(tail, mode))
    return "".join(out)


def parse_table(lines: List[str], mode: str, t: Dict[str, str]) -> str:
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
        f'<th style="background:{t["th_bg"]};color:{t["th_fg"]};font-size:12.5px;font-weight:700;'
        f'letter-spacing:0.3px;text-align:left;padding:11px 12px;border:1px solid {t["th_bg"]};font-variant-numeric:tabular-nums;">{render_inline(c, mode, t)}</th>'
        for c in head
    )
    trs = []
    for ridx, r in enumerate(body):
        bg = t["card_bg"] if ridx % 2 == 0 else t["subtle_bg"]
        tds = "".join(
            f'<td style="background:{bg};color:{t["body"]};font-size:13px;line-height:1.65;'
            f'padding:11px 12px;border-bottom:1px solid {t["rule"]};vertical-align:top;font-variant-numeric:tabular-nums;">{render_inline(c, mode, t)}</td>'
            for c in r
        )
        trs.append(f"<tr>{tds}</tr>")
    return (
        '<section style="margin:22px 10px 26px;overflow-x:auto;">'
        f'<table style="width:100%;border-collapse:collapse;background:{t["card_bg"]};">'
        f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></section>'
    )


def convert_markdown(
    md: str,
    mode: str = "copy",
    accent_hex: str = "#000000",
    theme: str = "mono-rgb",
) -> Tuple[str, str]:
    """Return (section_html, extracted_title). Themes: mono-rgb (strict R=G=B) | graphite-orange."""
    _ = accent_hex
    if theme not in THEMES:
        raise ValueError(f"Unknown theme: {theme}. Choose from {list(THEMES)}")
    t = THEMES[theme]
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

        if stripped.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            code_txt = "\n".join(buf)
            blocks.append(
                f'<section style="margin:20px 10px 24px;padding:14px 16px;background:{t["subtle_bg"]};'
                f'border:1px solid {t["rule"]};font-family:Consolas,Menlo,monospace;'
                f'font-size:13px;line-height:1.65;color:{t["dark"]};word-break:break-word;">'
                f'{leaf(code_txt, mode)}</section>'
            )
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tlines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tlines.append(lines[i])
                i += 1
            blocks.append(parse_table(tlines, mode, t))
            continue

        if stripped.startswith("# ") and not title:
            title = normalize_zh_punct(stripped[2:].strip())
            i += 1
            continue

        pm = PLACEHOLDER_RE.match(stripped)
        if pm:
            desc = normalize_zh_punct(pm.group(1).strip())
            blocks.append(
                f'<section style="margin:20px 10px 24px;padding:16px 18px;background:{t["accent_soft"]};'
                f'border:1px solid {t["placeholder_border"]};border-left:3px solid {t["accent"]};">'
                f'<p style="margin:0 0 6px;font-size:11px;font-weight:700;letter-spacing:1.5px;color:{t["caption"]};">'
                f'{leaf("待补真实素材", mode)}</p>'
                f'<p style="margin:0;font-size:13.5px;line-height:1.7;color:{t["body"]};">{leaf(desc, mode)}</p>'
                '</section>'
            )
            i += 1
            continue

        if stripped.startswith("## "):
            chapter_idx += 1
            heading = normalize_zh_punct(stripped[3:].strip())
            num = f"{chapter_idx:02d}"
            eng_tag = CHAPTER_TAGS[(chapter_idx - 1) % len(CHAPTER_TAGS)]
            top_gap = "34px" if chapter_idx == 1 else "52px"
            if chapter_idx > 1:
                blocks.append(
                    '<section style="padding:0 10px;">'
                    f'<section style="height:1px;background:{t["rule"]};margin:0;">{br_leaf(mode)}</section>'
                    '</section>'
                )
            if theme == "graphite-orange":
                blocks.append(
                    f'<section style="margin:{top_gap} 10px 22px;padding-bottom:14px;border-bottom:1px solid {t["rule"]};">'
                    f'<p style="margin:0 0 10px;">'
                    f'<span style="background:{t["th_bg"]};color:#FFFFFF;font-size:11px;font-weight:700;'
                    f'letter-spacing:1.5px;padding:3px 9px;font-variant-numeric:tabular-nums;">{leaf(num, mode)}</span>'
                    f'<span style="font-size:10px;color:{t["accent"]};font-weight:700;letter-spacing:2.8px;margin-left:10px;">'
                    f'{leaf(eng_tag, mode)}</span></p>'
                    f'<p style="font-size:21px;font-weight:800;color:{t["black"]};margin:0;line-height:1.38;letter-spacing:-0.2px;">'
                    f'{leaf(heading, mode)}</p>'
                    '</section>'
                )
            else:
                blocks.append(
                    f'<section style="margin:{top_gap} 10px 26px;padding-bottom:16px;border-bottom:1px solid {t["rule"]};">'
                    f'<p style="font-size:48px;font-weight:900;color:{t["watermark"]};margin:0;line-height:0.96;letter-spacing:-2.5px;font-variant-numeric:tabular-nums;">'
                    f'{leaf(num, mode)}</p>'
                    f'<p style="font-size:10px;color:{t["muted"]};font-weight:600;letter-spacing:3.2px;margin:6px 0 8px;">'
                    f'{leaf(eng_tag, mode)}</p>'
                    f'<p style="font-size:21px;font-weight:800;color:{t["black"]};margin:0;line-height:1.38;letter-spacing:-0.2px;">'
                    f'{leaf(heading, mode)}</p>'
                    '</section>'
                )
            i += 1
            continue

        if stripped.startswith("### "):
            heading = normalize_zh_punct(stripped[4:].strip())
            blocks.append(
                f'<p style="margin:28px 10px 14px;padding-left:12px;border-left:3px solid {t["accent"]};'
                f'font-size:16px;font-weight:700;line-height:1.45;color:{t["black"]};">{leaf(heading, mode)}</p>'
            )
            i += 1
            continue

        if re.match(r"^-{3,}$", stripped):
            blocks.append(
                '<section style="padding:18px 10px;">'
                f'<section style="height:1px;background:{t["rule"]};margin:0;">{br_leaf(mode)}</section>'
                '</section>'
            )
            i += 1
            continue

        if stripped.startswith(">"):
            q_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            q_txt = " ".join(q_lines)
            q_bg = f'background:{t["subtle_bg"]};padding:14px 16px 14px 18px;' if theme == "graphite-orange" else 'padding:12px 0 12px 20px;'
            blocks.append(
                f'<section style="margin:24px 10px 28px;{q_bg}border-left:2.5px solid {t["accent"]};">'
                f'<p style="margin:0 0 2px;font-family:Georgia,serif;font-size:28px;line-height:0.9;color:{t["watermark"]};font-weight:700;">'
                f'{leaf("“", mode)}</p>'
                f'<p style="margin:0;font-size:16px;font-weight:600;line-height:1.82;color:{t["black"]};letter-spacing:0.2px;">'
                f'{render_inline(q_txt, mode, t)}</p></section>'
            )
            continue

        if re.match(r"^!\[[^\]]*\]\([^)]+\)$", stripped):
            blocks.append(render_inline(stripped, mode, t))
            i += 1
            continue

        if re.match(r"^([-*+]|\d+[.、])\s+", stripped):
            item_txt = re.sub(r"^([-*+]|\d+[.、])\s+", "", stripped)
            blocks.append(
                f'<p style="margin:0 10px 12px;padding-left:14px;font-size:15px;line-height:1.8;color:{t["body"]};text-align:justify;">'
                f'{leaf("· ", mode)}{render_inline(item_txt, mode, t)}</p>'
            )
            i += 1
            continue

        blocks.append(
            f'<p style="margin:0 10px 20px;font-size:15px;line-height:1.8;color:{t["body"]};'
            f'text-align:justify;letter-spacing:0.3px;">{render_inline(stripped, mode, t)}</p>'
        )
        i += 1

    blocks.append(
        '<section style="margin:40px 10px 16px;text-align:center;">'
        '<section style="display:flex;align-items:center;justify-content:center;">'
        f'<span style="height:1px;width:48px;background:{t["rule"]};margin-right:16px;">{br_leaf(mode)}</span>'
        f'<span style="font-size:10px;color:{t["muted"]};letter-spacing:4px;font-weight:500;">{leaf("END", mode)}</span>'
        f'<span style="height:1px;width:48px;background:{t["rule"]};margin-left:16px;">{br_leaf(mode)}</span>'
        '</section></section>'
    )

    inner = (
        f'<section style="background:{t["card_bg"]};color:{t["body"]};max-width:677px;margin:0 auto;'
        f'padding:18px 0 28px;border:{t["card_border"]};'
        'font-family:-apple-system,BlinkMacSystemFont,PingFang SC,Hiragino Sans GB,Microsoft YaHei,sans-serif;'
        'font-size:15px;line-height:1.8;letter-spacing:0.3px;overflow-x:hidden;">\n'
        + "\n".join(blocks)
        + "\n</section>"
    )
    if theme == "graphite-orange":
        root = f'<section style="background:{t["outer_bg"]};padding:14px 8px;">\n{inner}\n</section>'
    else:
        root = inner
    return root, title


def main() -> int:
    ap = argparse.ArgumentParser(description="Markdown → 双主题净室 MIT 公众号 HTML（V6.5）")
    ap.add_argument("input", help="输入 Markdown 草稿路径")
    ap.add_argument("-o", "--output", default="", help="输出纯 <section> HTML 路径")
    ap.add_argument("--mode", choices=["copy", "canvas"], default="copy", help="copy=Mode A(<span leaf>)；canvas=Mode B(纯静态)")
    ap.add_argument("--theme", choices=["mono-rgb", "graphite-orange"], default="mono-rgb", help="mono-rgb=纯黑白灰(默认)；graphite-orange=石墨浅橙长评")
    ap.add_argument("--accent", default="#000000", help="兼容保留参数")
    args = ap.parse_args()

    src = Path(args.input)
    md = src.read_text(encoding="utf-8-sig")
    html_out, title = convert_markdown(md, mode=args.mode, accent_hex=args.accent, theme=args.theme)
    out_path = Path(args.output) if args.output else src.with_suffix(".gzh.html")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    print(f"[md_to_gzh_html V6.5] OK (mode={args.mode}, theme={args.theme}) -> {out_path} | title={title or '(none)'} | bytes={len(html_out.encode('utf-8'))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
