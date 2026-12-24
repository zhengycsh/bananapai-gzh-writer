#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
zhuque_heuristic_check.py — 公众号 V4.0 字数门禁 + 禁词扫描 + 朱雀启发式去 AI 味自检（零依赖）

说明：
- 本脚本是公开统计维度的本地启发式近似检查，并非腾讯朱雀官方模型，仅用于发稿前自查。
- 评分前自动剥离 Markdown 图片行、HTML 标签与代码块。

用法：
    python scripts/zhuque_heuristic_check.py draft.md [--title "主标题"] [--min-chars 2500] [--max-score 10] [--json]
    cat draft.md | python scripts/zhuque_heuristic_check.py - [--json]

退出码：0 = 全部门禁通过；1 = 任一硬门禁未通过（评分超标 / 字数不足 / 命中禁词）。
"""

import argparse
import json
import re
import sys
from collections import Counter

CJK_CHAR = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
NON_CJK = re.compile(r"[^\u4e00-\u9fff\u3400-\u4dbf]")
SENT_SPLIT = re.compile(r"[。！？!?；;\n]+")

HARD_AI_CONNECTORS = [
    "值得注意的是", "综上所述", "不仅如此", "总而言之", "此外", "换言之",
    "毫无疑问", "显而易见", "干货满满", "建议收藏",
]

SOFT_AI_WORDS = [
    "然而", "因此", "与此同时", "事实上", "毫无疑问", "本质上", "归根结底",
    "在这个过程中", "在此基础上", "至关重要", "不可或缺", "深远影响", "标志着",
    "充分体现了", "举足轻重", "里程碑", "未来可期", "前景广阔", "行业报告显示",
    "专家认为", "研究表明", "业内人士认为", "由此可见", "换句话说",
    "简单来说", "重塑", "深耕", "洞察", "剖析", "解构", "聚焦", "驱动", "助力",
    "践行", "赋能", "闭环", "抓手", "打造", "构建",
]

SOP_REPORT_WORDS = [
    "第一步", "第二步", "第三步", "核心方法论", "复盘总结",
    "闭环", "抓手", "赋能", "维度", "颗粒度", "心智", "链路", "对齐", "拉通",
    "系统化沉淀", "真实家底",
]

BANNED_OPENERS = [
    "随着 AI 发展", "随着AI发展", "随着AI的发展", "随着 AI 技术的飞速发展", "随着人工智能的发展",
    "今天给大家分享", "今天给大家带来一款", "兄弟们", "家人们", "众所周知",
    "如图所示", "下面这张图",
]

TITLE_BANNED_MARKETING = [
    "封神", "炸翻全网", "看呆", "连夜抄", "骂醒",
    "一文读懂", "深度解析", "浅析", "赋能", "全面超越",
]

TITLE_BANNED_JARGON = [
    "PR", "代码", "AGENTS.md", "/no-prose", "Harness",
]

PROMPT_COLON_HINTS = [
    "核心是", "关键在于", "原因在于", "原因如下",
    "结论是", "本质上", "换句话说", "一句话总结", "答案是",
]


def strip_non_prose(text: str) -> str:
    """剥离代码块、HTML 标签、Markdown 图片行与 URL，仅保留正文可见文本。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`\n]+`", "", text)
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    text = re.sub(r"<style[\s\S]*?</style>", "", text, flags=re.I)
    text = re.sub(r"<script[\s\S]*?</script>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    lines = []
    for line in text.split("\n"):
        if re.match(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$", line):
            continue
        line = re.sub(r"https?://\S+", "", line)
        line = re.sub(r"^\s*#{1,6}\s+", "", line)
        lines.append(line)
    return "\n".join(lines)


def cjk_len(s: str) -> int:
    return len(CJK_CHAR.findall(s))


def variance(values: list) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    return sum((x - mean) ** 2 for x in values) / len(values)


def repeated_ngrams(cjk_text: str, n: int) -> int:
    if len(cjk_text) < n * 2:
        return 0
    counts = Counter(cjk_text[i:i + n] for i in range(len(cjk_text) - n + 1))
    return sum(1 for v in counts.values() if v >= 2)


def find_hits(text: str, words: list, case_insensitive: bool = False) -> list:
    hits = []
    target = text.lower() if case_insensitive else text
    for w in words:
        needle = w.lower() if case_insensitive else w
        if needle.isascii() and needle.isalpha():
            cnt = len(re.findall(rf"\b{re.escape(needle)}\b", target))
        else:
            cnt = target.count(needle)
        if cnt > 0:
            hits.append({"word": w, "count": cnt})
    return hits


def check_title(title: str) -> dict:
    if not title:
        return {"provided": False, "marketing_hits": [], "jargon_hits": [], "ok": True}
    mkt = find_hits(title, TITLE_BANNED_MARKETING)
    jargon = find_hits(title, TITLE_BANNED_JARGON)
    return {
        "provided": True,
        "title": title,
        "marketing_hits": mkt,
        "jargon_hits": jargon,
        "ok": not mkt and not jargon,
    }


def evaluate(raw_text: str, title: str = "", min_chars: int = 2500, max_score: int = 10) -> dict:
    prose = strip_non_prose(raw_text)
    total_cjk = cjk_len(prose)
    paras = [p.strip() for p in prose.split("\n") if cjk_len(p) > 0]
    sents = [s.strip() for s in SENT_SPLIT.split(prose) if cjk_len(s) >= 2]
    sent_lens = [cjk_len(s) for s in sents]
    para_lens = [cjk_len(p) for p in paras]

    # 1. 突发性 Burstiness（句长方差越低越像 AI）
    var = variance(sent_lens)
    if len(sent_lens) < 3:
        burst_score = 0
    elif var >= 60:
        burst_score = 0
    elif var <= 12:
        burst_score = 35
    else:
        burst_score = round((60 - var) / (60 - 12) * 30)

    # 2. 重复模式（长重复串）
    cjk_only = NON_CJK.sub("", prose)
    rep12 = repeated_ngrams(cjk_only, 12)
    rep8 = repeated_ngrams(cjk_only, 8)
    repeat_score = min(25, rep12 * 10 + max(0, rep8 - rep12) * 2)

    # 3. 词汇分布（硬禁 AI 连接词 + 软 AI 偏好词）
    hard_ai_hits = find_hits(prose, HARD_AI_CONNECTORS)
    soft_ai_hits = find_hits(prose, SOFT_AI_WORDS)
    soft_total = sum(h["count"] for h in soft_ai_hits)
    soft_density = (soft_total / total_cjk * 1000) if total_cjk else 0.0
    vocab_score = min(35, sum(h["count"] for h in hard_ai_hits) * 12 + int(soft_density * 3))

    # 4. 标点痕迹（提示语冒号 / 过多破折号 / 英文直引号）
    emdash_cnt = prose.count("——")
    emdash_density = (emdash_cnt / total_cjk * 1000) if total_cjk else 0.0
    prompt_colon_cnt = 0
    for hint in PROMPT_COLON_HINTS:
        prompt_colon_cnt += len(re.findall(rf"{re.escape(hint)}[^\n。！？]{{0,3}}[：:]", prose))
    ascii_quotes = prose.count('"') + prose.count("'")
    punct_score = min(20, max(0, int((emdash_density - 2.0) * 3)) + prompt_colon_cnt * 4 + min(6, ascii_quotes))

    # 5. 段落/句式同构（相邻句长度高度接近）
    iso_pairs = 0
    for a, b in zip(sent_lens, sent_lens[1:]):
        if a >= 10 and b >= 10 and abs(a - b) <= 2:
            iso_pairs += 1
    iso_ratio = iso_pairs / max(1, len(sent_lens) - 1)
    logic_score = min(15, int(max(0.0, iso_ratio - 0.35) * 30))

    total_score = min(100, burst_score + repeat_score + vocab_score + punct_score + logic_score)

    sop_hits = find_hits(prose, SOP_REPORT_WORDS)
    head_zone = "\n".join(paras[:5]) if paras else ""
    opener_hits = find_hits(head_zone, BANNED_OPENERS)
    title_check = check_title(title)

    hard_failures = []
    if total_cjk < min_chars:
        hard_failures.append(f"可见中文字符不足：{total_cjk} < {min_chars}")
    if total_score > max_score:
        hard_failures.append(f"朱雀启发式评分超标：{total_score}/100 > {max_score}/100")
    if hard_ai_hits:
        hard_failures.append("命中硬禁 AI 连接词：" + "、".join(f"{h['word']}×{h['count']}" for h in hard_ai_hits))
    if sop_hits:
        hard_failures.append("命中 SOP/汇报腔禁词：" + "、".join(f"{h['word']}×{h['count']}" for h in sop_hits))
    if opener_hits:
        hard_failures.append("开头命中禁用套话：" + "、".join(h["word"] for h in opener_hits))
    if not title_check["ok"]:
        bad = [h["word"] for h in title_check["marketing_hits"] + title_check["jargon_hits"]]
        hard_failures.append("标题命中禁词/工程黑话：" + "、".join(bad))

    avg_para_cjk = round(sum(para_lens) / len(para_lens), 1) if para_lens else 0.0
    return {
        "passed": len(hard_failures) == 0,
        "score": total_score,
        "max_score": max_score,
        "visible_cjk_chars": total_cjk,
        "min_chars": min_chars,
        "paragraphs": len(paras),
        "avg_para_cjk_chars": avg_para_cjk,
        "sentences": len(sents),
        "sentence_len_variance": round(var, 1),
        "dimensions": {
            "burstiness": burst_score,
            "repetition": repeat_score,
            "vocabulary": vocab_score,
            "punctuation": punct_score,
            "isomorphism": logic_score,
        },
        "hits": {
            "hard_ai_connectors": hard_ai_hits,
            "soft_ai_words": soft_ai_hits,
            "sop_report_words": sop_hits,
            "banned_openers": opener_hits,
        },
        "title_check": title_check,
        "hard_failures": hard_failures,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="公众号 V4.0 字数与去 AI 味启发式检查")
    ap.add_argument("file", help="正文 Markdown/文本路径，或 '-' 从 stdin 读取")
    ap.add_argument("--title", default="", help="主标题（校验营销禁词与工程黑话）")
    ap.add_argument("--min-chars", type=int, default=2500, help="最少可见中文字符（默认 2500）")
    ap.add_argument("--max-score", type=int, default=10, help="最高允许 AI 味评分（默认 10）")
    ap.add_argument("--json", action="store_true", help="输出 JSON 格式结果")
    args = ap.parse_args()

    if args.file == "-":
        raw = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8", errors="replace") as f:
            raw = f.read()

    result = evaluate(raw, title=args.title, min_chars=args.min_chars, max_score=args.max_score)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[zhuque_heuristic_check] {status}")
        print(f"  可见中文字符: {result['visible_cjk_chars']}（门禁 ≥ {result['min_chars']}）")
        print(f"  段落数/均长: {result['paragraphs']} 段 / {result['avg_para_cjk_chars']} 字/段（建议 40–50）")
        print(f"  句长方差: {result['sentence_len_variance']} ｜ 综合 AI 味评分: {result['score']}/100（门禁 ≤ {result['max_score']}）")
        print(f"  分项得分: {result['dimensions']}")
        if result["hits"]["soft_ai_words"]:
            s = "、".join(f"{h['word']}×{h['count']}" for h in result["hits"]["soft_ai_words"][:10])
            print(f"  软 AI 词提醒: {s}")
        if result["hard_failures"]:
            print("  未通过项:")
            for item in result["hard_failures"]:
                print(f"    - {item}")

    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
