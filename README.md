<p align="center">
  <img src="./docs/readme-cover.png" alt="公众号科技评测写作引擎" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v8.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-standard-4B5563?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <strong>中文</strong> · <a href="./README.en.md">English</a> ·
  <a href="#双主题排版对照">双主题对照</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#直接这样用">直接这样用</a> ·
  <a href="#仓库结构">仓库结构</a>
</p>

> 让大模型写公众号科技评测，最容易翻车成三种样子：满屏汇报腔和连接词、没有真图却靠编造撑字数、粘贴进公众号编辑器后样式全乱。这个仓库管的就是从审稿到一键粘贴这几步。

它不依赖任何第三方 Python 包，也没有抄任何 AGPL 排版源码。写完以后跑几个确定性小脚本，就能检查字数、禁词、破折号、数字对账、图片哈希指纹、GIF 体积和微信内联 HTML 兼容性，最后只交给你一份点右上角就能复制走的预览页 HTML。

<p align="center">
  <img src="./docs/workflow_gzh.gif" alt="公众号长文写作与校验流程动画" width="100%">
</p>

## 双主题排版对照

同一份 Markdown 草稿，支持一键切换两套完全洁净室原创的纯白排版皮肤：

| 主题参数 | 适合场景 | 视觉与字数特征 |
| :--- | :--- | :--- |
| `mono-rgb`（默认） | 科技观点、实测评测、快节奏锐评 | 严格纯黑白灰 `R=G=B`、水印编号章节头、`6–8` 处细黑下划线、观点/评测 `900–1,400` 字（硬上限 `1,500`）｜教程 `1,600–2,400` 字 |
| `graphite-orange` | 多模型横向压测、重度深度长评 | `#F4F4F5` 纸面外框 + `677px` 纯白卡 + `#27272A` 深炭表头 + `#F97316` 橘色细下划线，建议 `2,500–3,500+` 字 |

![双主题实拍对照：左为默认纯黑白灰 R=G=B，右为可选石墨浅橙长评](./docs/theme_compare.png)

点开可直接看完整渲染效果的本地预览样例：[`examples/sample_preview.html`](./examples/sample_preview.html)。

## 它到底帮你挡住了哪些坑

- **没真图不瞎编**：拿不到原帖或榜单截图时，留干净的 `[待补真实素材：来源 + 画面 + 论点]` 槽位，不伪造推文框、不虚构测试数据。
- **标题、封面、正文数字对账**：`check_title_sync.py` 会直接核对标题里的数字有没有在正文里落地，防止封面写 8 成、标题写 9 成。
- **15 条去 AI 味规则 + 启发式打分**：清掉零信息连接词、对称排比、虚浮词、汇报标签和滥用破折号，同时检查句长方差、开篇 4 段是否超 `220` 字、视觉锚点密度够不够。
- **冷参数翻译成日常体感**：附带 15 组对照表（例如把低频底噪切除讲成「像楼下空调外机嗡嗡响，一刀切干净」），让普通读者一秒听懂。
- **粘贴进公众号不乱样式**：所有正文文本严格包裹 `<span leaf="">`，空细线内置换行占位防吞样式；还支持不带脚本的纯静态预览模式。

## 快速安装

把这句话直接发给你的 Agent：

```text
帮我安装这个 skill：https://github.com/zhengycsh/bananapai-gzh-writer
```

或者用 `skills` CLI 一行安装：

```bash
npx skills add zhengycsh/bananapai-gzh-writer
```

<details>
<summary><strong>网页聊天窗口直贴版（不装 Skill 也能用）</strong></summary>

打开 [`dist/gzh-writer-lite.md`](./dist/gzh-writer-lite.md)，全选复制里面的指令，贴给 ChatGPT / Claude / DeepSeek / Kimi / Grok 等任意对话窗口，替换底部三个括号里的内容即可。

</details>

## 直接这样用

| 你说 | 会发生什么 |
| :--- | :--- |
| `帮我把这些实测笔记写成公众号评测，走默认纯黑白灰皮肤，最后给我一键复制预览页。` | 选 `review` 模式卡 → 4 段开篇钩子 + 情绪弧线 → 跑去 AI 味与数字对账 → 输出预览页 HTML |
| `这篇是 3000 字多模型横评，切到石墨浅橙皮肤，先帮我检查还有哪些 AI 腔。` | 放宽字数门禁到 `2500+` → 逐项标出禁词与对称句 → 按 `graphite-orange` 渲染并校验 |
| `只帮我审一下这 3 个标题和封面大字对不对账。` | 调用 `check_title_sync.py` 查数字对得上没、产品全称、字数区间与营销禁词 |

手动跑完整本地流水线（零第三方 Python 依赖；压制 GIF 需本机安装 `ffmpeg`）：

```bash
# 1. 去 AI 味与 SOP 全门禁体检
python scripts/zhuque_heuristic_check.py examples/sample_review.md --min-chars 2500 --max-chars 0

# 2. 标题爆款钩子 5 维打分排序 + 标题/封面/正文三方数字对账
python scripts/score_viral_hooks.py --title "1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，实测3步省下8成续费" --cover "1400元账单，只留1个"
python scripts/check_title_sync.py --title "1400元账单打脸后我才懂：普通人根本用不着同时开5个AI会员，实测3步省下8成续费" --cover "1400元账单，只留1个" --body examples/sample_review.md

# 3. 转换为公众号内联 HTML（可换 --theme graphite-orange）
python scripts/md_to_gzh_html.py examples/sample_review.md -o out/sec.html --mode copy --theme mono-rgb
python scripts/validate_gzh_html.py out/sec.html --theme mono-rgb --sop-v4 --rgb-grayscale

# 4. 生成右上角带「复制到公众号」按钮的唯一预览页
python scripts/wrap_preview.py out/sec.html --title "示例预览" -o out/preview.html
python scripts/verify_dual_canvas.py out/preview.html --mode copy
```

## 已合法整合的上游源码（MIT）

| 上游仓库 | 协议 / Commit | 本仓保留路径 | 联合调用入口 |
| :--- | :--- | :--- | :--- |
| [KKKKhazix/human-writing](https://github.com/KKKKhazix/human-writing) | `MIT` · `288297b6c2` | `upstream/human-writing/`（含 `scripts/check_prose.py` 与 `LICENSE`） | `python scripts/run_all_prose_checks.py draft.md` |
| [KKKKhazix/khazix-skills](https://github.com/KKKKhazix/khazix-skills) | `MIT` · `d7d6b2b20e` | `upstream/khazix-writer/`（`khazix-writer/` 与 `LICENSE`） | 写作骨架与风格方法参考 |
| [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) | `MIT` · `f4518a8eab` | `upstream/humanizer-zh/`（规则与 `fixtures/` + `LICENSE`） | 中文去 AI 味对照基线 |
| [JimLiu/baoyu-skills](https://github.com/JimLiu/baoyu-skills) | `MIT` · `bf1ff076e2` | `upstream/baoyu-md-to-html/`（`main.ts` 与 `LICENSE`） | Markdown→HTML 参考实现 |

## 常见问题与边界

**它不管什么？**
- 去 AI 味打分是确定性正则和统计特征检查，不是「反检测承诺」；稿子有没有真实洞察、事实对不对，仍需要本人复核。
- 本仓库不包含任何第三方 AGPL 排版引擎源码，两套皮肤均为洁净室 MIT 原创实现。
- 如果本机没装 `ffmpeg`，`gif_compress.py` 会明确提示跳过；其他全部 Markdown、去 AI 味、对账和 HTML 校验脚本只需 Python 3.9+。

**本地怎么跑全部测试？**
```bash
python -m unittest discover -s tests -v
```

## 仓库结构

<details>
<summary><strong>展开查看完整目录</strong></summary>

```text
bananapai-gzh-writer/
├── SKILL.md
├── VERSION / CHANGELOG.md / LICENSE
├── manifest.json / agents/openai.yaml
├── dist/gzh-writer-lite.md              # 网页聊天窗口直贴版
├── references/
│   ├── mode_cards/                      # 评测 / 教程 / 评论 / 拆解 4 张模式卡
│   ├── deai_rules.md                    # 15 条中文去 AI 味规则
│   ├── sensory_translation.md           # 15 组冷参数感官翻译
│   └── ...                              # 排版 Token、防白屏、复盘与增补参考
├── scripts/
│   ├── md_to_gzh_html.py                # 双主题净室 MIT 内联 HTML 渲染器
│   ├── validate_gzh_html.py             # 微信合规 + 双主题色域门禁
│   ├── zhuque_heuristic_check.py        # 去 AI 味、锚点密度与开篇 4 段自检
│   ├── check_title_sync.py              # 标题 / 封面 / 正文数字三方对账
│   ├── media_manifest.py                # SHA-256 去重与一手 URL 映射
│   ├── gif_compress.py                  # 两遍 FFmpeg 1.0x 原速 GIF 压制
│   ├── wrap_preview.py                  # 唯一一键复制预览页封装
│   └── verify_dual_canvas.py            # 双模式静态与浏览器防白屏体检
├── examples/                            # 长文样例、标题对账样例与双击预览 HTML
├── docs/                                # 封面 SVG、工作流 GIF 与双主题实拍对照
└── tests/                               # 渲染、校验与 20 组去 AI 味回归测试
```

</details>

## 同系列工具与协议

搭配使用：[bananapai-radar](https://github.com/zhengycsh/bananapai-radar)（找选题）· [bananapai-creator-rules](https://github.com/zhengycsh/bananapai-creator-rules)（5 条写作规则与词库）· [bananapai-xhs-cards](https://github.com/zhengycsh/bananapai-xhs-cards)（小红书图卡与 4 尺寸封面）· [bananapai-video-factory](https://github.com/zhengycsh/bananapai-video-factory)（2K 竖屏短视频）· [bananapai-creator-ops](https://github.com/zhengycsh/bananapai-creator-ops)（人设、契约与复盘）。

MIT License · Copyright (c) 2026 zhengycsh。结构与理念参考详见 [ATTRIBUTION.md](./ATTRIBUTION.md)。
