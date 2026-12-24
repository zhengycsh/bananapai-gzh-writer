#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
wrap_preview.py — 将已通过校验的纯 <section> HTML 包装为唯一「一键复制预览页」HTML

用法：
    python scripts/wrap_preview.py section.html --title "主标题" --alt-title "备选标题" [--output preview.html] [--max-mb 5.0]

说明：
- 按钮、样式与 JS 仅存在于预览外壳中，绝不进入 #gzh-content，复制到公众号的仍是干净正文。
- 主标题、备选标题与元数据写入 HTML 文件顶部 <!-- ... --> 注释。
- 输出总大小超过 --max-mb（默认 5.0 MB）时返回退出码 1。
"""

import argparse
import datetime
import os
import sys


def main() -> None:
    ap = argparse.ArgumentParser(description="生成唯一纯白底一键复制公众号预览页 HTML")
    ap.add_argument("src", help="已校验的纯 <section> HTML 文件路径")
    ap.add_argument("--title", default="", help="主标题（写入顶部注释与 <title>）")
    ap.add_argument("--alt-title", action="append", default=[], help="备选标题（可多次传入）")
    ap.add_argument("--output", "-o", default="", help="输出预览页路径（默认 <src>_预览.html）")
    ap.add_argument("--max-mb", type=float, default=5.0, help="总大小上限 MB（默认 5.0）")
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        print(f"ERROR: 找不到文件 {args.src}")
        sys.exit(1)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    tpl_path = os.path.join(script_dir, "..", "assets", "preview-template.html")
    if not os.path.isfile(tpl_path):
        print(f"ERROR: 找不到模板文件 {tpl_path}")
        sys.exit(1)

    with open(args.src, encoding="utf-8") as f:
        content = f.read().strip()
    with open(tpl_path, encoding="utf-8") as f:
        tpl = f.read()

    main_title = args.title.strip() or os.path.splitext(os.path.basename(args.src))[0]
    alt_lines = "\n".join(f"备选标题{i+1}: {t.strip()}" for i, t in enumerate(args.alt_title) if t.strip())
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    meta_comment = (
        "<!--\n"
        f"主标题: {main_title}\n"
        f"{alt_lines + chr(10) if alt_lines else ''}"
        "is_canvas: true\n"
        f"生成时间: {ts}\n"
        "-->\n"
    )

    out_html = meta_comment + tpl.replace("{{TITLE}}", main_title).replace("<!--GZH_CONTENT-->", content)
    out_path = args.output or (os.path.splitext(args.src)[0] + "_预览.html")
    out_bytes = out_html.encode("utf-8")
    size_mb = len(out_bytes) / (1024 * 1024)

    with open(out_path, "wb") as f:
        f.write(out_bytes)

    print(f"[wrap_preview] 已生成唯一预览页: {out_path}")
    print(f"  主标题: {main_title}")
    print(f"  总体积: {size_mb:.2f} MB（上限 {args.max_mb:.2f} MB）")
    if size_mb > args.max_mb:
        print(f"  [ERROR] 体积超过 {args.max_mb:.2f} MB，请压缩图片/GIF 或改用官方 HTTP 200 外链")
        sys.exit(1)
    print("  操作提示: 浏览器打开后点右上角「复制到公众号」，再粘进微信公众号编辑器 Ctrl/⌘+V。")


if __name__ == "__main__":
    main()
