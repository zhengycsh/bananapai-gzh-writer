# Changelog

## v6.5.0 (2026-12-24)

- **双主题净室排版**：`scripts/md_to_gzh_html.py` 新增 `--theme mono-rgb`（默认严格纯黑白灰 `R=G=B`、`1,600–2,200` 字）与 `--theme graphite-orange`（洁净室 MIT 原创 `#F4F4F5` 外壳 + `677px` 白卡 + `#F97316` 重点下划线 + `2,500–3,500+` 字深度横评），全部零第三方 AGPL 代码拷贝。
- **数字三方对账**：新增 `scripts/check_title_sync.py`，自动核对主标题、封面大字与正文里的关键数字、模型/产品全称是否一致。
- **模式卡与直贴版**：新增 `references/mode_cards/{review,tutorial,commentary,breakdown}.md`、15 条去 AI 味规则 `references/deai_rules.md`、15 组体感翻译 `references/sensory_translation.md`，以及网页聊天窗口直贴版 `dist/gzh-writer-lite.md`。
- **预览样例与回归测试**：新增 `examples/sample_titles.md`、可直接双击查看的 `examples/sample_preview.html`，以及 20 组 AI 腔/人话对照回归测试 `tests/test_deai_samples.py`。
- **文档重写**：补齐 `README.en.md`、封面 SVG、动画流程图 `docs/workflow_gzh.gif` 与双皮肤实拍对照图 `docs/theme_compare.png`。

## v6.0.0 (2026-12-24)

- 落地纯黑白灰 `R=G=B` 排版门禁（取消自动给所有 `**加粗**` 刷下划线，改为仅 `<u>`/`++` 精选 6–8 处划线）。
- 预览页右上角复制按钮统一为纯黑 `#000000`。
- `zhuque_heuristic_check.py` 增加标题 40–55 字、前 4 段开篇 ≤220 字、视觉锚点密度与下划线数量审计。

## v4.5.0 (2026-12-22)

- 融合 `writing_sop_bundle` 与跨平台实测复盘经验，补齐 `media_manifest.py`、`gif_compress.py`、`verify_dual_canvas.py` 与单元测试。
