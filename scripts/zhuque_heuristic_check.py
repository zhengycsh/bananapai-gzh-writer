#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
zhuque_heuristic_check.py — SOP v3 公众号科技评测全门禁自检（零依赖）

对齐 SOP v3 现行规格：
- 正文可见中文字符：默认观点/评测 900–1,400（硬上限 1,500）；--tutorial 教程 1,600–2,400
- 标题：40–55 字区间校验（--strict-title-len 开启硬失败）+ 营销禁词/工程黑话
- 禁止清单/汇报腔、AI 过渡词、对称句式、虚浮形容词、看图废话、假大空收尾、滥用破折号
- 视觉锚点密度审计：统计 ![...] 与 [待补真实素材：...]（建议 110–160 字/个）
- 纯黑下划线数量审计：统计 <u>...</u> / ++...++（建议 6–8 处）
- 四段开篇钩子字数审计（建议 ≤ 220 字）与大标题数（建议 ≤ 4 个）

退出码：0 = 全部硬门禁通过；1 = 未通过。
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
    "本质上", "毫无疑问", "显而易见", "干货满满", "建议收藏",
]

SOFT_AI_WORDS = [
    "然而", "因此", "与此同时", "事实上", "归根结底",
    "在这个过程中", "在此基础上", "至关重要", "不可或缺", "深远影响", "标志着",
    "充分体现了", "举足轻重", "里程碑", "前景广阔", "行业报告显示",
    "专家认为", "研究表明", "业内人士认为", "由此可见", "换句话说",
    "简单来说", "重塑", "深耕", "洞察", "剖析", "解构", "聚焦", "驱动", "助力",
    "践行", "打造", "构建",
]

HOLLOW_ADJ_WORDS = [
    "震撼人心", "颠覆性", "划时代", "革命性", "前所未有", "令人惊叹", "完美解决", "完美闭环",
]

BANNED_ENDINGS = [
    "未来可期", "AI 时代已经到来", "AI时代已经到来", "让我们拭目以待", "求点赞求关注求转发",
]

SOP_REPORT_WORDS = [
    "第一步", "第二步", "第三步", "第一个坑", "第二个坑", "核心方法论", "真实家底", "复盘总结",
    "闭环", "抓手", "赋能", "维度", "颗粒度", "心智", "链路", "对齐", "拉通", "系统化沉淀",
    "众所周知", "不得不说", "兄弟们", "家人们", "今天给大家带来一款", "今天给大家分享",
    "如图所示", "下面这张图", "上图可以看到", "看出来了吗", "听到这儿谁不痒一下", "冷清。真冷清",
]

SYMMETRIC_PATTERNS = [
    (re.compile(r"不仅[^。！？\n]{1,24}而且"), "不仅……而且……"),
    (re.compile(r"与其说[^。！？\n]{1,24}不如说"), "与其说……不如说……"),
    (re.compile(r"一方面[^。！？\n]{1,24}另一方面"), "一方面……另一方面……"),
    (re.compile(r"既[^。！？\n]{1,18}又"), "既……又……"),
]

BANNED_OPENERS = [
    "随着 AI 发展", "随着AI发展", "随着AI的发展", "随着 AI 技术的飞速发展", "随着AI技术的飞速发展",
    "随着人工智能的发展", "今天给大家分享", "今天给大家带来一款", "兄弟们", "家人们", "众所周知",
]

TITLE_BANNED_MARKETING = [
    "浅析", "赋能", "深度解析", "一文读懂", "全面超越",
    "封神", "炸翻全网", "看呆", "连夜抄", "骂醒",
]

TITLE_BANNED_JARGON = [
    "PR", "代码", "AGENTS.md", "/no-prose", "Harness",
]

PROMPT_COLON_HINTS = [
    "核心是", "关键在于", "原因在于", "原因如下",
    "结论是", "本质上", "换句话说", "一句话总结", "答案是",
]


def strip_non_prose(text: str) -> str:
    """剥离代码块、HTML 标签、Markdown 图片行、待补占位符与 URL，仅保留正文可见文本。"""
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`[^`\n]+`", "", text)
    text = re.sub(r"<!--[\s\S]*?-->", "", text)
    text = re.sub(r"<style[\s\S]*?</style>", "", text, flags=re.I)
    text = re.sub(r"<script[\s\S]*?</script>", "", text, flags=re.I)
    text = re.sub(r"</?u>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    lines = []
    for line in text.split("\n"):
        if re.match(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$", line):
            continue
        if re.match(r"^\s*\[待补真实素材[:：].*\]\s*$", line):
            continue
        line = re.sub(r"https?://\S+", "", line)
        line = re.sub(r"^\s*#{1,6}\s+", "", line)
        line = re.sub(r"^\s*\|[\s:|-]+\|\s*$", "", line)
        lines.append(line)
    return "\n".join(lines)


def cjk_len(s: str) -> int:
    return len(CJK_CHAR.findall(s))


def visible_len(s: str) -> int:
    return len(re.sub(r"\s+", "", s))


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


def find_hits(text: str, words: list) -> list:
    hits = []
    for w in words:
        if w.isascii() and w.isalpha():
            cnt = len(re.findall(rf"\b{re.escape(w)}\b", text))
        else:
            cnt = text.count(w)
        if cnt > 0:
            hits.append({"word": w, "count": cnt})
    return hits


def check_title(title: str, strict_len: bool = False) -> dict:
    if not title:
        return {"provided": False, "length": 0, "marketing_hits": [], "jargon_hits": [], "len_ok": True, "ok": True}
    mkt = find_hits(title, TITLE_BANNED_MARKETING)
    jargon = find_hits(title, TITLE_BANNED_JARGON)
    vlen = visible_len(title)
    len_ok = 40 <= vlen <= 55
    return {
        "provided": True,
        "title": title,
        "length": vlen,
        "len_ok": len_ok,
        "marketing_hits": mkt,
        "jargon_hits": jargon,
        "ok": (not mkt and not jargon) and (len_ok if strict_len else True),
    }


def evaluate(
    raw_text: str,
    title: str = "",
    min_chars: int = 1600,
    max_chars: int = 2200,
    max_score: int = 10,
    strict_title_len: bool = False,
) -> dict:
    raw_norm = raw_text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    prose = strip_non_prose(raw_norm)
    total_cjk = cjk_len(prose)
    paras = [p.strip() for p in prose.split("\n") if cjk_len(p) > 0]
    # Remove title line from opener measurement if raw started with "# "
    body_paras = paras[1:] if raw_norm.lstrip().startswith("# ") and len(paras) > 1 else paras
    opener_4_cjk = sum(cjk_len(p) for p in body_paras[:4])
    sents = [s.strip() for s in SENT_SPLIT.split(prose) if cjk_len(s) >= 2]
    sent_lens = [cjk_len(s) for s in sents]
    para_lens = [cjk_len(p) for p in body_paras]

    # Visual anchors & underline & chapter counts
    img_anchors = len(re.findall(r"(?m)^\s*!\[[^\]]*\]\([^)]+\)\s*$", raw_norm))
    placeholder_anchors = len(re.findall(r"(?m)^\s*\[待补真实素材[:：].*\]\s*$", raw_norm))
    total_anchors = img_anchors + placeholder_anchors
    chars_per_anchor = round(total_cjk / total_anchors, 1) if total_anchors else float(total_cjk)
    underline_cnt = len(re.findall(r"<u>[^<]+</u>|\+\+[^+]+\+\+", raw_norm))
    h2_cnt = len(re.findall(r"(?m)^##\s+", raw_norm))
    emdash_cnt = prose.count("——")

    # 1. 突发性 Burstiness
    var = variance(sent_lens)
    if len(sent_lens) < 3 or var >= 60:
        burst_score = 0
    elif var <= 12:
        burst_score = 35
    else:
        burst_score = round((60 - var) / (60 - 12) * 30)

    # 2. 重复模式
    cjk_only = NON_CJK.sub("", prose)
    rep12 = repeated_ngrams(cjk_only, 12)
    rep8 = repeated_ngrams(cjk_only, 8)
    repeat_score = min(25, rep12 * 10 + max(0, rep8 - rep12) * 2)

    # 3. 词汇分布
    hard_ai_hits = find_hits(prose, HARD_AI_CONNECTORS)
    soft_ai_hits = find_hits(prose, SOFT_AI_WORDS)
    hollow_hits = find_hits(prose, HOLLOW_ADJ_WORDS)
    ending_hits = find_hits(prose, BANNED_ENDINGS)
    sym_hits = [{"pattern": lbl, "count": len(rx.findall(prose))} for rx, lbl in SYMMETRIC_PATTERNS if rx.search(prose)]
    soft_total = sum(h["count"] for h in soft_ai_hits)
    soft_density = (soft_total / total_cjk * 1000) if total_cjk else 0.0
    vocab_score = min(
        35,
        sum(h["count"] for h in hard_ai_hits) * 12
        + sum(h["count"] for h in hollow_hits) * 8
        + sum(h["count"] for h in sym_hits) * 6
        + int(soft_density * 3),
    )

    # 4. 标点痕迹
    emdash_density = (emdash_cnt / total_cjk * 1000) if total_cjk else 0.0
    prompt_colon_cnt = sum(
        len(re.findall(rf"{re.escape(hint)}[^\n。！？]{{0,3}}[：:]", prose))
        for hint in PROMPT_COLON_HINTS
    )
    ascii_quotes = prose.count('"') + prose.count("'")
    punct_score = min(20, max(0, int((emdash_density - 1.0) * 4)) + prompt_colon_cnt * 4 + min(6, ascii_quotes))

    # 5. 同构度
    iso_pairs = sum(1 for a, b in zip(sent_lens, sent_lens[1:]) if a >= 10 and b >= 10 and abs(a - b) <= 2)
    iso_ratio = iso_pairs / max(1, len(sent_lens) - 1)
    logic_score = min(15, int(max(0.0, iso_ratio - 0.35) * 30))

    total_score = min(100, burst_score + repeat_score + vocab_score + punct_score + logic_score)

    sop_hits = find_hits(prose, SOP_REPORT_WORDS)
    recent_heat_hits = len(re.findall(r"最近.{1,16}的热度", prose))
    if recent_heat_hits:
        sop_hits.append({"word": "最近XXX的热度", "count": recent_heat_hits})

    head_zone = "\n".join(body_paras[:5]) if body_paras else ""
    opener_hits = find_hits(head_zone, BANNED_OPENERS)
    title_check = check_title(title, strict_len=strict_title_len)

    hard_failures = []
    warnings = []
    if total_cjk < min_chars:
        hard_failures.append(f"可见中文字符不足：{total_cjk} < {min_chars}")
    if max_chars > 0 and total_cjk > max_chars:
        warnings.append(f"可见中文字符超过建议区间上限：{total_cjk} > {max_chars}")
    if total_score > max_score:
        hard_failures.append(f"朱雀启发式评分超标：{total_score}/100 > {max_score}/100")
    if hard_ai_hits:
        hard_failures.append("命中硬禁 AI 连接词：" + "、".join(f"{h['word']}×{h['count']}" for h in hard_ai_hits))
    if sop_hits:
        hard_failures.append("命中 SOP/汇报腔/套话禁词：" + "、".join(f"{h['word']}×{h['count']}" for h in sop_hits))
    if hollow_hits:
        hard_failures.append("命中虚浮夸大形容词：" + "、".join(f"{h['word']}×{h['count']}" for h in hollow_hits))
    if ending_hits:
        hard_failures.append("命中假大空/硬广收尾：" + "、".join(f"{h['word']}×{h['count']}" for h in ending_hits))
    if sym_hits:
        warnings.append("命中对称排比句式：" + "、".join(f"{h['pattern']}×{h['count']}" for h in sym_hits))
    if opener_hits:
        hard_failures.append("开头命中禁用套话：" + "、".join(h["word"] for h in opener_hits))
    if emdash_cnt > 1:
        warnings.append(f"破折号「——」偏多：{emdash_cnt} 处（建议清零或 ≤1 处）")
    if not title_check["ok"]:
        bad = [h["word"] for h in title_check["marketing_hits"] + title_check["jargon_hits"]]
        if bad:
            hard_failures.append("标题命中禁词/工程黑话：" + "、".join(bad))
        if strict_title_len and not title_check["len_ok"]:
            hard_failures.append(f"标题字数不在 40–55 区间：{title_check['length']} 字")
    elif title_check["provided"] and not title_check["len_ok"]:
        warnings.append(f"标题字数不在 40–55 建议区间：{title_check['length']} 字")
    if total_anchors == 0:
        warnings.append("无视觉锚点（建议每 110–160 字穿插 1 张真实图或 [待补真实素材：...]）")
    elif chars_per_anchor > 180:
        warnings.append(f"素材密度偏稀：平均 {chars_per_anchor} 字/视觉锚点（建议 110–160 字/个）")
    if underline_cnt and not (6 <= underline_cnt <= 8):
        warnings.append(f"<u> 纯黑细下划线数量 {underline_cnt}（建议 6–8 处）")
    if h2_cnt > 4:
        warnings.append(f"## 大标题数量 {h2_cnt} > 4（建议 ≤ 3–4 个）")
    if opener_4_cjk > 220:
        warnings.append(f"前 4 段开篇 {opener_4_cjk} 字 > 220 字建议上限")

    avg_para_cjk = round(sum(para_lens) / len(para_lens), 1) if para_lens else 0.0
    return {
        "passed": len(hard_failures) == 0,
        "score": total_score,
        "max_score": max_score,
        "visible_cjk_chars": total_cjk,
        "min_chars": min_chars,
        "max_chars": max_chars,
        "paragraphs": len(body_paras),
        "avg_para_cjk_chars": avg_para_cjk,
        "opener_4_para_cjk": opener_4_cjk,
        "h2_chapters": h2_cnt,
        "emdash_count": emdash_cnt,
        "underlines": underline_cnt,
        "visual_anchors": {
            "images": img_anchors,
            "placeholders": placeholder_anchors,
            "total": total_anchors,
            "chars_per_anchor": chars_per_anchor,
        },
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
            "hollow_adjectives": hollow_hits,
            "symmetric_patterns": sym_hits,
            "banned_endings": ending_hits,
            "sop_report_words": sop_hits,
            "banned_openers": opener_hits,
        },
        "title_check": title_check,
        "hard_failures": hard_failures,
        "warnings": warnings,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="公众号科技评测 SOP v3（极高 eCPM 版）全门禁启发式自检")
    ap.add_argument("file", help="正文 Markdown/文本路径，或 '-' 从 stdin 读取")
    ap.add_argument("--title", default="", help="主标题")
    ap.add_argument("--tutorial", action="store_true", help="零基础教程档（1600–2400 汉字）")
    ap.add_argument("--min-chars", type=int, default=0, help="最少可见中文字符（默认：观点/评测 900，教程 1600）")
    ap.add_argument("--max-chars", type=int, default=0, help="最多可见中文字符（默认：观点/评测 1500 硬上限，教程 2400；-1 不限）")
    ap.add_argument("--max-score", type=int, default=10, help="最高允许 AI 味评分（默认 10）")
    ap.add_argument("--strict-title-len", action="store_true", help="标题不在 40–55 字时硬失败")
    ap.add_argument("--json", action="store_true", help="输出 JSON 格式结果")
    args = ap.parse_args()

    min_c = args.min_chars if args.min_chars > 0 else (1600 if args.tutorial else 900)
    if args.max_chars == -1:
        max_c = 0
    elif args.max_chars > 0:
        max_c = args.max_chars
    else:
        max_c = 2400 if args.tutorial else 1500

    raw = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8-sig", errors="replace").read()
    res = evaluate(
        raw,
        title=args.title,
        min_chars=min_c,
        max_chars=max_c,
        max_score=args.max_score,
        strict_title_len=args.strict_title_len,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res["passed"] else "FAIL"
        va = res["visual_anchors"]
        print(f"[zhuque_heuristic_check SOP-v3] {status}")
        print(f"  可见中文字符: {res['visible_cjk_chars']}（区间 {res['min_chars']}–{res['max_chars'] or '∞'}）")
        print(f"  段落/均长: {res['paragraphs']} 段 / {res['avg_para_cjk_chars']} 字/段 ｜ 开篇4段: {res['opener_4_para_cjk']} 字（≤220）")
        print(f"  视觉锚点: {va['total']} 个（真图 {va['images']} + 待补槽位 {va['placeholders']} ｜ {va['chars_per_anchor']} 字/个）")
        print(f"  大标题: {res['h2_chapters']} 个（≤4）｜ 下划线: {res['underlines']} 处（6–8）｜ 破折号: {res['emdash_count']} 处")
        print(f"  句长方差: {res['sentence_len_variance']} ｜ AI 味分: {res['score']}/100（≤{res['max_score']}）")
        for item in res["hard_failures"]:
            print(f"  [ERROR] {item}")
        for w in res["warnings"]:
            print(f"  [WARN]  {w}")

    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
