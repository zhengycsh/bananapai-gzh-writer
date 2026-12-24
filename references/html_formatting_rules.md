# 公众号纯白底排版与视觉规范（html_formatting_rules.md）

---

## 一、全局视觉基调（不可违背）

- **唯一底色**：纯白 `#FFFFFF`，**严禁黑底/暗底**（代码块仅允许局部小面积浅灰或必要时使用）。
- **正文字号与行高**：`font-size:15px;line-height:1.8;color:#27272A;letter-spacing:0.4px;`
- **段落间距**：`margin:0 0 18px 0;`
- **重点下划线**：每段 `1–2` 处，样式固定 `border-bottom:2px solid #52525B;`（不要满屏涂荧光色）。
- **标签铁律**：
  - 根容器为纯 `<section style="background:#FFFFFF;...">`，**不要**放 `<!DOCTYPE>` / `<html>` / `<head>` / `<body>` / `<style>` / `<script>` / `<div>` / `class=` / `id=`。
  - 所有可见中文文本必须包裹在 `<span leaf="">...</span>` 内。
  - 正文统一使用**全角中文标点**与弯引号 `“”‘’`（代码块、URL、英文专名内除外）。
  - 文末使用 `1px` 浅灰分割线（`border-top:1px solid #E4E4E7`）+ 居中 `END`。

---

## 二、首屏与放图布局

1. **首行视觉钩子**：最强视觉或视频模型原生 `1.0x` 高清 GIF 置顶第一行。
2. **第二屏锚点**：紧接真实英文榜单 / 多模型对比原图 + 1–2 句中文直译核心反差。
3. **移动端单列竖排**：**一行一张大图**（`width:100%;height:auto;display:block;border-radius:6px;`），严禁把信息密图硬塞成两列缩略图。
4. **严禁伪造**：严禁使用 HTML/CSS 绘制伪造推文框、伪造聊天记录或伪造榜单卡。

### 实测截图 5 大类型
1. 官方 / 榜单权威证据原帖截图
2. 真实翻车与尴尬近景特写
3. 旧稿 vs 新稿上下直放打脸对比
4. 运行耗时 / 体积 / 成本真实凭据
5. 成片高光帧与原生视频 / GIF

---

## 三、常用内联组件片段

### 1. 正文段落 + 重点下划线
```html
<p style="margin:0 0 18px 0;font-size:15px;line-height:1.8;color:#27272A;letter-spacing:0.4px;"><span leaf="">点开渲染结果那一秒，我整个人直接愣住了，</span><span leaf="" style="border-bottom:2px solid #52525B;padding-bottom:1px;font-weight:600;">这不就是个会动的 PPT 吗？</span></p>
```

### 2. 图片 / GIF 容器 + 溯源图注
```html
<section style="margin:18px 0 8px 0;"><img src="https://example.com/demo.gif" alt="实测原速动图" style="width:100%;height:auto;display:block;border-radius:6px;" /></section>
<p style="margin:0 0 18px 0;font-size:12px;line-height:1.6;color:#71717A;text-align:center;"><span leaf="">图注：1.0x 原速实录，来源为官方演示原片。</span></p>
```

### 3. 文末分割线 + END
```html
<section style="margin:36px 0 12px 0;border-top:1px solid #E4E4E7;"></section>
<p style="margin:0;text-align:center;font-size:12px;letter-spacing:3px;color:#A1A1AA;"><span leaf="">END</span></p>
```

---

## 四、GIF 压制参数规范（STEP 4）

- 片段数量：`3–4` 段，每段黄金 `2–3s`，保持 **`1.0x` 原生倍速**。
- 编码方案：两遍 FFmpeg（`palettegen` `96–128` 色、`stats_mode=diff`；`paletteuse` `bayer` 抖动、`diff_mode=rectangle`）。
- 尺寸帧率：宽 `440–480px`，`8–10fps`，缩放 `flags=lanczos`。
- 单张体积：**`0.7–1.1 MB`**。

---

## 五、封面规格（STEP 6）

- 背景色：**`#CE556C` 粉底四边羽化、无边框**。
- 文案结构：**三行高对比大字**，数字必须与标题及首屏严格对账。
- 尺寸：默认 **`900×383`** 主封面，按需衍生 `200×200`、`1080×1260`、`1080×1920`。
