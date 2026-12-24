# bananapai-gzh-writer

> **微信公众号科技评测全流程写作与纯黑白灰极简排版引擎（V6.0.0 · 净室 MIT 原创版）**
>
> **纯白底 `#FFFFFF` · 严格 `R=G=B` 纯黑白灰（零偏色/零彩色）· 水印大号章节编号 · 6–8 处纯黑细下划线 · 全大模型通用可复制 Prompt · 10 项终极自检与视觉密度门禁。**

![V6.0.0 纯黑白灰极简公众号预览截图](docs/preview_screenshot.png)

## V6.0.0 核心升级（彻底对齐极简编辑风 + 通用科技评测 SOP）

1. **`prompts/universal_tech_review_prompt.md`**：不依赖任何平台或插件的完整通用 Prompt（复制即可交给 ChatGPT / Claude / DeepSeek / Kimi / Grok）。
2. **`scripts/md_to_gzh_html.py`（净室 MIT 纯黑白灰渲染器）**：
   - 全文颜色严格满足 `R = G = B`（`#FFFFFF` / `#FAFAFA` / `#F2F2F2` / `#E5E5E5` / `#CCCCCC` / `#999999` / `#666666` / `#333333` / `#1A1A1A` / `#000000`）。
   - **`**加粗**`** 回归克制纯黑加粗，不再误刷下划线；仅 **`<u>文字</u>` / `++文字++`** 渲染为纯黑细下划线（全篇精选 `6–8` 处）。
   - **`##` 章节标题**：超大浅灰水印编号（`01 / 02 / 03 / 04`）+ 小号全大写标签 + 纯黑标题 + `1px` 细灰底线（每段 `<p>` 单一字号，防微信编辑器改写）。
   - **`[待补真实素材：...]`**：自动渲染为极简纯灰提示槽位框，绝不伪造假截图。
   - **微信防吞样式**：细线分割线与居中 `— END —` 两侧短线均内置 `<span leaf=""><br></span>`。
   - 零顶部阅读提示条、零文末免责小字、零固定签名模板。
3. **`scripts/validate_gzh_html.py --rgb-grayscale --strict`**：硬校验全篇 `R = G = B` 零偏色、`span[leaf]` 完整包裹、无 `<div>/<script>/<style>/class/grid`、零阅读条/免责小字、大标题 `≤ 4`、下划线 `6–8` 处。
4. **`scripts/zhuque_heuristic_check.py`**：默认对齐 **`1,600–2,200` 可见中文字符**、`40–55` 字标题、开篇 4 段 `≤ 220` 字、对称句式/破折号/虚浮词/清单汇报腔/看图废话/假大空收尾，并自动审计**视觉锚点密度（建议 `110–160` 字/个）**。
5. **其余零依赖工具**：`wrap_preview.py`（纯黑 `#000000`「复制到公众号」按钮预览壳）、`verify_dual_canvas.py`（桌面/手机双端 Base64 + 溢出体检）、`media_manifest.py`（SHA-256 去重）、`gif_compress.py`（`440–480px / 8–10fps / 1.0x` 原速高清 GIF 压制）。

## 快速开始

```bash
# 1. 全门禁自检（字数 1600-2200 / 标题 40-55 / 锚点密度 / 禁词 / AI味）
python scripts/zhuque_heuristic_check.py draft.md --title "你的40-55字主标题" --strict-title-len

# 2. 转纯黑白灰极简公众号 HTML（Mode A: <span leaf="">）
python scripts/md_to_gzh_html.py draft.md --mode copy -o out/section.html

# 3. 严格纯黑白灰 R=G=B + 微信合规校验
python scripts/validate_gzh_html.py out/section.html --sop-v4 --rgb-grayscale --strict

# 4. 包装为唯一纯白底一键复制预览页并做双端体检
python scripts/wrap_preview.py out/section.html --title "你的主标题" -o out/preview.html
python scripts/verify_dual_canvas.py out/preview.html --mode copy
```

## 开源协议

本项目全部代码为净室原创 MIT 实现（未拷贝任何 AGPL 源码），详见 [LICENSE](LICENSE) 与 [ATTRIBUTION.md](ATTRIBUTION.md)。
