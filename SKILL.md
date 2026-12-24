---
name: gzh-viral-review-writer
description: 微信公众号 AI 与科技评测长文写作及排版 Skill（V6.5）。内置双洁净室 MIT 排版皮肤（默认纯黑白灰 R=G=B / 可选石墨浅橙长评）、真图哈希门禁、15 条中文去 AI 味规则、4 套体裁模式卡、标题/封面/正文数字三方对账、1.0x 原速高清 GIF 压制与防白屏双检。触发场景：写公众号评测/教程/评论/拆解长文、去 AI 味审改、Markdown 转一键复制公众号 HTML、检查标题数字对齐。不用于小红书图卡或短视频渲染。
---

# gzh-viral-review-writer

把散落的实测踩坑、截图与笔记，整理成读者愿意划到底、可直接一键粘贴进公众号编辑器的干净长文。

## 一、先选模式卡（按需只读一份）

- 新模型/工具实测评测（默认）：读取 `references/mode_cards/review.md`
- 教程与工作流实操：读取 `references/mode_cards/tutorial.md`
- 行业事件与观点评论：读取 `references/mode_cards/commentary.md`
- 标杆作品与爆款拆解：读取 `references/mode_cards/breakdown.md`

默认采用 **`mono-rgb`（纯黑白灰 `R=G=B`）**、`1,600–2,200` 可见中文字、`40–55` 字主标题、`≤ 220` 字四段开篇钩子、`≤ 4` 个大标题、`6–8` 处 `<u>...</u>` 细黑下划线（普通 `**加粗**` 不自动划线）。若要写 `2,500–3,500+` 字多模型深度横评，切换 `--theme graphite-orange`（`#F4F4F5` 纸面外框 + `#FFFFFF` 白卡 + `#F97316` 橘色下划线）并放宽 `--min-chars 2500 --max-chars 0`。

## 二、不可退让的硬底线

1. **没真图不硬编**：首屏放真实高清原帖/榜单截图，拿不到就诚实留 `[待补真实素材：来源平台 + 画面内容 + 对应论点]`，禁止 HTML/CSS 伪造推文框，禁止虚构数字或评价。
2. **纯中文友好**：英文界面按钮、菜单和报错原文出现时紧跟大白话中文翻译；冷参数先翻译成日常体感（见 `references/sensory_translation.md`）。
3. **去 AI 味硬校验**：按 `references/deai_rules.md` 清掉汇报腔、过渡词、对称排比、空洞形容词和滥用破折号。
4. **双皮肤零损坏交付**：单文件 HTML `≤ 5 MB`，必备 `<meta charset="utf-8">` 与 `viewport`，零外链崩图，支持 Mode A（`<span leaf="">` 一键复制）与 Mode B（纯静态预览）。

## 三、标准工作流（命令按需跑）

1. **核素材指纹与去重**：`python scripts/media_manifest.py img1.png img2.png`
2. **压制 1.0x 原速 GIF（如需动图）**：`python scripts/gif_compress.py demo.mp4 demo.gif --start 00:00:03 --duration 2.5 --width 460 --fps 9 --colors 112`
3. **写稿与去 AI 味自检**：
   `python scripts/zhuque_heuristic_check.py draft.md --title "主标题"`（长评模式加 `--min-chars 2500 --max-chars 0`）
4. **标题 / 封面 / 正文三方对账**：
   `python scripts/check_title_sync.py --title "主标题" --cover "封面大字" --body draft.md`
5. **转公众号内联 HTML + 色域合规校验 + 生成预览页**：
   ```bash
   python scripts/md_to_gzh_html.py draft.md -o section.html --mode copy --theme mono-rgb
   python scripts/validate_gzh_html.py section.html --theme mono-rgb --sop-v4 --rgb-grayscale --strict
   python scripts/wrap_preview.py section.html --title "主标题" -o preview.html
   ```
   切换到长评皮肤时把两处的 `mono-rgb` 改为 `graphite-orange`（去掉 `--rgb-grayscale`）。
6. **静态/浏览器双检验收**：`python scripts/verify_dual_canvas.py preview.html --mode copy`（纯静态嵌入卡用 `--mode canvas`）。

## 四、深入参考（按需读取）

- 去 AI 味 15 条规则：`references/deai_rules.md`
- 15 组冷参数感官翻译：`references/sensory_translation.md`
- 网页聊天窗口直贴版：`dist/gzh-writer-lite.md`
- 双皮肤与排版 Token：`references/gzh_graphite_minimal_tokens.md`
- 复盘与选题增补：`references/writing_postmortems.md`、`references/yuanbao_benchmark_appendix.md`
- 交付核对清单：`references/quality-check.md`
