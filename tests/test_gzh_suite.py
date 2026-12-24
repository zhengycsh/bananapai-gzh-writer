#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive zero-dependency test suite for bananapai-gzh-writer V5.0 (covers all 7 scripts)."""

import base64
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gif_compress  # noqa: E402
import md_to_gzh_html  # noqa: E402
import media_manifest  # noqa: E402
import validate_gzh_html  # noqa: E402
import verify_dual_canvas  # noqa: E402
import wrap_preview  # noqa: E402
import zhuque_heuristic_check  # noqa: E402

TINY_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class TestGzhWriterV5(unittest.TestCase):
    def test_sample_review_meets_default_2500_chars_and_zero_ai_score(self):
        sample = (ROOT / "examples" / "sample_review.md").read_text(encoding="utf-8-sig")
        res = zhuque_heuristic_check.evaluate(
            sample,
            title="1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，这3步省下8成钱",
            min_chars=2500,
            max_score=10,
        )
        self.assertTrue(res["passed"], f"Sample review failed V5.0 gate: {res['hard_failures']}")
        self.assertGreaterEqual(res["visible_cjk_chars"], 2500)
        self.assertLessEqual(res["score"], 10)

    def test_md_to_gzh_html_strict_sop_v4_zero_errors_zero_warnings(self):
        sample = (ROOT / "examples" / "sample_review.md").read_text(encoding="utf-8-sig")
        html_out, title = md_to_gzh_html.convert_markdown(sample, mode="copy", accent_hex="#52525B")
        self.assertIn("1400元账单", title)
        errors, warnings, stats = validate_gzh_html.validate_html(html_out, sop_v4=True)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertGreater(stats["span_leaf_count"], 40)

    def test_canvas_mode_and_verify_dual_canvas_static(self):
        md = f"## 实测结果\n\n这里是一段**重点内容**。\n\n![测试图](data:image/png;base64,{TINY_PNG_B64})\n"
        sec, _ = md_to_gzh_html.convert_markdown(md, mode="canvas")
        doc = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>{sec}</body></html>'
        errs, warns, stats = verify_dual_canvas.check_static(doc, mode="canvas", max_mb=5.0)
        self.assertEqual(errs, [], f"Canvas errs: {errs}")
        self.assertEqual(stats["b64_ok"], 1)

    def test_media_manifest_sha256_and_dup_detection(self):
        with tempfile.TemporaryDirectory() as td:
            f1 = Path(td) / "a.png"
            f2 = Path(td) / "b.png"
            raw = base64.b64decode(TINY_PNG_B64)
            f1.write_bytes(raw)
            f2.write_bytes(raw)
            self.assertEqual(media_manifest.sha256_file(str(f1)), media_manifest.sha256_file(str(f2)))
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "media_manifest.py"), str(f1), str(f2)], capture_output=True)
            self.assertEqual(r.returncode, 1)  # Duplicate should trigger exit 1

    def test_wrap_preview_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            sec = Path(td) / "sec.html"
            out = Path(td) / "preview.html"
            sec.write_text('<section style="background:#FFFFFF"><p><span leaf="">测试正文</span></p></section>', encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "wrap_preview.py"), str(sec), "--title", "测试标题", "-o", str(out)], capture_output=True)
            self.assertEqual(r.returncode, 0)
            txt = out.read_text(encoding="utf-8")
            self.assertIn("主标题: 测试标题", txt)
            self.assertIn("测试正文", txt)

    def test_gif_compress_cli_help_and_missing_file(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gif_compress.py"), "nonexistent.mp4", "out.gif"], capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(callable(gif_compress.main))

    def test_zhuque_catches_ai_connectors_and_title_jargon(self):
        bad = "值得注意的是，综上所述，这个工具实现了业务闭环。"
        res = zhuque_heuristic_check.evaluate(bad, title="封神！用 PR 全面超越", min_chars=50)
        self.assertFalse(res["passed"])
        self.assertFalse(res["title_check"]["ok"])

    def test_validator_blocks_div_script_and_dark_bg(self):
        bad_html = '<div style="background:#000000"><script>alert(1)</script>测试</div>'
        errors, _, _ = validate_gzh_html.validate_html(bad_html, sop_v4=True)
        self.assertGreaterEqual(len(errors), 2)


if __name__ == "__main__":
    unittest.main()
