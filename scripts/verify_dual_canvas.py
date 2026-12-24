#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_dual_canvas.py — HTML 预览页与纯静态 Canvas 卡片双模式体检脚本（V4.2）

功能：
1. 静态扫描：检查禁用标签/CSS（canvas 模式禁 <script>/<button>/<details>/<span leaf="">/opacity:0/display:none/100vh/@container/overflow:clip）。
2. 逐 URI 体检：校验 data:image/*;base64,... 可严格解码、MIME 与真实魔数一致、无空 src；检查体积 <= 5 MB。
3. 可选 Playwright 双检：JS=False & JS=True，1280×800（桌面）+ 390×844（手机），校验 broken===0、overflow<=0、console errors===0。

用法：
    python scripts/verify_dual_canvas.py preview.html --mode canvas [--max-mb 5.0]
    python scripts/verify_dual_canvas.py preview.html --mode copy [--skip-browser]
"""

import argparse
import base64
import binascii
import os
import re
import sys

IMG_SRC_RE = re.compile(r'<img[^>]+src=["\']([^"\']*)["\']', re.I)
CANVAS_FORBIDDEN = [
    (re.compile(r"<script[\s>]", re.I), "Canvas 模式禁止 <script>"),
    (re.compile(r"<button[\s>]", re.I), "Canvas 模式禁止 <button>"),
    (re.compile(r"<details[\s>]", re.I), "Canvas 模式禁止 <details>"),
    (re.compile(r"<span\s+leaf=", re.I), "Canvas 模式禁止 <span leaf=\"\">"),
    (re.compile(r"display\s*:\s*none", re.I), "Canvas 模式禁止 display:none"),
    (re.compile(r"opacity\s*:\s*0(?:\s*;|\s*\"|\s*')", re.I), "Canvas 模式禁止 opacity:0"),
    (re.compile(r"visibility\s*:\s*hidden", re.I), "Canvas 模式禁止 visibility:hidden"),
    (re.compile(r"@container", re.I), "Canvas 模式禁止 @container"),
    (re.compile(r"\b100vh\b", re.I), "Canvas 模式禁止 100vh"),
    (re.compile(r"overflow\s*:\s*clip", re.I), "Canvas 模式禁止 overflow:clip"),
]


def detect_magic(raw: bytes) -> str:
    if raw.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if raw.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "image/webp"
    if raw.lstrip().startswith((b"<svg", b"<?xml")):
        return "image/svg+xml"
    return "unknown"


def check_static(html: str, mode: str, max_mb: float) -> tuple:
    errors, warnings = [], []
    size_mb = len(html.encode("utf-8")) / (1024 * 1024)
    if size_mb > max_mb:
        errors.append(f"总体积超标：{size_mb:.2f} MB > {max_mb:.2f} MB")
    if not re.search(r"<meta[^>]+charset=", html, re.I):
        errors.append("缺少 <meta charset=\"utf-8\">（手机端必乱码）")
    if not re.search(r"<meta[^>]+viewport", html, re.I):
        warnings.append("建议补充 <meta name=\"viewport\" ...>")

    if mode == "canvas":
        for rx, msg in CANVAS_FORBIDDEN:
            hits = len(rx.findall(html))
            if hits:
                errors.append(f"{msg}（命中 {hits} 处）")

    srcs = IMG_SRC_RE.findall(html)
    seen = set()
    b64_ok = 0
    for idx, src in enumerate(srcs, 1):
        if not src.strip():
            errors.append(f"第 {idx} 张图片 src 为空")
            continue
        if src.startswith("data:"):
            m = re.match(r"^data:([^;,]+);base64,(.*)$", src, re.S)
            if not m:
                errors.append(f"第 {idx} 张图片 data URI 格式异常")
                continue
            mime, b64 = m.group(1).lower(), m.group(2)
            try:
                raw = base64.b64decode(b64, validate=True)
            except (binascii.Error, ValueError):
                errors.append(f"第 {idx} 张图片 Base64 严格解码失败")
                continue
            real_mime = detect_magic(raw)
            if real_mime != "unknown" and real_mime != mime:
                errors.append(f"第 {idx} 张图片 MIME 不一致：声明 {mime}，实际 {real_mime}")
            if src in seen:
                warnings.append(f"第 {idx} 张图片 URI 重复（建议按画面族去重）")
            seen.add(src)
            b64_ok += 1
        else:
            if mode == "canvas":
                errors.append(f"Canvas 模式禁止外链/本地图片：{src[:60]}")
            elif not src.startswith(("http://", "https://")):
                warnings.append(f"第 {idx} 张图片使用非 HTTP 路径：{src[:60]}")

    return errors, warnings, {"size_mb": round(size_mb, 3), "img_total": len(srcs), "b64_ok": b64_ok}


def check_browser(path: str, mode: str) -> list:
    errs = []
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["[INFO] 未安装 Playwright，跳过无头浏览器双检"]

    url = "file:///" + os.path.abspath(path).replace("\\", "/")
    viewports = [(1280, 800, "desktop"), (390, 844, "mobile")]
    js_modes = (False, True) if mode == "canvas" else (True,)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for js_enabled in js_modes:
            for w, h, label in viewports:
                ctx = browser.new_context(viewport={"width": w, "height": h}, java_script_enabled=js_enabled)
                page = ctx.new_page()
                console_errs = []
                page.on("pageerror", lambda e: console_errs.append(str(e)))
                page.on("console", lambda m: console_errs.append(m.text) if m.type == "error" else None)
                page.goto(url, wait_until="load")
                page.wait_for_timeout(350)
                broken = page.evaluate("""() => Array.from(document.querySelectorAll('img')).filter(i => !i.complete || i.naturalWidth === 0).length""")
                overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
                chars = page.evaluate("() => document.body.innerText.trim().length")
                if broken > 0:
                    errs.append(f"{label} js={js_enabled}: broken images = {broken}")
                if overflow > 0:
                    errs.append(f"{label} js={js_enabled}: horizontal overflow = {overflow}px")
                if chars < 50:
                    errs.append(f"{label} js={js_enabled}: suspicious blank screen (chars={chars})")
                if console_errs:
                    errs.append(f"{label} js={js_enabled}: console errors = {console_errs}")
                print(f"  [Browser] {label} js={js_enabled} | broken={broken} overflow={overflow}px chars={chars}")
                ctx.close()
        browser.close()
    return errs


def main() -> None:
    ap = argparse.ArgumentParser(description="HTML 预览页与纯静态 Canvas 卡片双模式体检")
    ap.add_argument("file", help="HTML 文件路径")
    ap.add_argument("--mode", choices=["canvas", "copy"], default="copy", help="canvas=纯静态卡片 / copy=一键复制预览页")
    ap.add_argument("--max-mb", type=float, default=5.0, help="总体积上限 MB（默认 5.0）")
    ap.add_argument("--skip-browser", action="store_true", help="跳过 Playwright 双检")
    args = ap.parse_args()

    if not os.path.isfile(args.file):
        print(f"ERROR: 找不到文件 {args.file}")
        sys.exit(1)

    html = open(args.file, encoding="utf-8", errors="replace").read()
    errors, warnings, stats = check_static(html, args.mode, args.max_mb)
    print(f"[verify_dual_canvas] {args.file} (mode={args.mode})")
    print(f"  体积: {stats['size_mb']} MB ｜ 图片总数: {stats['img_total']} ｜ Base64 校验通过: {stats['b64_ok']}")

    if not args.skip_browser:
        b_errs = check_browser(args.file, args.mode)
        for item in b_errs:
            if item.startswith("[INFO]"):
                print(" ", item)
            else:
                errors.append(item)

    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")
    print(f"  结果: ERROR={len(errors)} ｜ WARNING={len(warnings)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
