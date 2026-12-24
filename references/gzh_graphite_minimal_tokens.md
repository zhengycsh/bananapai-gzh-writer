# 石墨极简排版规范（Exact Design Tokens · 主规范 V4.2）

> 核心美学：**纯白底 `#FFFFFF`、极浅冷灰外框 `#F4F4F5`、细石墨线框 `#E4E4E7`、炭黑正文 `#27272A / #52525B`、单点亮橘下划线 `#F97316` 抓眼球。严禁大块黑底或暗色外壳。**

---

## 一、精确 Design Tokens

| 区域 / 元素 | 精确 CSS 属性 | 用途 |
| :--- | :--- | :--- |
| 外层背景 (`body`) | `background:#F4F4F5;` | 极浅冷灰衬底，凸显纯白正文卡 |
| 正文容器 | `max-width:677px;margin:20px auto 52px;padding:0 10px;` | 微信公众号标准 PC 预览宽 |
| 正文白卡 | `background:#FFFFFF;border:1px solid #E4E4E7;padding:26px 14px 40px;` | 清爽白纸感 |
| 顶部工具条（仅 Mode A） | `position:sticky;top:0;background:#FFFFFF;border-bottom:1px solid #E4E4E7;padding:10px 18px;` | 右上角「复制到公众号」按钮 |
| 字体栈 | `-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif` | 原生无衬线中文 |
| 主标题 (`h1`) | `font-size:22px;font-weight:800;line-height:1.38;color:#27272A;letter-spacing:0.2px;margin:0 0 10px;` | 首屏强识别 |
| `原创` 徽章 | `display:inline-block;background:#F4F4F5;color:#52525B;font-size:11px;padding:1px 6px;margin-right:8px;border-radius:2px;` | 配栏目名与日期 |
| 开头钩子正文 | `font-size:15px;line-height:1.8;color:#27272A;letter-spacing:0.3px;margin:0 0 18px;` | 比常规段略深，压住首屏 |
| 常规段落 | `font-size:15px;line-height:1.8;color:#52525B;letter-spacing:0.3px;text-align:justify;margin:0 0 22px;` | 舒适手机阅读 |
| **橘色重点下划线** | `border-bottom:2px solid #F97316;font-weight:700;color:#27272A;` | **全文最稀缺锚点**，仅标最狠数字与尾句金句 |
| 石墨重点下划线 | `border-bottom:2px solid #52525B;font-weight:600;color:#27272A;` | 每段最多 1–2 处关键转折 |
| 行内代码/模型胶囊 | `background:#F4F4F5;color:#27272A;padding:2px 6px;border-radius:4px;font-family:"SF Mono",Consolas,monospace;font-size:13.5px;` | 模型名或短参数 |
| `NOTE` 核验/踩坑框 | `background:#FAFAFA;border-top:2px solid #27272A;padding:16px 20px;margin:0 0 22px;` | 标签 `NOTE`：`11px/#A1A1AA/letter-spacing:2px` |
| 左侧 `3px` 引用 | `border-left:3px solid #52525B;padding:14px 0 14px 22px;margin:0 0 24px;` | `16px/700/#27272A/1.7` |
| 对比表格表头 | `background:#27272A;color:#FFFFFF;font-weight:700;padding:8px;text-align:left;` | 表格 `13px/1.55`，隔行 `#FAFAFA` |
| `1–4` 步骤徽章 | `22×22px` 圆形 `#27272A` 白字 | 实操步骤清单 |
| 结尾 `END` | `64px × 1px #E4E4E7` 分割线 + `END`（`11px/letter-spacing:4px/#A1A1AA`） | 干净收口 |

---

## 二、两种交付模式严格区分

| 模式 | 适用场景 | `<span leaf="">` | `<script>` / `<button>` | 图片方式 |
| :--- | :--- | :---: | :---: | :--- |
| **Mode A · 独立一键复制预览页** | 粘贴进微信公众平台后台 | **必加**（包裹全部中文文本） | 仅存在于预览外壳 `.topbar` 中 | Base64 或 HTTP 200 官方图，总体积 `≤ 5 MB` |
| **Mode B · 纯静态 Canvas 卡片** | 嵌框/聊天内只读预览卡片，防白屏 | **严禁** | **严禁**（零 JS/按钮/details） | **100% Base64 内嵌**（`≤800px` JPEG + GIF），零外链，总体积 `≤ 5 MB` |

---

## 三、核心组件速查

1. **三列「本文看点」极简目录卡**（浅灰 `#FAFAFA` + 顶部 `1px solid #E4E4E7`）
2. **水印大数字章节头**（`01–04 / ∞`，`48px / font-weight:900 / #E4E4E7` + 英文小眉题）
3. **两列 KPI 线框卡**（`32px / 900 / #27272A`）
4. **对比表格**（`#27272A` 表头，仅在允许纯兼容时用 `<table>` 排双图并排）
5. **`1–4` 圆形步骤徽章 + `NOTE` 核验框 + `END` 分隔线**

*(注：本规范为独立原创 CSS Token 文档，如需开源 MIT 分发，请勿直接拷贝 AGPL-3.0 仓库 `gzh-design-skill` 源代码。)*
