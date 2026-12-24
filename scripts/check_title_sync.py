#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_title_sync.py — 标题 / 封面大字 / 正文 三方数字与产品全称对账检查（零依赖）"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Set

NUM_TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)?(?:\s*(?:万|亿|%|倍|元|块|秒|分钟|小时|天|个|步|成|张|帧|MB|GB|fps|px))?", re.I)


def extract_numbers(text: str) -> Set[str]:
    clean = text.replace(",", "")
    out: Set[str] = set()
    for m in NUM_TOKEN_RE.finditer(clean):
        tok = re.sub(r"\s+", "", m.group(0))
        num_only = re.match(r"\d+(?:\.\d+)?", tok)
        if num_only:
            out.add(num_only.group(0))
    return out


def check_sync(
    title: str,
    cover: str,
    body: str,
    product_names: List[str] | None = None,
) -> Dict:
    errors: List[str] = []
    warnings: List[str] = []

    t_nums = extract_numbers(title)
    c_nums = extract_numbers(cover) if cover else set()
    b_nums = extract_numbers(body)

    # Every number in title should appear in body
    missing_in_body = sorted(t_nums - b_nums)
    if missing_in_body:
        errors.append(f"标题中的数字未在正文出现，疑似未对账：{', '.join(missing_in_body)}")

    # Every number in cover should appear in title or body (and flag mismatch if cover contradicts title)
    if cover:
        missing_cover_in_body = sorted(c_nums - b_nums)
        if missing_cover_in_body:
            errors.append(f"封面中的数字未在正文出现：{', '.join(missing_cover_in_body)}")
        if t_nums and c_nums and not (t_nums & c_nums):
            warnings.append(f"封面数字（{', '.join(sorted(c_nums))}）与标题数字（{', '.join(sorted(t_nums))}）无交集，请人工确认口径一致")

    # Product full name check
    for name in product_names or []:
        n = name.strip()
        if not n:
            continue
        if n.lower() not in title.lower():
            errors.append(f"主标题缺少产品全称/版本：「{n}」")
        if body.lower().count(n.lower()) < 1:
            errors.append(f"正文缺少产品全称/版本：「{n}」")

    vlen = len(re.sub(r"\s+", "", title))
    if not (40 <= vlen <= 55):
        warnings.append(f"主标题可见长度 {vlen} 字，不在 40–55 建议区间")

    return {
        "passed": len(errors) == 0,
        "title_length": vlen,
        "title_numbers": sorted(t_nums),
        "cover_numbers": sorted(c_nums),
        "body_numbers_count": len(b_nums),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="主标题 / 封面大字 / 正文 数字与产品全称三方对账")
    ap.add_argument("--title", required=True, help="主标题")
    ap.add_argument("--cover", default="", help="封面大字（可选）")
    ap.add_argument("--body", required=True, help="正文 Markdown 文件路径")
    ap.add_argument("--product", action="append", default=[], help="必须出现的完整产品名/版本（可重复传入）")
    ap.add_argument("--json", action="store_true", help="输出 JSON 报告")
    args = ap.parse_args()

    body = Path(args.body).read_text(encoding="utf-8-sig")
    res = check_sync(args.title, args.cover, body, product_names=args.product)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res["passed"] else "FAIL"
        print(f"[check_title_sync] {status} | title_len={res['title_length']} | title_nums={res['title_numbers']} | cover_nums={res['cover_numbers']}")
        for e in res["errors"]:
            print(f"  [ERROR] {e}")
        for w in res["warnings"]:
            print(f"  [WARN]  {w}")
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
