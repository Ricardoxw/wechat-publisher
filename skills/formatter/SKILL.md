---
name: formatter
version: 1.0.0
author: wechat-publisher
description: AI 驱动的智能 HTML 生成工具。结合结构化内容和样式规则，生成精美的微信公众号兼容 HTML。支持语义化标签、响应式设计、SEO 优化和微信特性支持。
triggers:
  - 生成 HTML
  - 排版输出
  - 微信公众号 HTML
  - 文章排版
  - 格式化
tools:
  - filesystem
metadata:
  openclaw:
    skillKey: formatter
---

# AI 排版生成子 Skill

## 职责

将结构化的内容数据和样式规则智能组合，生成精美的微信公众号兼容 HTML。

**AI 增强能力：**
- 语义优化：选择最合适的 HTML 标签
- 智能插入：自动添加图片、分割线等
- SEO 优化：生成搜索引擎友好的结构
- 微信适配：确保微信编辑器兼容性
- 可访问性：添加 alt、语义化标签

## 输入数据

### 内容结构（来自 content-analyzer）

```json
{
  "metadata": {
    "title": "文章标题",
    "author": "作者",
    "type": "technical",
    "word_count": 1234
  },
  "structure": {
    "segments": [
      {
        "id": "seg_001",
        "type": "heading",
        "level": 1,
        "text": "第一章"
      },
      {
        "id": "seg_002",
        "type": "paragraph",
        "text": "正文内容...",
        "importance": "normal"
      }
    ]
  },
  "key_info": {
    "keywords": ["AI", "机器学习"],
    "summary": "摘要",
    "highlights": ["亮点1", "亮点2"]
  }
}
```

### 样式规则（来自 style-extractor）

```json
{
  "title": { "fontSize": "20px", "color": "#333" },
  "body": { "fontSize": "16px", "lineHeight": "1.8" },
  "image": { "maxWidth": "100%", "margin": "16px auto" },
  "source": "template:keji"
}
```

### 图片数据（来自 image-processor）

```json
{
  "images": [
    {
      "id": "img_001",
      "path": "optimized/img1.jpg",
      "caption": "图片说明",
      "position": "after:seg_003"
    }
  ]
}
```

## AI 增强生成

### 智能标签选择

```javascript
const TAG_SELECTION_PROMPT = `
根据内容特征，选择最合适的 HTML 标签：

内容片段：${segment_text}
片段类型：${segment_type}
上下文：${context}

可选标签：
- h1/h2/h3: 标题（根据级别选择）
- p: 段落
- blockquote: 引用
- pre/code: 代码
- ul/ol: 列表
- section: 章节
- figure/figcaption: 图片和说明
- aside: 侧边内容

考虑因素：
1. 语义正确性
2. SEO 优化
3. 微信兼容性
4. 可访问性

输出：
{
  "tag": "建议的标签",
  "attributes": { "class": "xxx" },
  "reason": "选择理由"
}
`
```

### 智能内容增强

```javascript
const CONTENT_ENHANCEMENT_PROMPT = `
分析以下内容，决定是否需要增强：

内容：${content}

可能的增强：
1. 添加分割线（章节之间）
2. 添加高亮（重点内容）
3. 添加引用样式（重要观点）
4. 添加注释（代码解释）
5. 添加摘要（文章开头）

增强决策：
{
  "add_divider": true/false,
  "add_highlight": ["需要高亮的片段"],
  "add_quote_style": true/false,
  "add_summary": true/false,
  "reasoning": "决策理由"
}
`
```

## HTML 生成模板

### 基础结构

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        {css}
    </style>
</head>
<body>
    {content}
</body>
</html>
```

### 完整模板

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{meta_description}">
    <title>{title}</title>
    <style>
        /* 全局样式 */
        * { box-sizing: border-box; }
        body {
            font-family: 'PingFang SC', 'Microsoft YaHei', -apple-system, sans-serif;
            color: #333;
            line-height: 1.8;
            background: #fff;
        }
        
        /* 标题样式 */
        h1, h2, h3 { font-weight: bold; }
        h2 {
            font-size: 20px;
            text-align: center;
            color: #333;
            margin: 24px 0 16px;
        }
        
        /* 段落样式 */
        p {
            font-size: 16px;
            line-height: 1.8;
            color: #333;
            margin: 12px 0;
            text-align: justify;
        }
        
        /* 引用样式 */
        blockquote {
            margin: 16px 0;
            padding: 12px 16px;
            border-left: 3px solid #ddd;
            color: #666;
            font-style: italic;
            background: #f9f9f9;
        }
        
        /* 代码块样式 */
        pre {
            background: #f5f5f5;
            padding: 12px;
            border-radius: 4px;
            overflow-x: auto;
            font-family: Consolas, Monaco, monospace;
            font-size: 14px;
            margin: 16px 0;
        }
        
        code {
            font-family: Consolas, Monaco, monospace;
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
        }
        
        /* 图片样式 */
        img {
            display: block;
            max-width: 100%;
            margin: 16px auto;
            border-radius: 4px;
        }
        
        figure {
            margin: 16px 0;
            text-align: center;
        }
        
        figcaption {
            font-size: 14px;
            color: #999;
            margin-top: 8px;
        }
        
        /* 列表样式 */
        ul, ol {
            padding-left: 24px;
            margin: 12px 0;
        }
        
        li {
            font-size: 16px;
            line-height: 1.8;
            margin: 8px 0;
        }
        
        /* 链接样式 */
        a {
            color: #576b95;
            text-decoration: underline;
        }
        
        /* 分割线 */
        hr {
            border: none;
            border-top: 1px solid #eee;
            margin: 24px 0;
        }
        
        /* 高亮 */
        .highlight {
            background: #fff3cd;
            padding: 2px 4px;
        }
        
        /* 响应式 */
        @media (max-width: 600px) {
            p, li { font-size: 15px; }
            h2 { font-size: 18px; }
        }
    </style>
</head>
<body>
    <h2>{title}</h2>
    {content}
</body>
</html>
```

## 标签映射规则

| 内容类型 | HTML 标签 | 说明 |
|----------|-----------|------|
| 标题 1级 | `<h2>` | 微信通常不使用 h1 |
| 标题 2级 | `<h2>` | 二级标题 |
| 标题 3级 | `<h3>` | 三级标题 |
| 段落 | `<p>` | 普通段落 |
| 引用 | `<blockquote>` | 引用块 |
| 无序列表 | `<ul><li>` | 项目列表 |
| 有序列表 | `<ol><li>` | 编号列表 |
| 代码块 | `<pre><code>` | 代码 |
| 行内代码 | `<code>` | 代码片段 |
| 图片 | `<figure><img><figcaption>` | 带说明图片 |
| 分割线 | `<hr>` | 章节分隔 |
| 重点 | `<strong>` 或 `<span class="highlight">` | 强调 |

## 生成算法

```python
class HTMLGenerator:
    def __init__(self, content, style, images):
        self.content = content
        self.style = style
        self.images = images
        self.html_parts = []
    
    def generate(self):
        """生成完整 HTML"""
        html = self._generate_header()
        html += self._generate_content()
        html += self._generate_footer()
        return html
    
    def _generate_header(self):
        """生成头部"""
        title = self.content.get("metadata", {}).get("title", "文章")
        meta_desc = self.content.get("key_info", {}).get("summary", "")[:120]
        
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{meta_desc}">
    <title>{title}</title>
    <style>{self._generate_css()}</style>
</head>
<body>'''
    
    def _generate_content(self):
        """生成正文"""
        segments = self.content.get("structure", {}).get("segments", [])
        html = []
        
        for segment in segments:
            html.append(self._convert_segment(segment))
        
        return '\n'.join(html)
    
    def _convert_segment(self, segment):
        """转换单个段落"""
        seg_type = segment.get("type")
        text = segment.get("text", "")
        level = segment.get("level", 1)
        importance = segment.get("importance", "normal")
        
        if seg_type == "heading":
            tag = "h2" if level <= 2 else "h3"
            return f'<{tag} style="{self._get_style("title")}">{text}</{tag}>'
        
        elif seg_type == "paragraph":
            style = self._get_style("paragraph")
            if importance == "highlight":
                return f'<p style="{style}"><strong class="highlight">{text}</strong></p>'
            return f'<p style="{style}">{text}</p>'
        
        elif seg_type == "quote":
            return f'<blockquote style="{self._get_style("quote")}">{text}</blockquote>'
        
        elif seg_type == "code":
            lang = segment.get("language", "")
            return f'<pre style="{self._get_style("code")}"><code>{text}</code></pre>'
        
        elif seg_type == "list":
            tag = "ol" if segment.get("ordered") else "ul"
            items = [f'<li>{item}</li>' for item in segment.get("items", [])]
            return f'<{tag} style="{self._get_style("list")}">{"".join(items)}</{tag}>'
        
        elif seg_type == "image":
            img_id = segment.get("image_id")
            img_data = self._find_image(img_id)
            return self._generate_image_html(img_data)
        
        elif seg_type == "divider":
            return f'<hr style="{self._get_style("divider")}">'
        
        return f'<p>{text}</p>'
    
    def _generate_css(self):
        """生成 CSS"""
        # 根据 style 动态生成 CSS
        css_parts = []
        
        # 标题样式
        title = self.style.get("title", {})
        if title:
            css_parts.append(f"h2 {{ {self._style_to_css(title)} }}")
        
        # 段落样式
        para = self.style.get("paragraph", {})
        if para:
            css_parts.append(f"p {{ {self._style_to_css(para)} }}")
        
        # 其他样式...
        return '\n'.join(css_parts)
    
    def _style_to_css(self, style_dict):
        """将样式字典转换为 CSS 字符串"""
        parts = []
        for key, value in style_dict.items():
            # 转换驼峰到连字符
            css_key = key.replace([A-Z]_match lambda m: f'-{m.group(0).lower()}')
            parts.append(f"{css_key}: {value};")
        return ' '.join(parts)
```

## 微信特性支持

### 图片懒加载

```html
<img data-src="image.jpg" src="placeholder.gif" loading="lazy" />
```

### 音频嵌入

```html
<figure>
    <audio controls src="audio.mp3"></audio>
    <figcaption>音频说明</figcaption>
</figure>
```

### 视频嵌入

```html
<iframe src="视频播放器URL" allowfullscreen></iframe>
```

### 微信外链样式

```html
<section class="js_insert_video"></section>
```

## 输出格式

```json
{
  "html": "<!DOCTYPE html>...</html>",
  "metadata": {
    "title": "文章标题",
    "word_count": 1234,
    "image_count": 5,
    "code_blocks": 3,
    "reading_time": "5分钟",
    "estimated_size": "150KB"
  },
  "styles": {
    "inline_count": 0,
    "external_resources": [],
    "wechat_compatible": true
  },
  "quality": {
    "semantic_score": 0.95,
    "seo_score": 0.88,
    "compatibility_score": 1.0
  },
  "warnings": [],
  "suggestions": [
    "建议添加封面图片",
    "建议添加文章摘要"
  ]
}
```

## 使用示例

### 基本生成

```
根据内容和样式生成 HTML：
- 内容：{content_json}
- 样式：{style_json}
- 图片：{image_json}
```

### 带预览

```
生成 HTML 并预览效果
```

### 自定义模板

```
使用自定义 HTML 模板生成
```

## 质量检查

```python
def validate_html(html):
    """验证 HTML 质量"""
    issues = []
    
    # 1. 标签闭合检查
    if not check_tag_closure(html):
        issues.append("部分标签未正确闭合")
    
    # 2. 图片路径检查
    if check_missing_images(html):
        issues.append("部分图片路径不存在")
    
    # 3. 微信兼容性检查
    if check_wechat_compatibility(html):
        issues.append("存在微信不支持的 CSS 属性")
    
    # 4. 大小检查
    if len(html) > 1024 * 1024:  # 1MB
        issues.append("HTML 文件过大，建议精简")
    
    return issues
```

## 性能优化

1. **压缩输出**：移除多余空白
2. **内联关键样式**：首屏样式内联
3. **延迟加载**：图片懒加载
4. **缓存结果**：相同内容缓存

## 微信编辑器兼容性

| 功能 | 支持情况 | 替代方案 |
|------|----------|----------|
| 内联 style | 完全支持 | 优先使用 |
| class | 支持但不推荐 | 使用内联样式 |
| 外部 CSS | 不支持 | 内联所有样式 |
| JavaScript | 不执行 | 不使用 |
| 复杂选择器 | 有限支持 | 简化选择器 |

## 与其他 Skill 协作

### 接收内容分析

```javascript
// 从 content-analyzer 获取
{
  "structure": analysisResult.structure,
  "metadata": analysisResult.metadata,
  "key_info": analysisResult.key_info
}
```

### 接收样式规则

```javascript
// 从 style-extractor 获取
{
  "title": {...},
  "body": {...},
  "paragraph": {...},
  "image": {...}
}
```

### 输出到 publisher

```javascript
// 传给 publisher skill
{
  "html": generatedHTML,
  "title": metadata.title,
  "author": metadata.author,
  "summary": key_info.summary
}
```

## 错误处理

| 情况 | 处理方式 |
|------|----------|
| 内容为空 | 返回错误提示 |
| 样式缺失 | 使用默认样式 |
| 图片未找到 | 跳过图片或添加占位符 |
| HTML 过大 | 建议精简 |
| 标签错误 | 自动修复或警告 |
