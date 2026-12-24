# bananapai-gzh-writer

> **微信公众号爆款评测长文写作 × 实测故事化 × 石墨极简双模式预览页 Skill（Skill ID: `gzh-viral-review-writer` · V4.5 · MIT）**

以 `writing_sop_bundle`（V4.2）为主规范、吸收横评/每日选题增补与 `Humanizer-zh` 深层编辑原则，面向 **Agent Skills 开放标准**（兼容 Antigravity / Claude Code / WorkBuddy / Cursor / Codex 等），内置 **7 个原创零依赖脚本**（新增一键 **`md_to_gzh_html.py`** 自动转换器）+ **8 项自动化单测（覆盖全部 7 个脚本）与 GitHub Actions CI**。

![bananapai-gzh-writer V5.0 纯白石墨极简一键复制预览页实测截图](docs/preview_screenshot.png)

---

## 目录骨架（借鉴 `khazix-writer` 分层设计）

```text
gzh-viral-review-writer/
├── SKILL.md                           # 总控入口：触发边界、硬门禁、STEP 0–7 流水线
├── references/
│   ├── content_methodology.md         # 双轨雷达 A/B/C/D 路由 + 标题永久公式 + 禁词清单
│   ├── style_examples.md              # 开头四段式/5句生死线 + 5段情绪过山车 + 体感翻译表 + 四幕密度
│   ├── html_formatting_rules.md       # 纯白底 #FFFFFF 排版规范、5大截图类型、粉底封面规范
│   └── quality-check.md               # 无真图不开工一票否决 + 7 项自检清单 + 核验回执模板
├── scripts/
│   ├── md_to_gzh_html.py              # STEP 5: 一键 Markdown → 纯白石墨极简 HTML（Mode A/B，0 ERROR / 0 WARN）
│   ├── media_manifest.py              # STEP 1: ffprobe 检验 + SHA-256 去重 + 溯源映射表
│   ├── zhuque_heuristic_check.py      # STEP 2–3: 字数门禁 + 禁词/SOP腔 + 朱雀启发式评分 (≤10/100)
│   ├── gif_compress.py                # STEP 4: 两遍 FFmpeg 1.0x 高清 GIF 压制 (0.7–1.1 MB)
│   ├── validate_gzh_html.py           # STEP 5: 公众号 HTML 合规 + V4.0 门禁校验 (0 ERROR / 0 WARN)
│   ├── verify_dual_canvas.py          # STEP 7: Mode A/B 双模式逐 URI Base64 体检 + Playwright 双检
│   └── wrap_preview.py                # STEP 5/7: 生成唯一一键复制预览页 HTML (≤5 MB)
├── examples/
│   └── sample_review.md               # 脱敏实测故事化示范长文
├── tests/
│   └── test_gzh_suite.py              # 零依赖 unittest 自动化校验套件
├── .github/workflows/validate.yml     # CI 自动语法/单测/manifest 门禁
├── assets/
│   └── preview-template.html          # 纯白底「复制到公众号」预览外壳
├── README.md
└── LICENSE                            # MIT
```

## 核心门禁一览

| 门禁 | 目标值 | 校验脚本 |
| :--- | :--- | :--- |
| 无真图不开工 | 首图为真实高热原帖截图，严禁 HTML 伪造推文框；缺图停工汇报 | `media_manifest.py` + 人工 `ViewImage` 核验 |
| 正文可见中文字符 | `2,500–3,500+` | `zhuque_heuristic_check.py` |
| 朱雀启发式去 AI 味评分 | `≤ 10 / 100` | `zhuque_heuristic_check.py` |
| GIF 压制规格 | `1.0x` 原速、`440–480px`、`8–10fps`、`0.7–1.1 MB` | `gif_compress.py` |
| 公众号 HTML 合规 | `0 ERROR / 0 WARNING`，纯白 `#FFFFFF`，全 `<span leaf="">` | `validate_gzh_html.py` |
| 唯一交付预览页 | 单文件 HTML（右上角一键复制），总大小 `≤ 5 MB` | `wrap_preview.py` |

## 安装方式

将整个 `gzh-viral-review-writer/` 目录复制到你的 Agent `skills/` 目录即可（例如 `~/.agents/skills/gzh-viral-review-writer` 或 `.claude/skills/gzh-viral-review-writer`）。

```bash
# 环境要求：Python 3.9+（核心校验脚本零第三方依赖）；GIF/视频检查需本机安装 ffmpeg / ffprobe
python scripts/zhuque_heuristic_check.py draft.md --title "你的标题"
python scripts/validate_gzh_html.py article.html --sop-v4
python scripts/wrap_preview.py article.html --title "主标题" --alt-title "备选标题"
```

## 致谢与合规声明

- Skill 的**分层目录骨架**（`SKILL.md` + `references/content_methodology.md` / `style_examples.md` / `quality-check.md`）受开源项目 [`KKKKhazix/khazix-skills`](https://github.com/KKKKhazix/khazix-skills) 的 `khazix-writer` 启发，所有文案规范、V4.0 门禁、实测故事化方法论与 Python 脚本均为原创编写，遵循 MIT 协议。
- `zhuque_heuristic_check.py` 为基于公开检测维度的**本地启发式近似脚本**，用于发稿前自查，并非腾讯朱雀官方模型，不构成平台检测结果保证。
