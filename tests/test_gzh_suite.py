#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency unit tests for bananapai-gzh-writer V4.5."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import md_to_gzh_html  # noqa: E402
import validate_gzh_html  # noqa: E402
import zhuque_heuristic_check  # noqa: E402


class TestGzhWriterSuite(unittest.TestCase):
    def test_md_to_gzh_html_strict_sop_v4_zero_errors_zero_warnings(self):
        sample = (ROOT / "examples" / "sample_review.md").read_text(encoding="utf-8")
        html_out, title = md_to_gzh_html.convert_markdown(sample, mode="copy", accent_hex="#52525B")
        self.assertIn("1400元账单", title)
        errors, warnings, stats = validate_gzh_html.validate_html(html_out, sop_v4=True)
        self.assertEqual(errors, [], f"Unexpected errors: {errors}")
        self.assertEqual(warnings, [], f"Unexpected warnings: {warnings}")
        self.assertGreater(stats["span_leaf_count"], 20)

    def test_canvas_mode_excludes_span_leaf_and_scripts(self):
        md = "## 测试章节\n\n这里有一句**重点内容**。"
        html_out, _ = md_to_gzh_html.convert_markdown(md, mode="canvas")
        self.assertNotIn("span leaf", html_out)
        self.assertNotIn("<script", html_out.lower())
        self.assertNotIn("<div", html_out.lower())

    def test_zhuque_catches_ai_connectors_and_title_jargon(self):
        bad = "值得注意的是，综上所述，这个工具实现了业务闭环。"
        res = zhuque_heuristic_check.evaluate(bad, title="封神！用 PR 全面超越", min_chars=50)
        self.assertFalse(res["passed"])
        self.assertTrue(any("值得注意的是" in f for f in res["hard_failures"]))
        self.assertFalse(res["title_check"]["ok"])

    def test_validator_blocks_div_script_and_dark_bg(self):
        bad_html = '<div style="background:#000000"><script>alert(1)</script>测试</div>'
        errors, _, _ = validate_gzh_html.validate_html(bad_html, sop_v4=True)
        self.assertGreaterEqual(len(errors), 2)


if __name__ == "__main__":
    unittest.main()
