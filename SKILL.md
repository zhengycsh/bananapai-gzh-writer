---
name: gzh-viral-review-writer
description: 微信公众号爆款 AI 评测与实测故事化长文写作流水线 Skill（V4.2 终极融合版，以 writing_sop_bundle V4.2 为主、元宝横评与每日选题 SOP 为次要增补）。内置三大硬门禁（首屏高流量真图 / 英文截图原位全汉化 / 1.0x 原速 Base64 GIF）、四段式爆款标题、2,500–3,500+ 可见中文字符深度、朱雀启发式去 AI 味评分（≤10/100）、纯白石墨极简排版（#FFFFFF / #F4F4F5 / #F97316 橘色下划线）、Mode A 一键复制预览页 + Mode B 纯静态 Canvas 防白屏双检（broken=0, ≤5 MB）。触发场景：(1) 写公众号 AI 评测/模型横评/教程工作流/深度评论长文，(2) 执行英文截图汉化、去 AI 味精修、1.0x GIF 压制与石墨极简排版校验，(3) 做每日选题三道准入闸筛选或检查标题/开头 5 句生死线。
---

# gzh-viral-review-writer · 公众号爆款评测写作 Skill（V4.2 融合版）

本 Skill 以 **`writing_sop_bundle`（V4.2）为主规范**，吸收「元宝大模型实测横评图文 SOP v2 / 每日选题 SOP v1」精选无冲突要点作为**次要参考增补**（详见 `references/yuanbao_benchmark_appendix.md`），采用渐进式三层加载架构。

---

## 一、三大硬门禁与核心底线（任一未过不得交稿）

1. **硬门禁 1 · 首屏最高流量官宣/背书真图（Above the Fold）**
   - 桌面端与移动端首屏必须露出与主题直接相关的**最高流量原帖/大V背书真实截图**（X、官方博客、YouTube、Reddit、HN）；**无真图不开工**，严禁用 HTML/CSS 伪造推文框或拿无关图库凑数。
   - 若 X 受限，穷尽 `pbs.twimg.com`、官方博客、主流科技媒体、Reddit/HN、YouTube 抓齐 `≥ 4–6` 张真实高清原图；仍拿不到则停工如实汇报。
   - 每张素材必须记录 `ID – 一手 URL – SHA-256 – 论点` 映射表（运行 `scripts/media_manifest.py`）。
2. **硬门禁 2 · 英文 X/社媒截图「原位全汉化」**
   - 严禁直接扔全英文截图只在图下敷衍贴一行翻译。
   - 保留真实头像、昵称、`@handle`、蓝标认证、时间、配图与互动栏；正文**原位译为自然地道中文**，数字统一转 `万`/`亿`，注明 `翻译自 英语` 与原帖来源。
3. **硬门禁 3 · 1.0x 原速高清 GIF（Base64 内嵌）**
   - 视频/3D/前端 Demo 必须截取黄金 `2–3s` 片段，两遍 FFmpeg 保持 **`1.0x` 原生倍速**压制（`palettegen` `96–128` 色 `stats_mode=diff` + `paletteuse` `bayer` `diff_mode=rectangle`，宽 `440–480px`，`8–10fps`，`flags=lanczos`，目标 `0.6–1.1 MB` / 张），以 `data:image/gif;base64,...` 内嵌。
4. **全局纯白底 & 唯一体积门禁**
   - 严禁大块黑底/暗底正文壳（仅 `#FFFFFF` / `#F4F4F5` / `#FAFAFA`，深炭 `#27272A` 仅限表头/徽章/文字/按钮）。
   - 单文件 HTML 总大小 **`≤ 5 MB`**（理想 `0.7–3.5 MB`），必备 `<meta charset="utf-8">` 与 `viewport`。
5. **深度与去 AI 味红线**
   - 正文可见中文字符 **`2,500–3,500+`**；`scripts/zhuque_heuristic_check.py` 评分 **`≤ 10 / 100`**，黑名单词与 SOP 汇报腔 **0 命中**。
   - 诚实写清官方已知短板与局限；不夸大局部领先为「全面碾压」。

---

## 二、参考文档按需加载

| 阶段 | 先读哪份参考文档 | 角色 |
| :--- | :--- | :--- |
| 选题与标题 | [references/content_methodology.md](references/content_methodology.md) | 主规范 · 双轨雷达、四段式标题公式、禁词表 |
| 文风与情绪弧线 | [references/style_examples.md](references/style_examples.md) | 主规范 · 四行卡兹克钩子、5 段情绪过山车、体感翻译表 |
| 石墨极简排版 Token | [references/gzh_graphite_minimal_tokens.md](references/gzh_graphite_minimal_tokens.md) | 主规范 · `#F4F4F5` + `677px` 白卡 + `#F97316` 橘线 + 双模区分 |
| 防白屏与双检验收 | [references/canvas_zero_blank_screen.md](references/canvas_zero_blank_screen.md) | 主规范 · 零外链 Base64 + Playwright `JS=False/True` 双检 |
| 踩坑复盘精华 | [references/writing_postmortems.md](references/writing_postmortems.md) | 主规范 · Lauren Tan / Claude 5.6 / Kimi / `07:00` 雷达教训 |
| 去 AI 味深层编辑原则 | [references/humanizer_zh_principles.md](references/humanizer_zh_principles.md) | 主规范 · 融合 `Humanizer-zh` 事实/确定度保护与 6 类改写对照 |
| 发稿自检与回执 | [references/quality-check.md](references/quality-check.md) | 主规范 · 7 项一键自检清单 + 标准回执 |
| 旧版简洁内联示例 | [references/html_formatting_rules.md](references/html_formatting_rules.md) | 辅助 · 基础内联 HTML 片段 |
| 横评 & 每日选题增补 | [references/yuanbao_benchmark_appendix.md](references/yuanbao_benchmark_appendix.md) | **次要参考** · 三道准入闸、不过度解读、修改痕迹、冲突裁决表 |

---

## 三、STEP 0–7 完整八步流水线（V4.2）

- **STEP 0 · 双轨雷达选题**：海外主轨（3–5 组英文检索，晨间 `07:00` 先直查官方博客 + X 官号）+ 国内并行轨（IT之家/量子位/36氪/钛媒体/机器之心 + Seedance/可灵/DeepSeek/Qwen/Kimi 等同日横评）。可叠加元宝「三道准入闸（流量/画面≥5支GIF/口径，至少齐两样）」。产出 1 主标 + 2 备选 + 1 条朋友圈转发句，数字严格对账。
- **STEP 1 · 一手高清素材采集**：采集 1080p/4K 原片及 `≥ 2–4` 家同级竞品对比素材；跑 `scripts/media_manifest.py` 做 `ffprobe` + SHA-256 去重；涉敏英文提示词仅局部打码保留 UI；英文社媒截图执行**原位全汉化**。
- **STEP 2 · 撰稿（2,500–3,500+ 字）**：四行卡兹克风开头（`≤ 160–220` 字）→ 紧接首屏汉化真图 → 情绪过山车弧线 → 20–40 字呼吸感短句（手机屏 ≤4 行/段）→ 大白话体感翻译 → 诚实槽点 → 可截图金句 + 互动问句结尾。
- **STEP 3 · 去 AI 味精修**：跑 `python scripts/zhuque_heuristic_check.py draft.md --title "主标题"` 直至评分 `≤ 10/100`、字数 `≥ 2,500`、禁词/SOP腔 `0` 命中。
- **STEP 4 · 1.0x 原速 GIF 与白底数据图**：跑 `python scripts/gif_compress.py input.mp4 out.gif --start ... --duration 2.5 --width 460 --fps 9 --colors 112`；跑分/价格图一律纯白底 `#FFFFFF` 中文高清图。用完即删临时调色板与抽帧 PNG。
- **STEP 5 · 石墨极简双模式排版**：
  - **Mode A · 独立一键复制预览页**：保留 `.topbar` 复制按钮与正文 `<span leaf="">` 包裹，跑 `python scripts/validate_gzh_html.py section.html --sop-v4 --strict`（`0 ERROR / 0 WARNING`），再用 `python scripts/wrap_preview.py` 封装（顶部 `<!-- 标题注释 -->`）。
  - **Mode B · inline Canvas 纯静态预览卡片**：去掉 `<script>` / `<button>` / `<details>` / `<span leaf="">` 与致命 CSS，图片 100% Base64 内嵌。
- **STEP 6 · 封面规范（按需）**：`#CE556C` 粉底四边羽化、无边框、三行高对比大字，默认 `900×383`（衍生 `200×200` / `1080×1260` / `1080×1920`），数字与标题严格对账。
- **STEP 7 · 双模式体检与唯一交付回执**：运行 `python scripts/verify_dual_canvas.py preview.html --mode canvas`（或 `copy`），确认 **`broken === 0`、`overflow <= 0px`、`console errors === 0`、`<= 5 MB`**，随回复附标准核验回执。

---

## 四、可插拔场景子模块（对应 `writing_sop_bundle/skills/`）
按需求无缝切换：新模型横评压测矩阵（`ai-tool-review-framework`）、三平台标题（`viral-hook-titles`）、一鱼三吃转 B站/小红书（`gzh-bilibili-xhs-repurpose`）、情感爆款（`jianxinlu-mimeng-sop`）、商单自然植入（`sponsor-pitch-brief`）。
