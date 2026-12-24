# Canvas 防白屏与防裂图铁律（V4.2 工程门禁）

---

## 一、常见白屏与裂图根因

1. 导出富文本使用了 `text/plain` 而非 `text/html`，导致样式与内嵌图丢失。
2. 直接热链海外图床 / `pbs.twimg.com` / 临时签名 URL / 本地路径 `/tmp/...` / 空 `src=""`，被防盗链或 CSP 拦截成裂图。
3. 在纯静态 Canvas 沙盒里误放 `<script>`、`<button>`、`onclick`、`<details>`/`<summary>` 或空属性 `<span leaf="">`。
4. 致命 CSS 导致永久隐藏或裁切：`display:none`、`opacity:0`、`visibility:hidden`、`@container`、`100vh`、`overflow:clip`。
5. 同名覆盖导致浏览器/前端加载旧缓存（迭代版本务必带唯一版本号，如 `_v2.html`、`_v3.html`）。
6. 缺 `<meta charset="utf-8">` 或 `viewport`，导致手机端乱码或溢出。

---

## 二、永久工程铁律

- **全部图片 Base64 内嵌**：静态图压缩至 **`≤ 800px` 宽 JPEG**（`data:image/jpeg;base64,...`），`1.0x` 原速 GIF 控制在 **`0.6–1.1 MB`**（`data:image/gif;base64,...`），最终单文件 HTML **`≤ 5 MB`**（理想 `0.7–3.5 MB`）。
- **零外链、零国内 CDN 热链、零空 `src`**（Mode B 纯静态模式强制）。
- **完整 HTML5 骨架**：独立预览页必须含 `<!DOCTYPE html>`、`<html lang="zh-CN">`、`<meta charset="utf-8">`、`<meta name="viewport" ...>`、`<title>`。
- **磁盘卫生**：压制 GIF 的临时调色板（`palette.png`）与抽帧 PNG 用完即删。

---

## 三、交付前双模式验收

运行随包脚本：
```bash
python scripts/verify_dual_canvas.py path/to/preview.html --mode canvas   # Mode B 纯静态双检
python scripts/verify_dual_canvas.py path/to/preview.html --mode copy     # Mode A 一键复制页双检
```
放行硬标准（桌面 `1280×800` + 手机 `390×844`，`JS=False` 与 `JS=True` 双跑）：
- **`broken === 0`**（全部 Base64 严格解码成功、MIME 与格式一致、`naturalWidth > 0`）
- **`overflow <= 0px`**
- **`console errors === 0`**
- **`chars > 200`**（无白屏）
- 若含 GIF：可逐帧 seek 且 `loop=0`，手机屏间隔播放帧像素差异 `> 1`。
