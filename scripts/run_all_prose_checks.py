#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_all_prose_checks.py — 双引擎联合审稿：本仓 zhuque_heuristic_check + 上游 human-writing/scripts/check_prose.py"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZHUQUE = ROOT / "scripts" / "zhuque_heuristic_check.py"
UPSTREAM_PROSE = ROOT / "upstream" / "human-writing" / "scripts" / "check_prose.py"


def main() -> int:
    ap = argparse.ArgumentParser(description="联合运行 zhuque_heuristic_check 与上游 MIT human-writing/check_prose.py")
    ap.add_argument("draft", help="待审 Markdown 文稿路径")
    ap.add_argument("--title", default="", help="主标题")
    ap.add_argument("--tutorial", action="store_true", help="零基础教程档（1600–2400 汉字）")
    ap.add_argument("--min-chars", type=int, default=0, help="最少可见中文字符（默认：观点/评测 900，教程 1600）")
    ap.add_argument("--max-chars", type=int, default=0, help="最多可见中文字符（默认：观点/评测 1500 硬上限，教程 2400；-1 不限）")
    args = ap.parse_args()

    min_c = args.min_chars if args.min_chars > 0 else (1600 if args.tutorial else 900)
    if args.max_chars == -1:
        max_c = 0
    elif args.max_chars > 0:
        max_c = args.max_chars
    else:
        max_c = 2400 if args.tutorial else 1500

    print("=== [1/2] zhuque_heuristic_check (本仓 SOP v3 门禁) ===")
    cmd1 = [sys.executable, str(ZHUQUE), args.draft, "--min-chars", str(min_c), "--max-chars", str(max_c)]
    if args.title:
        cmd1.extend(["--title", args.title])
    if args.tutorial:
        cmd1.append("--tutorial")
    r1 = subprocess.run(cmd1)

    print("\n=== [2/2] upstream/human-writing/scripts/check_prose.py (MIT · KKKKhazix) ===")
    if UPSTREAM_PROSE.is_file():
        r2 = subprocess.run([sys.executable, str(UPSTREAM_PROSE), args.draft])
        rc2 = r2.returncode
    else:
        print("  [SKIP] 未找到上游 check_prose.py")
        rc2 = 0

    return 0 if (r1.returncode == 0 and rc2 == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
