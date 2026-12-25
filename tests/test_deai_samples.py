#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20 AI-slop vs human-voice regression samples for zhuque_heuristic_check."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_title_sync  # noqa: E402
import score_viral_hooks  # noqa: E402
import zhuque_heuristic_check  # noqa: E402

AI_BAD_CASES = [
    ("conn_1", "值得注意的是，这个工具在日常办公里表现不错。"),
    ("conn_2", "综上所述，换个思路看问题会更省心。"),
    ("conn_3", "不仅如此，它还支持批量导出表格。"),
    ("conn_4", "总而言之，先试免费版再掏钱最稳妥。"),
    ("conn_5", "此外，你还可以关掉自动续费提醒。"),
    ("conn_6", "换言之，别急着开年卡。"),
    ("sop_1", "第一步先打开账单，把扣费记录截下来。"),
    ("sop_2", "这就是我总结的核心方法论。"),
    ("sop_3", "如图所示，导出后的表格整齐多了。"),
    ("hollow_1", "这次更新带来了一场颠覆性的体验变化。"),
    ("hollow_2", "它完美解决了我拖延三周的整理难题。"),
    ("ending_1", "工具越来越顺手，未来可期。"),
    ("ending_2", "求点赞求关注求转发，下期再见。"),
    ("opener_1", "随着 AI 技术的飞速发展，写周报快多了。"),
    ("opener_2", "今天给大家带来一款好用插件。"),
]

HUMAN_GOOD_CASES = [
    ("human_1", "昨晚十一点半对账单，看到五笔续费我直接清醒了。"),
    ("human_2", "第一次导出把备注列吞掉了，害我多核对了十分钟。"),
    ("human_3", "高峰期出字还是慢，盯着光标大概等七八秒。"),
    ("human_4", "涉及钱和合同，交出去前一定自己用眼睛扫一遍。"),
    ("human_5", "省下的钱够一家人吃顿像样火锅，不过头回整理得花二十分钟。"),
]


class TestDeaiSamples(unittest.TestCase):
    def test_fifteen_ai_bad_samples_flagged(self):
        self.assertEqual(len(AI_BAD_CASES), 15)
        for name, txt in AI_BAD_CASES:
            res = zhuque_heuristic_check.evaluate(txt, min_chars=1, max_chars=0)
            self.assertFalse(res["passed"], f"Expected FAIL for {name}: {txt} -> {res}")

    def test_five_human_good_samples_pass(self):
        self.assertEqual(len(HUMAN_GOOD_CASES), 5)
        for name, txt in HUMAN_GOOD_CASES:
            res = zhuque_heuristic_check.evaluate(txt, min_chars=1, max_chars=0)
            self.assertTrue(res["passed"], f"Expected PASS for {name}: {txt} -> {res['hard_failures']}")

    def test_title_sync_catches_mismatch_and_passes_match(self):
        body = "昨晚核对账单，5笔自动续费扣了1400元，我砍掉4个后只留1个免费的，省下8成预算。"
        ok = check_title_sync.check_sync(
            "1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，实测省下8成预算",
            "1400元账单，只留1个",
            body,
        )
        self.assertTrue(ok["passed"], f"Sync failed unexpectedly: {ok}")
        bad = check_title_sync.check_sync(
            "1400元账单打脸后我才懂：普通人用不着开9个会员，实测省下9成预算",
            "1400元账单",
            body,
        )
        self.assertFalse(bad["passed"])
        self.assertTrue(any("9" in e for e in bad["errors"]))

    def test_score_viral_hooks_ranks_strong_over_generic(self):
        ranked = score_viral_hooks.rank_titles([
            "浅析 AI 会员选择方案与 PR 深度解析",
            "昨晚 1400 元账单打脸后我彻底清醒：普通人根本用不着开 5 个 AI 会员，实测只留 1 个省下 8 成",
        ], cover="每年少交1400块")
        self.assertGreater(ranked[0]["score"], ranked[1]["score"])
        self.assertGreaterEqual(ranked[0]["score"], 75)
        self.assertEqual(ranked[1]["breakdown"]["clean"], 0)


if __name__ == "__main__":
    unittest.main()
