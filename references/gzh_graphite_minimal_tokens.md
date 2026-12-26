# 纯白极简排版规范（SOP v3 · Exact Design Tokens）

> **强制纯白底铁律**：以 `isjiamu/gzh-design-skill`（`theme-graphite-minimal`）为基底，并强制执行 4 条个人硬覆写：**文章 HTML 背景色与所有自绘/生成配图、信息图、图表、封面背景色必须 100% 强制纯白 `#FFFFFF`**。严禁纯黑/深色底、严禁暖白 `#F6F5F1`、严禁浅灰/珍珠白 `#F5F5F7`、严禁外框灰 `#F4F4F5`、严禁粉底 `#CE556C`、严禁橘色 `#F97316` 与任何彩色文字（真实实拍原图与第三方原帖截图保留自然原色）。

---

## 一、4 条个人硬覆写（优先级高于默认主题）

| 覆写项 | 强制规则 |
| :--- | :--- |
| **覆写 01 · 强制纯白底 `#FFFFFF`** | HTML 外壳与正文容器、所有自绘/生成配图、信息图、图表、封面背景 100% `#FFFFFF`（实拍与原帖保留自然原色）。 |
| **覆写 02 · 纯黑白灰 `R=G=B`** | 所有文字、标题、下划线、边框、表头严格纯黑白灰 `R=G=B`（0 彩色文字）。 |
| **覆写 03 · 细黑下划线 6–8 处** | 全文纯黑细下划线克制控制在 `6–8` 处，适度加粗，不滥用。 |
| **覆写 04 · 零干扰头尾** | 彻底去掉顶部灰框提示条（如「本文预计阅读 X 分钟」）与文末免责/核验小字；文末 `1px` 分割线 + `END`。 |

---

## 二、精确 Design Tokens（纯白底 `#FFFFFF` × `R=G=B`）

| 区域 / 元素 | 精确 CSS 属性 |
| :--- | :--- |
| 外层背景 (`body`) | `background:#FFFFFF;` |
| 正文容器 | `max-width:677px;margin:0 auto;padding:24px 16px 48px;background:#FFFFFF;` |
| 字体栈 | `-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif` |
| 主标题 (`h1`) | `font-size:22px;font-weight:800;line-height:1.38;color:#111111;margin:0 0 12px;` |
| 正文段落 | `font-size:15px;line-height:1.8;color:#333333;letter-spacing:0.3px;text-align:justify;margin:0 0 18px;` |
| **纯黑细下划线** | `border-bottom:1.5px solid #111111;font-weight:600;color:#111111;`（全文 `6–8` 处） |
| 对比表格表头 | `background:#111111;color:#FFFFFF;font-weight:700;padding:8px;text-align:left;` |
| 细线分隔 / 表格边框 | `1px solid #E5E5E5` |
| 结尾 `END` | `64px × 1px #E5E5E5` 分割线 + `END`（`11px/letter-spacing:4px/#999999`） |

---

## 三、封面图与文内信息图新视觉铁律

| 视觉类型 | 强制规格与禁令 |
| :--- | :--- |
| **封面图（永久硬规则）** | 必须使用与标题相关的**真实人物实拍 / 官方头像合成在纯白底 `#FFFFFF` 上**（**禁用纯排版细线字卡做封面**）；主图 `900×383`，按需衍生 `200×200 / 1080×1260 / 1080×1920`；数字与标题/首屏对账。 |
| **文内信息图（永久硬规则）** | 统一 **100% 扁平纯白 `#FFFFFF` 瑞士细线网格风**（禁用液态玻璃、阴影、彩虹胶囊）；标题左对齐，**严禁在标题左侧摆放容易引起误解的孤立大号装饰数字**。 |
| **已淘汰方案** | 旧版暖白 `#F6F5F1`、浅灰 `#F5F5F7`、粉底 `#CE556C`、橘色 `#F97316` 与旧版「17px / 1.6x / 黑块标题」均已淘汰。 |
