#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""score_viral_hooks.py — 爆款标题、封面差异化与前 4 段钩子启发式打分排名器（零依赖）

从 5 个真实高留存维度评分（0–100，显式为本地规则启发式，不承诺平台流量）：
1. 数字反差锚点（25 分）：是否含具体数字/金额/倍数/耗时
2. 具体场景与动作（20 分）：是否出现时间、产品全称、实测/连夜/点开等具象词
3. 痛感/情绪反应（20 分）：是否带直白体感词（打脸/清醒/傻了/踩坑/白花/省下/省掉）
4. 反常识转折钩（20 分）：是否制造预期差（竟然/原来/用不着/只留/却/除了/不过呢）
5. 克制与零禁词（15 分）：40–55 字最佳，禁用营销号词与工程黑话；若传 --cover 核查不复读
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List

NUM_RE = re.compile(r"\d+(?:\.\d+)?(?:\s*(?:万|亿|%|倍|元|块|秒|分钟|小时|天|个|步|成|张|倍|次))?")
SCENE_WORDS = ("实测", "连夜", "昨晚", "凌晨", "半夜", "周末", "账单", "点开", "跑完", "对比", "横评", "拆解", "复盘", "删掉", "核对")
EMOTION_WORDS = ("打脸", "清醒", "傻了", "崩溃", "踩坑", "白花", "冤枉钱", "省下", "省掉", "少走", "多花", "刺痛", "后悔", "真香", "值不值")
TWIST_WORDS = ("原来", "竟然", "居然", "用不着", "只留", "却", "反差", "反人性", "除了", "不过呢", "真相", "根本", "别再", "没想到")
BANNED_MKT = ("封神", "炸翻全网", "看呆", "连夜抄", "骂醒", "一文读懂", "深度解析", "浅析", "赋能", "全面超越")
BANNED_JARGON = ("PR", "AGENTS.md", "/no-prose", "Harness")


def _bigrams(s: str) -> set:
    c = re.sub(r"\s+|[^\u4e00-\u9fffA-Za-z0-9]", "", s)
    return {c[i : i + 2] for i in range(max(0, len(c) - 1))} if len(c) >= 2 else set()


def score_title(title: str, cover: str = "") -> Dict:
    t = title.strip()
    vlen = len(re.sub(r"\s+", "", t))
    notes: List[str] = []

    # 1. Numeric anchor (25)
    nums = NUM_RE.findall(t)
    s_num = 25 if len(nums) >= 2 else (16 if len(nums) == 1 else 0)
    if s_num == 0:
        notes.append("缺具体数字锚点（金额/倍数/耗时/人数）")

    # 2. Scene / action (20)
    sc_hits = [w for w in SCENE_WORDS if w in t]
    s_scene = min(20, len(sc_hits) * 10)
    if not sc_hits:
        notes.append("缺动作/时间锚点（如「昨晚/实测/连夜/点开」）")

    # 3. Emotion / sensation (20)
    em_hits = [w for w in EMOTION_WORDS if w in t]
    s_emo = min(20, len(em_hits) * 10)
    if not em_hits:
        notes.append("缺体感或结果词（如「打脸/白花/省下/踩坑」）")

    # 4. Contrarian twist (20)
    tw_hits = [w for w in TWIST_WORDS if w in t]
    s_twist = min(20, len(tw_hits) * 10)
    if not tw_hits:
        notes.append("缺预期差转折（如「原来/用不着/只留/根本」）")

    # 5. Discipline & length (15)
    bad_hits = [w for w in BANNED_MKT if w in t] + [w for w in BANNED_JARGON if w in t]
    if bad_hits:
        s_clean = 0
        notes.append("命中禁词/工程黑话：" + "、".join(bad_hits))
    elif 38 <= vlen <= 55:
        s_clean = 15
    elif 22 <= vlen <= 60:
        s_clean = 10
        notes.append(f"字数 {vlen}，略偏离 40–55 黄金区间")
    else:
        s_clean = 4
        notes.append(f"字数 {vlen}，过短或过长")

    # Cover duplication check (penalty if cover repeats >70% bigrams of title)
    cover_overlap = 0.0
    if cover.strip():
        bg_c, bg_t = _bigrams(cover), _bigrams(t)
        if bg_c:
            cover_overlap = round(len(bg_c & bg_t) / len(bg_c), 2)
            if cover_overlap >= 0.75:
                s_clean = max(0, s_clean - 5)
                notes.append(f"封面与标题重复度 {int(cover_overlap*100)}%，建议说出另一半悬念")

    total = s_num + s_scene + s_emo + s_twist + s_clean
    grade = "S" if total >= 85 else ("A" if total >= 70 else ("B" if total >= 55 else "C"))
    return {
        "title": t,
        "length": vlen,
        "score": total,
        "grade": grade,
        "breakdown": {
            "numeric": s_num,
            "scene": s_scene,
            "emotion": s_emo,
            "twist": s_twist,
            "clean": s_clean,
        },
        "cover_overlap": cover_overlap,
        "banned_hits": bad_hits,
        "notes": notes,
    }


def rank_titles(titles: List[str], cover: str = "") -> List[Dict]:
    return sorted((score_title(t, cover=cover) for t in titles if t.strip()), key=lambda x: -x["score"])


def main() -> int:
    ap = argparse.ArgumentParser(description="对候选公众号标题进行 5 维爆款启发式打分与排序")
    ap.add_argument("--title", action="append", default=[], help="候选标题（可多次传入）")
    ap.add_argument("--file", default="", help="每行一个候选标题的文本文件")
    ap.add_argument("--cover", default="", help="封面大字（检查是否和标题复读）")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    pool = list(args.title)
    if args.file:
        pool.extend(ln.strip() for ln in Path(args.file).read_text(encoding="utf-8-sig").splitlines() if ln.strip() and not ln.strip().startswith("#"))
    if not pool:
        raise SystemExit("ERROR: 请至少传入一个 --title 或 --file")

    ranked = rank_titles(pool, cover=args.cover)
    if args.json:
        print(json.dumps({"ranked": ranked}, ensure_ascii=False, indent=2))
    else:
        print("[score_viral_hooks] 候选标题排行（本地规则启发式，满分 100）：")
        for idx, r in enumerate(ranked, start=1):
            print(f"  #{idx} [{r['grade']} · {r['score']:3d}分 · {r['length']:2d}字] {r['title']}")
            if r["notes"]:
                print(f"      改进：{'; '.join(r['notes'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
