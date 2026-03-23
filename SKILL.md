---
name: wechat-publisher
version: 1.0.0
author: wechat-publisher
description: 微信公众号文章智能排版与发布工具。支持 PDF/Markdown/纯文本输入，AI 驱动的语义分析和风格匹配，自动生成精美排版并可选推送到公众号草稿箱。
triggers:
  - 微信公众号排版
  - 公众号文章发布
  - PDF转公众号
  - 微信推文排版
  - wechat publish
  - 帮我排版公众号
  - 这篇文章发布
  - 用XX风格排版
tools:
  - filesystem
  - http
  - browser
metadata:
  openclaw:
    requires:
      config:
        - WECHAT_APP_ID
        - WECHAT_APP_SECRET
    primaryEnv: WECHAT_APP_ID
    skillKey: wechat-publisher
---

# 微信公众号智能排版与发布工具

## 概述

这是一个 **AI 驱动的多 Agent 协作** 微信公众号排版系统，灵感来自 OpenClaw 的 multi-skill 架构。

**核心能力：**
- 接收 PDF、Markdown、纯文本或微信链接作为输入
- AI 语义分析：理解内容结构、提取关键信息、智能分段
- AI 风格匹配：从参考链接学习风格或根据内容类型自动推荐
- 智能排版：生成精美、响应式的微信公众号兼容 HTML
- 可选推送到公众号草稿箱

## 架构设计

```
用户输入 → [wechat-publisher 主 Skill]
                    ↓
            意图分析 + 任务分解
                    ↓
    ┌───────────────┼───────────────┐
    ↓               ↓               ↓
[content-     [style-         [image-
 analyzer]     extractor]      processor]
    ↓               ↓               ↓
    └───────────────┼───────────────┘
                    ↓
            [formatter]
                    ↓
            最终 HTML + 预览
                    ↓
            [publisher] (可选)
```

## 工作流程

### 阶段 1：输入理解

当用户说：
- "帮我排版这篇 PDF"
- "用科技风发布这篇文章"
- "按这个链接的风格排版"

系统会：
1. 识别输入类型（PDF/文本/链接）
2. 识别排版意图（固定模板/自定义/参考链接）
3. 提取关键参数（标题、作者、风格偏好）

### 阶段 2：并行处理（子 Skill 调用）

使用 `sessions_spawn` 启动子 Agent：

```javascript
// 启动内容分析
sessions_spawn({
  instruction: `分析 ${inputPath} 的内容结构：
    1. 提取文本内容和语义结构
    2. 识别标题层级、段落、引用、列表、代码块
    3. 提取关键词和摘要
    4. 识别内容类型（技术/生活/商业等）
    输出结构化 JSON。`,
  skills: ["content-analyzer"],
  model: "fast"
})

// 启动风格提取
sessions_spawn({
  instruction: `提取排版风格：
    类型: ${styleType}
    ${styleType === 'link' ? `URL: ${styleUrl}` : ''}
    ${styleType === 'template' ? `模板: ${templateName}` : ''}
    ${styleType === 'custom' ? `要求: ${customStyle}` : ''}
    输出标准化 CSS JSON。`,
  skills: ["style-extractor"],
  model: "fast"
})

// 启动图片处理
sessions_spawn({
  instruction: `处理文章图片：
    输入文件: ${inputPath}
    1. 从 PDF 提取图片
    2. 压缩优化到合适大小
    3. 生成图片位置映射
    输出处理结果 JSON。`,
  skills: ["image-processor"],
  model: "fast"
})
```

### 阶段 3：智能排版

接收子 Agent 的结果，调用 formatter 生成最终 HTML：

```javascript
// 调用 formatter skill 生成 HTML
sessions_spawn({
  instruction: `生成最终 HTML：
    内容: ${contentJson}
    样式: ${styleJson}
    图片: ${imageJson}
    生成完整的微信公众号兼容 HTML。`,
  skills: ["formatter"],
  model: "fast"
})
```

### 阶段 4：发布（可选）

如果用户要求发布：

```javascript
sessions_spawn({
  instruction: `发布到公众号草稿箱：
    标题: ${title}
    作者: ${author}
    内容: ${htmlContent}
    使用 WECHAT_APP_ID 和 WECHAT_APP_SECRET 认证。`,
  skills: ["publisher"],
  model: "fast"
})
```

## 输入类型支持

| 类型 | 扩展名 | 处理方式 |
|------|--------|----------|
| PDF 文件 | .pdf | AI 内容提取 + 图片处理 |
| Markdown | .md, .markdown | AI 结构解析 |
| 微信公众号链接 | mp.weixin.qq.com/* | AI 风格学习 |
| 普通网页 | *.html, *.htm | AI 风格迁移 |
| 纯文本 | .txt | AI 语义分段 |

## 排版风格

### 预设模板（3种）

1. **简约风 (jianyue)**
   - 适用：深度文章、资讯、正式内容
   - 特点：简洁留白、无装饰、专注内容

2. **科技风 (keji)**
   - 适用：技术文章、评测、数码
   - 特点：深色标题块、蓝色点缀、圆角卡片

3. **温暖风 (wennuan)**
   - 适用：生活随笔、情感、美食旅行
   - 特点：暖色调、宋体字、柔和间距

### AI 智能匹配

根据内容类型自动推荐：
- 检测到代码 → 推荐科技风
- 检测到情感词汇 → 推荐温暖风
- 检测到新闻结构 → 推荐简约风

### 自定义指令

支持自然语言：
- "标题用红色，24px"
- "正文灰色，行距大一点"
- "重点部分加粗标注"

## 输出格式

生成的 HTML 包含：
- 完整 `<style>` 标签（内联优先）
- 语义化 HTML 标签
- 优化过的 `<img>` 标签
- 响应式设计（适配手机端）
- 预估阅读时长

## 配置要求

### 方式一：OpenClaw 配置（推荐）

在 `~/.openclaw/openclaw.json` 中配置：

```json
{
  "skills": {
    "entries": {
      "wechat-publisher": {
        "enabled": true,
        "env": {
          "WECHAT_APP_ID": "wx1234567890",
          "WECHAT_APP_SECRET": "your_secret_here"
        }
      }
    }
  }
}
```

### 方式二：环境变量

```bash
export WECHAT_APP_ID=wx1234567890
export WECHAT_APP_SECRET=your_secret_here
```

### 方式三：配置文件

在 skill 目录创建 `config.json`：

```json
{
  "app_id": "wx1234567890",
  "app_secret": "your_secret_here"
}
```

## 子 Skill 列表

| Skill | 职责 |
|-------|------|
| [content-analyzer](skills/content-analyzer/) | AI 内容分析与提取 |
| [style-extractor](skills/style-extractor/) | AI 风格分析与提取 |
| [image-processor](skills/image-processor/) | 图片提取与优化 |
| [formatter](skills/formatter/) | HTML 智能生成 |
| [publisher](skills/publisher/) | 微信草稿箱发布 |

## 错误处理

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 40001 | access_token 无效 | 检查 AppID 和 AppSecret |
| 40013 | AppID 无效 | 确认公众号已认证 |
| 44002 | 内容为空 | 检查输入文件 |
| 44004 | 标题为空 | 提供 --title 参数 |
| FILE_NOT_FOUND | 文件不存在 | 检查文件路径 |

## 使用示例

### 基础排版
```
用户: 帮我排版这篇 PDF
AI: 正在分析内容并排版...
结果: 生成精美的 HTML 内容
```

### 带风格要求
```
用户: 用科技风排版这个文件
AI: 检测到技术内容，选择科技风模板
结果: 生成科技风格的 HTML
```

### 参考链接
```
用户: 按这个链接的风格排版：https://mp.weixin.qq.com/s/xxx
AI: 正在分析参考链接的风格...
结果: 生成匹配该风格的 HTML
```

### 发布到草稿箱
```
用户: 帮我排版并发布到公众号
AI: 排版完成，正在推送到草稿箱...
结果: ✅ 已成功推送到草稿箱
```

## 安装到 OpenClaw

```bash
# 方式一：从 ClawHub 安装（未来）
openclaw skills install wechat-publisher

# 方式二：手动安装
cp -r wechat-publisher ~/.openclaw/skills/

# 方式三：安装到工作区
mkdir -p /skills
cp -r wechat-publisher /skills/
```

## 依赖工具

| 工具 | 用途 | 必需 |
|------|------|------|
| filesystem | 读写文件 | 是 |
| http | 调用微信 API | 是 |
| browser | 抓取参考链接 | 推荐 |
| python | PDF 处理 | 推荐 |

## 可执行代码

本项目包含完整的 Python 实现，可独立运行：

```
wechat-publisher/
├── cli.py                 # 命令行入口
├── src/
│   ├── __init__.py       # 包初始化
│   ├── wechat_api.py     # 微信 API 封装
│   ├── pdf_processor.py  # PDF/Markdown 处理
│   └── formatter.py      # 排版引擎
├── requirements.txt      # Python 依赖
└── config.example.json   # 配置示例
```

### 安装

```bash
pip install -r requirements.txt
```

### CLI 使用

```bash
# 排版 PDF
python cli.py format article.pdf -o output.html --template 科技风

# 发布到草稿箱
python cli.py publish article.pdf --title "标题" --app-id wx1234567890

# 列出模板
python cli.py list-templates
```

### 模块调用

```python
from src import PDFProcessor, Formatter, create_publisher

# 处理 PDF
processor = PDFProcessor()
content = processor.extract_all("article.pdf")

# 排版
formatter = Formatter("科技风")
html = formatter.format(content.segments)

# 发布
publisher = create_publisher(app_id="wx...", app_secret="...")
result = publisher.create_draft(title="标题", content=html)
```

## AI Agent 使用指南

当用户请求排版或发布时，AI Agent 应：

1. **调用 Python 模块**处理文件（通过 Shell 工具执行 `python cli.py`）
2. **使用 filesystem 工具**读取/写入文件
3. **使用 http 工具**直接调用微信 API（备用方案）
4. **使用 browser 工具**抓取参考链接的风格

## 浏览器自动化模式

除了 API 模式，还支持**浏览器自动化模式**，无需 AppID/AppSecret，直接扫码登录。

### 安装依赖

```bash
pip install playwright
playwright install chromium
```

### 使用流程

```bash
# 1. 扫码登录（只需执行一次）
python cli.py browser-login

# 2. 发布草稿
python cli.py browser-publish article.pdf --title "文章标题"
```

### 模块调用

```python
from src.browser_publisher import SyncBrowserPublisher

# 登录
publisher = SyncBrowserPublisher(headless=False)
publisher.login()

# 创建草稿
result = publisher.create_draft(
    title="文章标题",
    content=html_content,
    author="作者",
    digest="摘要"
)
```

### Cookies 持久化

登录后 Cookies 会自动保存到 `.wechat_cookies.json`，下次运行无需重新扫码（Cookies 有效期约 7 天）。

### 注意事项

- 微信有反爬机制，建议操作间隔 > 10 秒
- Cookies 会过期，过期后需重新扫码
- 敏感操作（如发布）可能被微信拦截
- 建议使用 `--headless` 模式在服务器运行
