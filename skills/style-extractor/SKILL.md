---
name: style-extractor
version: 1.0.0
author: wechat-publisher
description: AI 驱动的智能风格提取工具。从微信公众号链接、预设模板或自然语言指令中提取排版风格，生成标准化的 CSS 规则。AI 增强：理解风格意图、推断隐含样式、跨平台风格迁移。
triggers:
  - 分析排版风格
  - 提取样式规则
  - 微信公众号链接分析
  - 自定义样式
  - 风格匹配
tools:
  - http
  - browser
  - filesystem
metadata:
  openclaw:
    skillKey: style-extractor
---

# AI 风格提取子 Skill

## 职责

智能提取和应用排版风格，支持多种输入方式，让用户轻松获得满意的排版效果。

**AI 增强能力：**
- 风格意图理解：从自然语言理解用户想要的风格
- 隐含样式推断：用户说"简约"，AI 推断具体样式参数
- 跨平台迁移：从任意网页提取并适配微信公众号样式
- 智能推荐：根据内容类型推荐最佳风格

## 工作模式

### 模式 1：AI 风格学习（从链接）

分析微信公众号或网页的样式：

```python
import requests
from bs4 import BeautifulSoup
import re

def extract_style_from_url(url):
    """从 URL 提取风格"""
    response = requests.get(url, timeout=30)
    html = response.text
    soup = BeautifulSoup(html, 'html.parser')
    
    styles = {
        "title": {},
        "body": {},
        "paragraph": {},
        "quote": {},
        "code": {},
        "image": {}
    }
    
    # 方法1：提取 <style> 标签内容
    for style_tag in soup.find_all('style'):
        css_text = style_tag.string or ""
        styles.update(parse_css(css_text))
    
    # 方法2：提取 inline style
    for element in soup.find_all(attrs={'style': True}):
        inline_style = element.get('style', '')
        # 解析并分类
        parsed = parse_inline_style(inline_style)
        # 根据元素类型合并到对应分类
    
    # 方法3：分析 computed style（通过浏览器工具）
    # browser.evaluate() 获取计算后样式
    
    return normalize_styles(styles)
```

### 模式 2：预设模板选择

直接使用 AI 优化过的预设样式：

| 模板 ID | 名称 | 适用场景 | 特点 |
|---------|------|----------|------|
| jianyue | 简约风 | 深度文章、资讯、正式内容 | 简洁留白、专注内容 |
| keji | 科技风 | 技术文章、评测、数码 | 深色标题块、蓝色点缀 |
| wennuan | 温暖风 | 生活随笔、情感、美食 | 暖色调、宋体字 |
| zongcai | 总财风 | 商业财经、投资分析 | 高端大气、金色点缀 |
| meiti | 媒体风 | 新闻媒体、内容聚合 | 大图标题、卡片式 |
| shadiao | 沙雕风 | 趣味内容、表情包 | 活泼跳脱、表情丰富 |

### 模式 3：AI 自然语言理解

解析用户的风格要求：

```javascript
const AI_STYLE_PROMPT = `
理解用户的排版风格要求，并转换为具体的样式参数。

用户要求：${user_request}

支持的样式属性：
- 标题：字号(12-28px)、颜色(hex/rgb)、字体、对齐、背景、字重、装饰
- 正文：字号(12-18px)、行高(1.2-2.5)、颜色、字体、间距
- 图片：圆角、阴影、边距、对齐方式
- 引用：边框样式、背景色、内边距
- 列表：项目符号、缩进、对齐
- 整体：背景色、宽度、间距策略

输出格式：
{
  "title": {
    "fontSize": "20px",
    "color": "#333",
    "fontWeight": "bold",
    "textAlign": "center",
    ...
  },
  "body": {...},
  "paragraph": {...},
  "quote": {...},
  "code": {...},
  "image": {...},
  "list": {...},
  "overall": {...}
}

注意：
1. 微信公众号不支持的样式请标注
2. 保持样式之间的协调性
3. 颜色使用语义化命名（如 primary/secondary）
`
```

### 模式 4：AI 智能匹配

根据内容特征自动推荐风格：

```javascript
const SMART_MATCH_PROMPT = `
根据以下内容特征，推荐最合适的排版风格。

内容特征：
- 类型：${content_type}（technical/tutorial/lifestyle/business/news）
- 关键词：${keywords}
- 摘要：${summary}
- 字数：${word_count}

可选风格：
1. 简约风 - 简洁留白，适合深度内容
2. 科技风 - 技术感，适合技术文章
3. 温暖风 - 人情味，适合情感内容
4. 总财风 - 高端感，适合商业财经
5. 媒体风 - 新闻感，适合资讯聚合

推荐逻辑：
- 技术内容 + 代码 → 科技风
- 情感叙事 + 故事 → 温暖风
- 新闻报道 + 数据 → 简约风
- 商业分析 + 图表 → 总财风
- 资讯汇总 + 标题 → 媒体风

输出：
{
  "recommended": "模板ID",
  "confidence": 0.85,
  "reason": "推荐理由",
  "alternatives": ["备选1", "备选2"],
  "custom_adjustments": {
    "建议的微调": "具体参数"
  }
}
`
```

## AI 风格迁移

### 从参考链接学习

```python
def learn_style_from_reference(reference_url, target_content):
    """
    从参考链接学习风格，并应用到目标内容
    """
    # 1. 提取参考风格
    ref_style = extract_style_from_url(reference_url)
    
    # 2. AI 分析风格特征
    style_profile = analyze_style_profile(ref_style)
    
    # 3. AI 适配到微信公众号
    adapted_style = adapt_for_wechat(style_profile)
    
    # 4. 返回标准化样式
    return adapted_style
```

### 风格特征提取

```javascript
const STYLE_PROFILE_PROMPT = `
分析以下样式规则，提取风格特征：

样式数据：${style_json}

请提取：
1. **色调**：主色调、辅色调、强调色
2. **字体风格**：标题字体、正文字体（中文适配）
3. **间距策略**：紧凑/适中/宽松
4. **装饰元素**：边框、阴影、圆角、背景
5. **布局特点**：对齐方式、留白策略
6. **整体氛围**：专业/活泼/简约/高端

输出风格画像：
{
  "tone": "cold|warm|neutral",
  "tension": "tight|balanced|spacious",
  "decorations": "minimal|moderate|rich",
  "mood": "professional|casual|luxury|playful",
  "suitability": ["场景1", "场景2"]
}
`
```

## 样式提取规则

### 微信公众号特有处理

```python
WECHAT_RESTRICTIONS = {
    "unsupported": [
        "box-shadow",      # 不支持
        "text-shadow",     # 不支持
        "transform",       # 部分支持
        "animation",       # 不支持
        "transition",      # 不支持
        "position: fixed", # 不支持
        "flexbox 部分属性", # 有限支持
    ],
    "supported": [
        "color",
        "background (简单)",
        "font-size",
        "font-weight",
        "line-height",
        "text-align",
        "margin/padding",
        "border (简单)",
        "border-radius",
        "display: block/flex",
    ],
    "recommendations": {
        "fontSize": "推荐 14-18px",
        "lineHeight": "推荐 1.6-2.0",
        "margin": "推荐使用 16px 倍数",
        "maxWidth": "建议 100% 或 340px",
    }
}

def adapt_for_wechat(style_rules):
    """将样式适配到微信公众号"""
    adapted = {}
    
    for key, value in style_rules.items():
        # 检查是否支持
        if key in WECHAT_RESTRICTIONS["unsupported"]:
            # 转换为替代方案
            adapted[key] = convert_unsupported(key, value)
        else:
            adapted[key] = value
    
    return adapted
```

### CSS 解析工具

```python
import re

def parse_css(css_text):
    """解析 CSS 文本，提取关键样式"""
    styles = {}
    
    # 提取标题样式
    title_patterns = [
        r'h1\s*\{([^}]+)\}',
        r'\.title\s*\{([^}]+)\}',
        r'\.article-title\s*\{([^}]+)\}',
    ]
    
    # 提取正文样式
    body_patterns = [
        r'body\s*\{([^}]+)\}',
        r'p\s*\{([^}]+)\}',
        r'\.content\s*\{([^}]+)\}',
    ]
    
    # 提取颜色
    color_pattern = r'color:\s*([^;]+)'
    
    # 提取字号
    font_size_pattern = r'font-size:\s*([^;]+)'
    
    return styles

def parse_inline_style(style_str):
    """解析 inline style 属性"""
    styles = {}
    pairs = style_str.split(';')
    
    for pair in pairs:
        if ':' in pair:
            key, value = pair.split(':', 1)
            styles[key.strip()] = value.strip()
    
    return styles

def css_to_json(css_text):
    """将 CSS 文本转换为 JSON"""
    rules = {}
    declarations = css_text.split(';')
    
    for decl in declarations:
        if ':' in decl:
            prop, value = decl.split(':', 1)
            rules[prop.strip()] = value.strip()
    
    return rules
```

## 输出格式

```json
{
  "source": "link:https://... | template:jianyue | custom:natural-language",
  "name": "风格名称",
  "compatibility": {
    "wechat": true,
    "mobile": true,
    "desktop": true
  },
  "title": {
    "fontSize": "20px",
    "fontWeight": "bold",
    "color": "#333333",
    "textAlign": "center",
    "fontFamily": "PingFang SC, Microsoft YaHei, sans-serif",
    "margin": "16px 0",
    "padding": "0",
    "background": "transparent",
    "borderRadius": "0",
    "lineHeight": "1.4"
  },
  "body": {
    "fontSize": "16px",
    "lineHeight": "1.8",
    "color": "#333333",
    "fontFamily": "PingFang SC, Microsoft YaHei, sans-serif",
    "margin": "0 15px",
    "textAlign": "justify"
  },
  "paragraph": {
    "margin": "12px 0",
    "textIndent": "2em",
    "lineHeight": "1.8"
  },
  "heading2": {
    "fontSize": "18px",
    "fontWeight": "bold",
    "color": "#222222",
    "margin": "24px 0 12px 0",
    "paddingLeft": "0"
  },
  "heading3": {
    "fontSize": "16px",
    "fontWeight": "bold",
    "color": "#333333",
    "margin": "18px 0 10px 0"
  },
  "quote": {
    "borderLeft": "3px solid #dddddd",
    "paddingLeft": "12px",
    "paddingTop": "8px",
    "paddingBottom": "8px",
    "color": "#666666",
    "fontStyle": "italic",
    "margin": "16px 0",
    "background": "transparent"
  },
  "code": {
    "fontFamily": "Consolas, Monaco, monospace",
    "fontSize": "14px",
    "background": "#f5f5f5",
    "padding": "12px",
    "borderRadius": "4px",
    "overflow": "auto",
    "margin": "16px 0"
  },
  "codeInline": {
    "fontFamily": "Consolas, Monaco, monospace",
    "fontSize": "14px",
    "background": "#f5f5f5",
    "padding": "2px 6px",
    "borderRadius": "3px"
  },
  "list": {
    "margin": "12px 0",
    "paddingLeft": "24px",
    "listStyleType": "disc",
    "lineHeight": "1.8"
  },
  "image": {
    "display": "block",
    "margin": "16px auto",
    "maxWidth": "100%",
    "borderRadius": "4px",
    "padding": "0"
  },
  "link": {
    "color": "#576b95",
    "textDecoration": "underline"
  },
  "divider": {
    "border": "none",
    "borderTop": "1px solid #eeeeee",
    "margin": "24px 0"
  },
  "overall": {
    "background": "#ffffff",
    "maxWidth": "100%",
    "padding": "0"
  }
}
```

## CSS 生成

```python
def generate_css(style_json):
    """从 JSON 生成完整 CSS"""
    css_lines = []
    
    css_lines.append("/* 文章样式 */")
    css_lines.append("body {")
    for prop, value in style_json.get("body", {}).items():
        css_lines.append(f"    {prop}: {value};")
    css_lines.append("}")
    css_lines.append("")
    
    # 标题
    css_lines.append("/* 标题样式 */")
    css_lines.append("h1, h2, h3 {")
    for prop, value in style_json.get("title", {}).items():
        css_lines.append(f"    {prop}: {value};")
    css_lines.append("}")
    css_lines.append("")
    
    # 段落
    css_lines.append("/* 段落样式 */")
    css_lines.append("p {")
    for prop, value in style_json.get("paragraph", {}).items():
        css_lines.append(f"    {prop}: {value};")
    css_lines.append("}")
    css_lines.append("")
    
    # 图片
    css_lines.append("/* 图片样式 */")
    css_lines.append("img {")
    for prop, value in style_json.get("image", {}).items():
        css_lines.append(f"    {prop}: {value};")
    css_lines.append("}")
    
    return "\n".join(css_lines)
```

## 使用示例

### 从链接提取

```
分析这个微信文章的排版风格：
https://mp.weixin.qq.com/s/xxxxx
```

AI 会：
1. 获取页面内容
2. 解析样式规则
3. 提取关键参数
4. 适配微信公众号
5. 输出标准化样式

### 选择预设模板

```
使用科技风模板排版
```

### 自定义要求

```
标题用蓝色 24px，正文灰色 16px，间距大一点
```

### AI 智能匹配

```
根据内容自动选择合适的风格
```

## 风格推荐算法

```python
def recommend_style(content_analysis):
    """
    根据内容分析结果推荐风格
    """
    score = {
        "jianyue": 0,
        "keji": 0,
        "wennuan": 0,
        "zongcai": 0,
        "meiti": 0
    }
    
    keywords = content_analysis.get("keywords", [])
    content_type = content_analysis.get("type", "other")
    
    # 技术关键词
    tech_keywords = ["代码", "编程", "Python", "Java", "AI", "机器学习", "技术", "教程"]
    if any(k in keywords for k in tech_keywords):
        score["keji"] += 3
    
    # 情感关键词
    emotion_keywords = ["感受", "心情", "故事", "回忆", "情感", "爱"]
    if any(k in keywords for k in emotion_keywords):
        score["wennuan"] += 3
    
    # 商业关键词
    business_keywords = ["投资", "市场", "商业", "财富", "金融", "股票"]
    if any(k in keywords for k in business_keywords):
        score["zongcai"] += 3
    
    # 根据类型调整
    type_bonus = {
        "technical": {"keji": 5},
        "tutorial": {"jianyue": 3, "keji": 2},
        "lifestyle": {"wennuan": 5},
        "business": {"zongcai": 4, "jianyue": 2},
        "news": {"meiti": 4, "jianyue": 2}
    }
    
    if content_type in type_bonus:
        for style, bonus in type_bonus[content_type].items():
            score[style] += bonus
    
    # 返回最高分
    best = max(score.items(), key=lambda x: x[1])
    return best[0], score
```

## 与其他 Skill 协作

### 接收来自 content-analyzer 的建议

```javascript
// 结合内容分析结果
{
  "content_type": analysisResult.metadata.type,
  "keywords": analysisResult.key_info.keywords,
  "style_hint": analysisResult.suggestions.recommended_style
}
```

### 输出到 formatter

```javascript
// 将完整样式传给 formatter
{
  "css": styleRules,
  "template_name": styleName,
  "custom_adjustments": adjustments
}
```

## 错误处理

| 情况 | 处理方式 |
|------|----------|
| 链接无法访问 | 回退到默认模板，提示用户 |
| 样式解析失败 | 使用简化规则，不中断 |
| 部分样式缺失 | 使用模板默认值填充 |
| 样式不兼容 | 自动转换或移除 |

## 性能优化

1. **样式缓存**：相同 URL 的样式缓存 24 小时
2. **批量处理**：多个样式请求合并处理
3. **渐进解析**：先返回关键样式，后续补全
