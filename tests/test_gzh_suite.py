#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency test suite for bananapai-gzh-writer V6.0 (pure R=G=B minimalist + full SOP checks)."""

import base64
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
import zhuque_heuristic_check  # noqa: E402

TINY_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class TestGzhWriterV6(unittest.TestCase):
    def test_v6_pure_grayscale_rgb_and_no_auto_underline_on_bold(self):
        md = (
            "# 一夜实测：用 5 个真实场景验证纯黑白灰极简排版到底省了多少读者的耐心与时间成本\n\n"
            "![首图说明](data:image/png;base64," + TINY_PNG_B64 + ")\n\n"
            "昨晚点开预览页我整个人愣住了。\n\n"
            "没有花哨渐变，就一条细灰线和几处黑字。\n\n"
            "## 实测画面\n\n"
            "正文里 **普通加粗** 不应该被自动刷下划线，只有 <u>第一处重点</u> 和 <u>第二处重点</u> "
            "以及 <u>第三处重点</u>、<u>第四处重点</u>、<u>第五处重点</u>、<u>第六处重点</u> 才划线。\n\n"
            "[待补真实素材：X 原帖截图 + 浏览量与互动栏 + 证明真实社区热度]\n\n"
            "| 对比项 | 旧版 | 新版 |\n| :--- | :--- | :--- |\n| 色彩 | 偏色 | 纯黑白灰 |\n"
        )
        html_out, title = md_to_gzh_html.convert_markdown(md, mode="copy")
        self.assertIn("一夜实测", title)
        self.assertIn('font-size:44px;font-weight:900;color:#E5E5E5', html_out)
        self.assertIn('<strong style="color:#000000;font-weight:700;"><span leaf="">普通加粗</span></strong>', html_out)
        self.assertIn("待补真实素材", html_out)
        errors, warnings, stats = validate_gzh_html.validate_html(html_out, sop_v4=True, rgb_grayscale=True)
        self.assertEqual(errors, [], f"Errors: {errors}")
        self.assertEqual(warnings, [], f"Warnings: {warnings}")
        self.assertEqual(stats["non_gray_colors"], 0)
        self.assertEqual(stats["underline_count"], 6)
        self.assertEqual(stats["chapter_count"], 1)

    def test_validator_rejects_non_grayscale_color(self):
        bad = (
            '<section style="background:#FFFFFF;font-size:15px;line-height:1.8;">'
            '<p style="color:#52525B;"><span leaf="">测试</span></p>'
            '<p style="color:#10B981;"><span leaf="">彩色</span></p>'
            '<p style="color:#000000;"><span style="border-bottom:1.5px solid #000000;"><span leaf="">线</span></span></p>'
            '<p><span leaf="">END</span></p></section>'
        )
        errors, _, stats = validate_gzh_html.validate_html(bad, sop_v4=True, rgb_grayscale=True)
        self.assertGreater(stats["non_gray_colors"], 0)
        self.assertTrue(any("R=G=B" in e for e in errors))

    def test_zhuque_v6_checks_forbidden_patterns_and_anchors(self):
        bad = (
            "值得注意的是，这是一款颠覆性的工具。不仅省钱，而且快。如图所示。\n\n"
            "未来可期。求点赞求关注求转发。"
        )
        res = zhuque_heuristic_check.evaluate(bad, title="浅析：用 PR 一文读懂", min_chars=1600, strict_title_len=True)
        self.assertFalse(res["passed"])
        self.assertFalse(res["title_check"]["ok"])
        joined = " ".join(res["hard_failures"] + res["warnings"])
        self.assertIn("值得注意的是", joined)
        self.assertIn("颠覆性", joined)
        self.assertIn("如图所示", joined)
        self.assertIn("不仅……而且……", joined)
        self.assertIn("未来可期", joined)

    def test_sample_review_passes_legacy_v4_2500_flag(self):
        sample = (ROOT / "examples" / "sample_review.md").read_text(encoding="utf-8-sig")
        res = zhuque_heuristic_check.evaluate(
            sample,
            title="1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，这3步省下8成钱",
            min_chars=2500,
            max_chars=0,
            max_score=10,
        )
        self.assertTrue(res["passed"], f"Sample review failed: {res['hard_failures']}")

    def test_canvas_mode_and_verify_dual_canvas_static(self):
        md = f"## 实测结果\n\n这里是一段**重点内容**和<u>纯黑划线</u>。\n\n![测试图](data:image/png;base64,{TINY_PNG_B64})\n"
        sec, _ = md_to_gzh_html.convert_markdown(md, mode="canvas")
        doc = f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>{sec}</body></html>'
        errs, _, stats = verify_dual_canvas.check_static(doc, mode="canvas", max_mb=5.0)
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
            self.assertEqual(r.returncode, 1)

    def test_wrap_preview_uses_pure_black_button(self):
        with tempfile.TemporaryDirectory() as td:
            sec = Path(td) / "sec.html"
            out = Path(td) / "preview.html"
            sec.write_text('<section style="background:#FFFFFF"><p><span leaf="">测试正文</span></p></section>', encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "wrap_preview.py"), str(sec), "--title", "测试标题", "-o", str(out)], capture_output=True)
            self.assertEqual(r.returncode, 0)
            txt = out.read_text(encoding="utf-8")
            self.assertIn("主标题: 测试标题", txt)
            self.assertNotIn("#10B981", txt)
            self.assertIn("#000000", txt)

    def test_gif_compress_missing_file(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "gif_compress.py"), "nonexistent.mp4", "out.gif"], capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(callable(gif_compress.main))

    def test_graphite_orange_dual_theme_passes_allowlist(self):
        md = (
            "## 深度横评\n\n"
            "这里有 **普通加粗** 与 <u>重点橘线判断</u>，还有 ==核心==。\n\n"
            "> 一句观点结论。\n\n"
            "| 维度 | A | B |\n| :--- | :--- | :--- |\n| 延迟 | 0.4s | 4.2s |\n"
        )
        sec, _ = md_to_gzh_html.convert_markdown(md, mode="copy", theme="graphite-orange")
        self.assertIn("#F4F4F5", sec)
        self.assertIn("#F97316", sec)
        errs, warns, stats = validate_gzh_html.validate_html(sec, sop_v4=True, theme="graphite-orange")
        self.assertEqual(errs, [], f"graphite-orange errs: {errs}")
        self.assertEqual(warns, [], f"graphite-orange warns: {warns}")
        self.assertEqual(stats["underline_count"], 1)

    def test_v65_docs_and_lite_edition_exist(self):
        for rel in [
            "VERSION", "CHANGELOG.md", "README.en.md", "agents/openai.yaml",
            "dist/gzh-writer-lite.md", "references/deai_rules.md",
            "references/sensory_translation.md", "references/mode_cards/review.md",
            "examples/sample_titles.md", "docs/readme-cover.svg",
        ]:
            self.assertTrue((ROOT / rel).is_file(), f"Missing {rel}")


if __name__ == "__main__":
    unittest.main()
