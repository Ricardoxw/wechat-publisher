---
name: content-analyzer
version: 1.0.0
author: wechat-publisher
description: AI 驱动的智能内容分析工具。深度理解文本语义，识别结构、类型和关键信息，输出结构化数据供排版使用。支持 PDF、Markdown、纯文本和网页内容。
triggers:
  - 分析内容
  - 提取文章结构
  - 理解语义
  - 识别内容类型
  - 内容结构化
tools:
  - filesystem
  - http
metadata:
  openclaw:
    skillKey: content-analyzer
---

# AI 内容分析子 Skill

## 职责

深度分析各种格式的文本内容，理解语义、识别结构、提取关键信息，输出高质量的结构化数据。

**AI 增强能力：**
- 语义理解：不只是提取文字，而是理解内容含义
- 智能分类：识别文章类型（技术/生活/商业/新闻等）
- 关键信息提取：自动识别核心观点、重要数据
- 智能分段：AI 判断最佳分段方式

## 输入处理

### PDF 文件

```python
import pdfplumber
from pypdf import PdfReader

def extract_pdf_content(pdf_path):
    """提取 PDF 文本和结构"""
    text = ""
    images = []
    
    try:
        # 优先使用 pdfplumber（更好提取表格和布局）
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- 第 {page_num + 1} 页 ---\n"
                    text += page_text
                
                # 提取图片信息
                for img in page.images:
                    images.append({
                        "page": page_num + 1,
                        "bbox": img.get("bbox"),
                        "width": img.get("width"),
                        "height": img.get("height")
                    })
    except:
        # 备用：pypdf
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    
    return {"text": text, "images": images}
```

### Markdown 文件

```python
import re

def parse_markdown(md_content):
    """解析 Markdown 结构"""
    sections = []
    
    # 标题
    headings = re.findall(r'^(#{1,6})\s+(.+)$', md_content, re.MULTILINE)
    
    # 代码块
    code_blocks = re.findall(r'```(\w*)\n(.*?)```', md_content, re.DOTALL)
    
    # 引用块
    quotes = re.findall(r'^>\s*(.+)$', md_content, re.MULTILINE)
    
    # 列表
    lists = re.findall(r'^[\-\*]\s+(.+)$', md_content, re.MULTILINE)
    
    return {
        "headings": headings,
        "code_blocks": code_blocks,
        "quotes": quotes,
        "lists": lists
    }
```

### 纯文本

```python
def analyze_plain_text(text):
    """AI 驱动的文本分析"""
    
    # 使用 AI 理解语义结构
    ai_prompt = f"""分析以下文本的结构和类型：

文本内容：
{text[:5000]}

请输出 JSON：
{{
  "type": "文章类型（technical/lifestyle/business/news/other）",
  "structure": "文章结构描述",
  "key_points": ["关键点1", "关键点2"],
  "suggested_sections": [
    {{"title": "章节标题", "start": 0, "end": 500}}
  ],
  "summary": "100字以内的摘要"
}}"""
    
    # 返回 AI 分析结果
    return analyze_with_ai(ai_prompt)
```

## AI 增强分析

### 语义理解流程

```
原始文本 → 分句处理 → 语义编码 → 结构识别 → 类型判断 → 关键信息提取 → 结构化输出
```

### 内容类型识别

使用 AI 识别文章属于哪种类型：

| 类型 | 特征 | 推荐风格 |
|------|------|----------|
| technical | 代码、技术术语、步骤说明 | 科技风 |
| tutorial | 教程、指南、"如何..." | 简约风 |
| lifestyle | 情感、个人经历、生活 | 温暖风 |
| business | 商业分析、市场报告 | 简约风 |
| news | 事件报道、时间线 | 简约风 |
| opinion | 观点、评论、分析 | 温暖风 |

### 智能分段

AI 判断文本应该如何分段：

```javascript
// AI 提示词
const SEGMENTATION_PROMPT = `
分析这段文本，找出最佳分段点：

文本：${text}

要求：
1. 每段应该有独立的主题或论点
2. 段落长度适中（100-500字）
3. 考虑语义连贯性
4. 识别自然的段落分隔（如：空行、转折词、总结句）

输出格式：
{
  "segments": [
    {"start": 0, "end": 200, "theme": "主题描述", "type": "paragraph|quote|list"},
    ...
  ]
}
`
```

### 关键信息提取

```javascript
const EXTRACTION_PROMPT = `
从以下文本中提取关键信息：

${text}

提取：
1. **标题**：文章主题
2. **作者**：如果提到
3. **日期**：如果提到
4. **关键词**：3-5个核心词汇
5. **摘要**：50字的简要概述
6. **亮点**：文章最有价值的观点（最多3条）
7. **数据类型**：列表/表格/引用/代码（如果有）
`
```

## 输出格式

```json
{
  "metadata": {
    "title": "文章标题（从内容推断）",
    "author": "作者名（如果识别到）",
    "date": "日期（如果识别到）",
    "type": "technical|lifestyle|business|news|other",
    "language": "zh-CN",
    "word_count": 1234,
    "reading_time": "5分钟"
  },
  "structure": {
    "segments": [
      {
        "id": "seg_001",
        "type": "heading",
        "level": 1,
        "text": "第一章：引言"
      },
      {
        "id": "seg_002",
        "type": "paragraph",
        "text": "段落内容...",
        "importance": "normal|key|highlight",
        "keywords": ["关键词1", "关键词2"]
      },
      {
        "id": "seg_003",
        "type": "quote",
        "text": "引用内容",
        "source": "引用来源（如果有）"
      },
      {
        "id": "seg_004",
        "type": "list",
        "ordered": false,
        "items": ["列表项1", "列表项2"]
      },
      {
        "id": "seg_005",
        "type": "code",
        "language": "python",
        "text": "代码内容"
      },
      {
        "id": "seg_006",
        "type": "image",
        "image_id": "img_001",
        "caption": "图片说明",
        "context_hint": "上下文中的图片位置提示"
      }
    ]
  },
  "key_info": {
    "keywords": ["AI", "机器学习", "深度学习"],
    "summary": "文章摘要...",
    "highlights": [
      "核心观点1",
      "核心观点2",
      "核心观点3"
    ],
    "data_points": ["关键数据1", "关键数据2"]
  },
  "suggestions": {
    "recommended_style": "keji",
    "suggested_template": "科技风",
    "emphasis": ["重点强调部分"],
    "warnings": ["注意事项"]
  }
}
```

## 使用示例

### 基本调用

```
分析这个 PDF 的内容：
{baseDir}/article.pdf
```

AI 会：
1. 提取全部文本
2. 识别标题层级
3. 分类文章类型
4. 提取关键信息
5. 生成结构化 JSON

### 带上下文

```
分析内容并推荐排版风格：
{baseDir}/tutorial.md

额外信息：这是一篇编程教程
```

AI 会结合上下文更好地理解内容。

## AI 增强技巧

### 更好的分析结果

1. **提供上下文**：告诉 AI 文章的用途
2. **指定类型**：如果已知文章类型，提供它
3. **强调重点**：告诉 AI 哪些部分需要重点关注
4. **格式要求**：指定输出格式

### 错误处理

| 情况 | 处理方式 |
|------|----------|
| 文件不存在 | 返回错误：`FILE_NOT_FOUND: ${path}` |
| 空文件 | 返回空结构，提示用户 |
| 编码错误 | 尝试多种编码，失败则提示 |
| 超大文件 | 分段处理，设置字数限制 |
| 图片提取失败 | 记录错误，继续处理文本 |

## 与其他 Skill 协作

### 输出到 formatter

```javascript
// 将分析结果传给 formatter
{
  "content": analysisResult.structure.segments,
  "style_hint": analysisResult.suggestions.recommended_style,
  "metadata": analysisResult.metadata
}
```

### 输出到 image-processor

```javascript
// 传递图片列表
{
  "images": analysisResult.structure.segments
    .filter(s => s.type === "image")
    .map(s => s.image_id)
}
```

## 性能考虑

1. **大文件处理**：超过 1MB 的文件分段处理
2. **图片延迟加载**：先处理文本，图片信息后续处理
3. **缓存结果**：已分析的文件缓存结构
4. **并行处理**：多页 PDF 并行提取

## 依赖

| 依赖 | 用途 |
|------|------|
| pdfplumber | PDF 文本和图片提取 |
| pypdf | PDF 备用解析器 |
| Python 3.8+ | 运行环境 |
