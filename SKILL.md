---
name: gzh-viral-review-writer
description: 微信公众号科技评测与教程 Skill（V9.0 / SOP v3 · 写作与质检解耦版）。把写作（4 条内容铁律 + 整段黄金范本）与排版质检（纯白 #FFFFFF R=G=B + 字数/禁词/HTML 脚本硬校验）彻底拆开，按题材触发商业对比块，去掉幽灵门禁。观点/评测 900–1,400 字（硬上限 1,500），教程 1,600–2,400 字。不用于小红书图卡或短视频渲染。
---

# gzh-viral-review-writer（V9.0 · 写作与质检解耦版）

> **核心设计原则**：别让大模型一边写文章、一边背 22 条 CSS 与回执清单。
> **写作阶段**只专注 4 条内容铁律 + 读整段黄金范本；**下划线、纯白 HTML、字数与禁词校验**全部交给后置 Python 脚本。

## 一、先选模式卡（按需只读一份）

- **新模型 / 工具实测评测**（默认，`900–1,400` 汉字，硬上限 `1,500`）：`references/mode_cards/review.md`
- **零基础教程 / 工具实操**（`1,600–2,400` 汉字）：`references/mode_cards/tutorial.md`
- **科技观点 / 行业评论**（`900–1,400` 汉字，硬上限 `1,500`）：`references/mode_cards/commentary.md`
- **标杆作品与爆款拆解**（`900–1,400` 汉字，硬上限 `1,500`）：`references/mode_cards/breakdown.md`

## 二、写作阶段：只盯这 4 条内容铁律

动笔前先读 `references/style_examples.md`（5 段整段黄金范本），然后**只管这 4 件事**：

1. **1 个反常识主判断**：整篇围绕一个可证伪、普通人听得懂的判断推进，不写面面俱到的说明书。
2. **一手真图与实测证据**：首屏第 1 张必须是主题相关真实高热原帖或官方页面截图（严禁 HTML 伪造推文框）；拿不到真图宁可停工汇报，不编数字、不造对比。
3. **技术参数感官翻译**：遇到指标、CLI、编码术语，先翻译成普通人能看见、听见或感觉到的日常体感（对照表见 `references/sensory_translation.md`）。
4. **大方坦白短板 + 自然收尾**：不演戏、不硬塞咖啡道具或刻意短叹；说完好话也交代真实局限，用普通人能接话的问题收尾。

### 商业 / eCPM 锚点（按题材触发，禁止硬插硬广）

- **工具 / 模型评测 & 教程**：中后段自然嵌入 **1 块工具 / 订阅 / API 成本对比表** 或可抄作业选型清单。
- **行业事件 / 科技观点**：改为嵌入 **1 块「普通人行动清单 / 避坑对照」**，避免中后段突然跳变硬广、割裂读者体感。

## 三、后置质检与排版（全部交给 Python 脚本）

写作初稿完成后，再跑以下**仓内真实存在的确定性脚本**（已移除不存在的 `component_lint.py` 门禁）：

1. **素材指纹与去重**（原图保留自然色，自绘信息图与封面统一纯白 `#FFFFFF`）：
   `python scripts/media_manifest.py img1.png img2.png`
2. **压制 `1.0x` 原速 GIF（如需动图：宽 `440–480px`，`8–10fps`，`0.7–1.1 MB/个`）**：
   `python scripts/gif_compress.py demo.mp4 demo.gif --start 00:00:03 --duration 2.5 --width 460 --fps 9 --colors 112`
3. **双引擎去 AI 味与控字数硬检**（`zhuque_heuristic_check.py` + `upstream/khazix-writer/khazix-writer/scripts/check_prose.py`）：
   - 观点 / 评测：`python scripts/run_all_prose_checks.py draft.md --title "主标题"`（默认 `900–1,400`，硬上限 `1,500`）
   - 零基础教程：`python scripts/zhuque_heuristic_check.py draft.md --title "主标题" --tutorial`（`1,600–2,400`）
4. **标题 / 封面 / 正文数字三方对账**：
   `python scripts/check_title_sync.py --title "主标题" --cover "封面大字" --body draft.md`
5. **纯白极简 HTML 转换、校验与预览**（默认纯白 `#FFFFFF` + 纯黑白灰 `R=G=B`，4–8 处 `<u>` 细黑下划线，零顶部灰框与文末免责小字；总大小 `≤ 5 MB`）：
   ```bash
   python scripts/md_to_gzh_html.py draft.md -o section.html --mode copy --theme mono-rgb
   python scripts/validate_gzh_html.py section.html --theme mono-rgb --sop-v4 --rgb-grayscale --strict
   python scripts/wrap_preview.py section.html --title "主标题" -o preview.html
   ```
6. **双模式零白屏核验**：
   `python scripts/verify_dual_canvas.py preview.html --mode canvas`

*(验收回执写在回复正文里，不塞进 HTML 正文；未运行的脚本如实标注「未运行」，严禁口头宣称通过。)*

## 四、按需参考

- **5 段整段黄金范本**：`references/style_examples.md`
- **完整 SOP v3（查细则用，写作时无需全量加载）**：`references/sop_v3_ecpm_master.md`
- **22 项发布前终极自检与回执模板**：`references/quality-check.md`
- **去 AI 味 / 感官翻译**：`references/deai_rules.md`、`references/sensory_translation.md`
- **纯白底极简排版 Token**：`references/gzh_graphite_minimal_tokens.md`
- **网页直贴精简版**：`dist/gzh-writer-lite.md`
- **上游参考文件**（仅作归档溯源，已改名为 `UPSTREAM_SKILL.ref.md`）：`upstream/`
