#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate_gzh_html.py — V6.5 微信公众号 HTML 合规校验与双主题色域门禁

用法：
    python scripts/validate_gzh_html.py section.html [--theme mono-rgb|graphite-orange] [--sop-v4] [--rgb-grayscale] [--strict] [--max-mb 5.0]
"""

import argparse
import os
import re
import sys
from html.parser import HTMLParser

FORBIDDEN_RULES = [
    (re.compile(r"<style[\s>]", re.I), "ERROR", "禁止 <style> 标签（公众号编辑器会过滤，须内联）"),
    (re.compile(r"<script[\s>]", re.I), "ERROR", "禁止 <script> 标签"),
    (re.compile(r"</?div[\s>]", re.I), "ERROR", "禁止 <div> 标签（请使用 <section>）"),
    (re.compile(r"<link[\s>]", re.I), "ERROR", "禁止外部 <link> 标签"),
    (re.compile(r"\sclass\s*=", re.I), "ERROR", "禁止 class 属性（请使用内联 style）"),
    (re.compile(r"\sid\s*=", re.I), "ERROR", "禁止 id 属性"),
    (re.compile(r"position\s*:\s*(fixed|absolute|sticky)", re.I), "ERROR", "禁止 position: fixed/absolute/sticky"),
    (re.compile(r"\bfloat\s*:", re.I), "ERROR", "禁止 float"),
    (re.compile(r"@media|@keyframes|@import", re.I), "ERROR", "禁止 @media / @keyframes / @import"),
    (re.compile(r"display\s*:\s*grid", re.I), "ERROR", "禁止 display:grid（请用 flex 或 table）"),
    (re.compile(r"var\s*\(\s*--", re.I), "ERROR", "禁止 CSS 变量 var(--x)"),
    (re.compile(r"url\s*\(\s*['\"]?https?://[^)]*\.(woff2?|ttf|otf|eot)", re.I), "ERROR", "禁止外部字体 URL"),
]

GRADIENT_RE = re.compile(r"background(?:-image)?\s*:[^;]*(?:linear|radial|conic)-gradient\s*\(", re.I)
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
HALF_PUNCT_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf][,;!?]")
ASCII_QUOTE_RE = re.compile(r"[\"']")
CODE_STYLE_RE = re.compile(r"monospace|white-space\s*:\s*pre|courier|consolas|sf mono", re.I)
DARK_BG_RE = re.compile(r"background(?:-color)?\s*:\s*#(?:0[0-9a-f]{5}|000)\b", re.I)
WHITE_BG_RE = re.compile(r"background(?:-color)?\s*:\s*#(?:ffffff|fff|f4f4f5)\b", re.I)
HEX_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
RGB_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", re.I)
SKIP_TAGS = {"head", "title", "style", "script"}

GRAPHITE_ORANGE_ALLOW = {
    "#f4f4f5", "#ffffff", "#fff", "#fafafa", "#e4e4e7", "#d4d4d8",
    "#71717a", "#52525b", "#27272a", "#18181b",
    "#f97316", "#fff7ed", "#c2410c",
}


def _is_grayscale_hex(hx: str) -> bool:
    hx = hx.lower()
    if len(hx) == 3:
        return hx[0] == hx[1] == hx[2]
    if len(hx) == 6:
        return hx[0:2] == hx[2:4] == hx[4:6]
    return False


class WechatHtmlAuditor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.leaf_depth = 0
        self.code_depth = 0
        self.span_leaf_count = 0
        self.unwrapped = []
        self.half_punct = []
        self.gradients = []
        self.non_gray_colors = []
        self.all_colors = []
        self.root_style = ""
        self.has_root = False
        self.underline_count = 0
        self.has_15px = False
        self.has_lh_18 = False
        self.dark_bgs = 0
        self.chapter_count = 0
        self.text_all = []
        self.img_count = 0
        self.gif_count = 0

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        style = ad.get("style", "") or ""
        if not self.has_root and tag not in SKIP_TAGS:
            self.has_root = True
            self.root_style = style
        if tag == "img":
            self.img_count += 1
            src = (ad.get("src", "") or "").lower()
            if ".gif" in src or "image/gif" in src:
                self.gif_count += 1
        if tag not in SKIP_TAGS and not any(t in SKIP_TAGS for t, _, _ in self.stack):
            if GRADIENT_RE.search(style):
                line, col = self.getpos()
                self.gradients.append(f"L{line}:C{col+1}<{tag}>")
            if re.search(
                r"border-bottom\s*:\s*(?:1(?:\.5)?|2)px\s+solid\s+#(?:000000|000|1a1a1a|333333|52525b|f97316)",
                style,
                re.I,
            ):
                if tag == "span":
                    self.underline_count += 1
            if re.search(r"font-size\s*:\s*15px", style, re.I):
                self.has_15px = True
            if re.search(r"line-height\s*:\s*1\.8\b", style, re.I):
                self.has_lh_18 = True
            if DARK_BG_RE.search(style) and not CODE_STYLE_RE.search(style):
                self.dark_bgs += 1
            if tag == "p" and re.search(r"font-size\s*:\s*(?:44|48)px", style, re.I):
                self.chapter_count += 1
            if tag == "span" and re.search(r"letter-spacing\s*:\s*1\.5px;padding:2px 8px", style, re.I):
                self.chapter_count += 1
            for hm in HEX_RE.finditer(style):
                hx = hm.group(1)
                low = f"#{hx.lower()}"
                self.all_colors.append(low)
                if not _is_grayscale_hex(hx):
                    self.non_gray_colors.append(low)
            for rm in RGB_RE.finditer(style):
                r, g, b = rm.group(1), rm.group(2), rm.group(3)
                if not (r == g == b):
                    self.non_gray_colors.append(f"rgb({r},{g},{b})")

        is_leaf = tag == "span" and "leaf" in ad
        is_code = bool(CODE_STYLE_RE.search(style)) or tag in {"code", "pre"}
        if is_leaf:
            self.span_leaf_count += 1
            self.leaf_depth += 1
        if is_code:
            self.code_depth += 1
        self.stack.append((tag, is_leaf, is_code))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for _, was_leaf, was_code in self.stack[i:]:
                    if was_leaf:
                        self.leaf_depth -= 1
                    if was_code:
                        self.code_depth -= 1
                del self.stack[i:]
                break

    def handle_data(self, data):
        if any(t in SKIP_TAGS for t, _, _ in self.stack):
            return
        text = data.strip()
        if not text:
            return
        self.text_all.append(text)
        if not CJK_RE.search(text):
            return
        if self.leaf_depth == 0:
            parent = self.stack[-1][0] if self.stack else "(root)"
            self.unwrapped.append(f"「{text[:22]}」(<{parent}>)")
        if self.code_depth == 0 and (HALF_PUNCT_RE.search(text) or ASCII_QUOTE_RE.search(text)):
            self.half_punct.append(f"「{text[:22]}」")


def validate_html(
    html: str,
    sop_v4: bool = False,
    rgb_grayscale: bool = False,
    max_mb: float = 5.0,
    theme: str = "mono-rgb",
) -> tuple:
    errors, warnings = [], []
    size_mb = len(html.encode("utf-8")) / (1024 * 1024)
    if size_mb > max_mb:
        errors.append(f"HTML 体积超限：{size_mb:.2f} MB > {max_mb:.2f} MB")

    for rx, level, msg in FORBIDDEN_RULES:
        hits = len(rx.findall(html))
        if hits:
            (errors if level == "ERROR" else warnings).append(f"{msg}（命中 {hits} 处）")

    auditor = WechatHtmlAuditor()
    try:
        auditor.feed(html)
    except Exception as exc:
        warnings.append(f"HTML 解析警告：{exc}")

    if auditor.gradients:
        warnings.append(f"检测到 {len(auditor.gradients)} 处渐变背景：{', '.join(auditor.gradients[:5])}")

    has_cjk = bool(CJK_RE.search(html))
    if has_cjk and auditor.span_leaf_count == 0:
        errors.append("全文无 <span leaf=\"\"> 包裹，粘贴进公众号后样式会大面积丢失")
    elif auditor.unwrapped:
        warnings.append(f"{len(auditor.unwrapped)} 处中文文本未被 <span leaf=\"\"> 包裹：{'; '.join(auditor.unwrapped[:5])}")

    if auditor.half_punct:
        warnings.append(f"{len(auditor.half_punct)} 处正文疑似半角标点/英文引号：{'; '.join(auditor.half_punct[:5])}")

    if sop_v4 or rgb_grayscale:
        if not WHITE_BG_RE.search(auditor.root_style):
            warnings.append("根容器未显式声明浅白底 background:#FFFFFF 或 #F4F4F5")
        if auditor.dark_bgs > 0:
            warnings.append(f"检测到 {auditor.dark_bgs} 处非代码区纯黑背景")
        if not auditor.has_15px or not auditor.has_lh_18:
            warnings.append("未检测到标准正文样式 font-size:15px 与 line-height:1.8")
        if auditor.underline_count == 0:
            warnings.append("未检测到重点细下划线强调")
        joined = " ".join(auditor.text_all)
        if not re.search(r"\bEND\b\s*$", joined):
            warnings.append("文末未检测到 END 收尾标记")
        if re.search(r"预计阅读|阅读需要\s*\d+\s*分钟", joined):
            warnings.append("命中顶部阅读提示条禁区")
        if re.search(r"免责声明|仅供参考不构成投资", joined):
            warnings.append("命中冗余文末免责小字")
        if re.search(r"background(?:-color)?\s*:\s*#(?:f6f5f1|f5f5f7|ce556c)\b", html, re.I):
            errors.append("SOP v3 强制纯白底 #FFFFFF：检测到已淘汰底色（#F6F5F1 / #F5F5F7 / #CE556C）")
        if re.search(r"x\.com|twitter\.com", joined, re.I) and auditor.img_count == 0 and "待补真实素材" not in joined:
            warnings.append("正文提及 X/Twitter 但未检测到 <img> 且无待补真实素材槽位")

    if theme == "graphite-orange":
        bad_colors = sorted(set(c for c in auditor.all_colors if c not in GRAPHITE_ORANGE_ALLOW))
        if bad_colors:
            errors.append(f"超出 graphite-orange 主题允许色板：{', '.join(bad_colors[:10])}")
    elif rgb_grayscale:
        if auditor.non_gray_colors:
            uniq = sorted(set(auditor.non_gray_colors))
            errors.append(f"违反纯黑白灰铁律（R=G=B），发现彩色/偏色值：{', '.join(uniq[:10])}")
        if auditor.chapter_count > 4:
            warnings.append(f"大标题数量 {auditor.chapter_count} > 4（建议 ≤ 3–4 个大标题）")
        if auditor.underline_count > 0 and not (6 <= auditor.underline_count <= 8):
            warnings.append(f"纯黑细下划线数量 {auditor.underline_count}（建议 6–8 处）")

    stats = {
        "size_mb": round(size_mb, 3),
        "span_leaf_count": auditor.span_leaf_count,
        "img_count": auditor.img_count,
        "gif_count": auditor.gif_count,
        "underline_count": auditor.underline_count,
        "chapter_count": auditor.chapter_count,
        "non_gray_colors": len(auditor.non_gray_colors),
    }
    return errors, warnings, stats


def main() -> None:
    ap = argparse.ArgumentParser(description="微信公众号 HTML 合规校验与双主题色域门禁（V6.5）")
    ap.add_argument("file", nargs="?", help="纯 <section> HTML 文件路径")
    ap.add_argument("--stdin", action="store_true", help="从 stdin 读取")
    ap.add_argument("--theme", choices=["mono-rgb", "graphite-orange"], default="mono-rgb", help="排版主题色域")
    ap.add_argument("--sop-v4", action="store_true", help="启用纯白底极简 SOP 附加检查")
    ap.add_argument("--rgb-grayscale", action="store_true", help="强制校验 mono-rgb 主题 100%% 纯黑白灰 R=G=B")
    ap.add_argument("--strict", action="store_true", help="严格模式：存在 WARNING 也返回退出码 1")
    ap.add_argument("--max-mb", type=float, default=5.0, help="体积上限 MB（默认 5.0）")
    args = ap.parse_args()

    if args.stdin or not args.file:
        html = sys.stdin.read()
        name = "<stdin>"
    else:
        if not os.path.isfile(args.file):
            print(f"ERROR: 找不到文件 {args.file}")
            sys.exit(1)
        with open(args.file, encoding="utf-8", errors="replace") as f:
            html = f.read()
        name = args.file

    errors, warnings, stats = validate_html(
        html,
        sop_v4=args.sop_v4,
        rgb_grayscale=args.rgb_grayscale,
        max_mb=args.max_mb,
        theme=args.theme,
    )
    print(f"[validate_gzh_html V6.5] {name} (theme={args.theme})")
    print(
        f"  体积: {stats['size_mb']} MB ｜ span[leaf]: {stats['span_leaf_count']} ｜ "
        f"图/GIF: {stats['img_count']}/{stats['gif_count']} ｜ 章节: {stats['chapter_count']} ｜ "
        f"下划线: {stats['underline_count']} ｜ 偏色数: {stats['non_gray_colors']}"
    )
    print(f"  结果: ERROR={len(errors)} ｜ WARNING={len(warnings)}")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")

    failed = bool(errors) or (args.strict and bool(warnings))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
