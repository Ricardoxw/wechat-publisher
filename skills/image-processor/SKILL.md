---
name: image-processor
version: 1.0.0
author: wechat-publisher
description: AI 驱动的智能图片处理工具。从 PDF、网页或本地提取图片，智能压缩优化，生成适合微信公众号的图片。支持格式转换、尺寸调整、批量处理和智能说明生成。
triggers:
  - 处理文章图片
  - 压缩图片
  - 图片格式转换
  - 提取 PDF 图片
  - 图片优化
tools:
  - filesystem
  - http
metadata:
  openclaw:
    skillKey: image-processor
---

# AI 图片处理子 Skill

## 职责

智能处理文章中的所有图片，提供完整的图片处理流水线。

**AI 增强能力：**
- 智能提取：从 PDF 和网页自动提取图片
- 内容理解：AI 分析图片内容生成描述
- 智能压缩：根据内容和用途选择最佳压缩参数
- 格式优化：自动选择最佳格式
- 位置匹配：AI 匹配图片到文章最佳位置

## 工作流程

```
输入图片 → AI 检测 → 智能处理 → 输出优化图片 → 位置映射 → 交formatter
```

## 功能模块

### 1. PDF 图片提取

```python
import pdfplumber
from PIL import Image
import io
import os

def extract_images_from_pdf(pdf_path, output_dir):
    """从 PDF 提取所有图片"""
    images = []
    
    os.makedirs(output_dir, exist_ok=True)
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            page_images = page.images
            
            for img_idx, img_info in enumerate(page_images):
                try:
                    # 提取图片
                    img_data = extract_image_from_page(page, img_info)
                    
                    if img_data:
                        img_id = f"img_p{page_num+1}_{img_idx+1}"
                        output_path = os.path.join(output_dir, f"{img_id}.jpg")
                        
                        # 保存并优化
                        save_optimized_image(img_data, output_path)
                        
                        images.append({
                            "id": img_id,
                            "page": page_num + 1,
                            "index": img_idx + 1,
                            "original_path": output_path,
                            "width": img_info.get("width"),
                            "height": img_info.get("height")
                        })
                except Exception as e:
                    print(f"提取第 {page_num+1} 页图片失败: {e}")
    
    return images

def extract_image_from_page(page, img_info):
    """从页面提取单个图片"""
    # 使用 pymupdf (fitz) 提取更可靠
    try:
        import fitz  # pymupdf
        
        # 获取图片坐标
        x0 = img_info.get("x0", 0)
        y0 = img_info.get("y0", 0)
        x1 = img_info.get("x1", 0)
        y1 = img_info.get("y1", 0)
        
        # 转换为 pixmap
        clip = fitz.Rect(x0, y0, x1, y1)
        mat = fitz.Matrix(2, 2)  # 2x 缩放
        pix = page.get_pixmap(matrix=mat, clip=clip)
        
        return pix.tobytes("jpg")
    except:
        return None
```

### 2. 网络图片下载

```python
import requests
import hashlib
import os

def download_image(url, output_dir, timeout=30):
    """下载网络图片"""
    try:
        response = requests.get(url, timeout=timeout, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        
        if response.status_code == 200:
            # 生成唯一文件名
            content_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            ext = get_extension_from_url(url, response.headers.get("content-type"))
            filename = f"{content_hash}{ext}"
            output_path = os.path.join(output_dir, filename)
            
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            return {
                "path": output_path,
                "original_url": url,
                "size": len(response.content)
            }
    except Exception as e:
        print(f"下载失败: {e}")
    
    return None

def get_extension_from_url(url, content_type):
    """从 URL 或 Content-Type 获取扩展名"""
    if content_type:
        mime_to_ext = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/gif": ".gif",
            "image/webp": ".webp"
        }
        if content_type in mime_to_ext:
            return mime_to_ext[content_type]
    
    # 从 URL 推断
    if "jpg" in url or "jpeg" in url:
        return ".jpg"
    elif "png" in url:
        return ".png"
    elif "gif" in url:
        return ".gif"
    elif "webp" in url:
        return ".webp"
    
    return ".jpg"  # 默认
```

### 3. AI 智能压缩

```python
from PIL import Image
import os

def smart_compress(input_path, output_path, 
                   max_width=900, 
                   quality=85,
                   content_type=None):
    """
    AI 智能压缩图片
    
    根据内容类型自动调整压缩参数：
    - 照片：保持清晰，降低质量
    - 截图：保持边缘清晰
    - 图表：保持线条清晰
    - 动图：保留 GIF
    """
    img = Image.open(input_path)
    original_format = img.format
    
    # 转换为 RGB（处理 PNG 透明通道）
    if img.mode in ('RGBA', 'P'):
        # 创建白色背景
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[3] if img.mode == 'RGBA' else None)
        img = background
    
    # 调整尺寸
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.LANCZOS)
    
    # 根据内容类型调整
    if content_type == "screenshot":
        # 截图：使用较高质量
        quality = min(90, quality + 5)
    elif content_type == "photo":
        # 照片：可以使用较低质量
        quality = max(75, quality - 5)
    elif content_type == "chart":
        # 图表：保持较高质量
        quality = min(95, quality + 10)
    
    # 保存
    img.save(output_path, 'JPEG', quality=quality, optimize=True)
    
    return {
        "original_size": os.path.getsize(input_path),
        "processed_size": os.path.getsize(output_path),
        "compression_ratio": f"{(1 - os.path.getsize(output_path)/os.path.getsize(input_path))*100:.1f}%",
        "dimensions": f"{img.width}x{img.height}"
    }
```

### 4. AI 图片描述生成

```javascript
const AI_IMAGE_CAPTION_PROMPT = `
分析以下图片内容，生成适合微信公众号的图片说明。

图片上下文：${context}
图片在文章中的位置：${position}

要求：
1. 简洁明了，10-30 字
2. 描述图片的核心内容
3. 如果是图表，描述主要数据或趋势
4. 如果是截图，描述关键界面元素
5. 如果是照片，描述场景或主题

输出格式：
{
  "caption": "图片说明文字",
  "alt": "无障碍描述（用于 alt 属性）",
  "type": "screenshot|photo|chart|diagram|other",
  "confidence": 0.85
}

注意：
- caption 用于显示给读者
- alt 用于 SEO 和无障碍访问
`
```

### 5. 智能位置匹配

```javascript
const IMAGE_POSITION_PROMPT = `
分析图片和文章内容，决定最佳插入位置。

图片：
- id: ${image_id}
- 内容：${image_description}
- 上下文提示：${context_hint}

文章段落：
${paragraphs.map((p, i) => `${i}. ${p}`).join('\n')}

匹配规则：
1. 图片应该紧跟在相关文字之后
2. 如果有"如图X所示"，插入到该句之后
3. 章节开头通常适合插入总览图
4. 避免在段落中间插入

输出：
{
  "position": "after:paragraph:N",
  "insert_point": N,
  "reason": "匹配理由"
}
`
```

## 输出格式

```json
{
  "images": [
    {
      "id": "img_001",
      "original": {
        "source": "pdf:page3|web|url",
        "path": "original/img_001.jpg",
        "width": 1920,
        "height": 1080,
        "format": "JPEG",
        "size": 2048000
      },
      "processed": {
        "path": "optimized/img_001_800w.jpg",
        "width": 800,
        "height": 450,
        "format": "JPEG",
        "size": 125000,
        "compression_ratio": "93.9%"
      },
      "metadata": {
        "caption": "机器学习流程图",
        "alt": "展示机器学习从数据输入到模型输出的完整流程",
        "type": "diagram",
        "position": "after:paragraph:3"
      },
      "status": "success"
    }
  ],
  "statistics": {
    "total_images": 5,
    "processed": 5,
    "failed": 0,
    "total_original_size": 10485760,
    "total_processed_size": 625000,
    "compression_ratio": "94.0%"
  },
  "warnings": [
    "第2张图片提取失败，跳过"
  ]
}
```

## 处理规则

### 尺寸限制

| 用途 | 最大宽度 | 备注 |
|------|----------|------|
| 文章内图 | 900px | 微信显示最佳尺寸 |
| 封面图 | 900x383px | 微信封面比例 2.35:1 |
| 缩略图 | 200px | 用于列表展示 |

### 格式选择

| 原格式 | 转换目标 | 原因 |
|--------|----------|------|
| PNG | JPEG | 微信显示更好 |
| BMP | JPEG | 体积太大 |
| GIF | 保留/首帧 | 动图需特殊处理 |
| WebP | 保留/JPEG | 本身已优化 |
| TIFF | JPEG | 兼容性 |

### 质量设置

```python
QUALITY_SETTINGS = {
    "high": {
        "quality": 95,
        "max_width": 1200,
        "description": "高质量，适用于照片和细节图"
    },
    "medium": {
        "quality": 85,
        "max_width": 900,
        "description": "平衡质量，适用于大多数场景"
    },
    "low": {
        "quality": 75,
        "max_width": 600,
        "description": "小体积，适用于纯文字文章"
    },
    "auto": {
        "quality": "ai-decided",
        "max_width": "ai-decided",
        "description": "AI 根据内容类型自动决定"
    }
}
```

## 使用示例

### 基本处理

```
处理 PDF 中的所有图片：
- 输入：article.pdf
- 输出：./optimized_images/
```

### 批量处理

```
处理整个目录的图片：
- 输入：./raw_images/
- 输出：./optimized/
- 参数：quality=85, max_width=900
```

### 带 AI 描述

```
处理图片并生成说明：
- 输入：article.pdf
- 上下文：这篇关于人工智能的教程文章
- 输出：包含 caption 和 alt 的 JSON
```

## 错误处理

| 错误 | 说明 | 处理方式 |
|------|------|----------|
| 图片损坏 | 无法读取 | 跳过，记录警告 |
| 尺寸过大 | 超出处理限制 | 自动裁剪 |
| 格式不支持 | 非图片文件 | 跳过并警告 |
| 下载失败 | 网络问题 | 重试3次，失败跳过 |
| 提取失败 | PDF 解析问题 | 跳过，记录日志 |

## 性能优化

1. **并行处理**：多张图片同时处理
2. **渐进处理**：先低质量预览，再高质量处理
3. **缓存结果**：已处理的图片不重复处理
4. **渐进式 JPEG**：支持大图快速显示

## 微信图片限制

| 限制项 | 数值 | 说明 |
|--------|------|------|
| 单张大小 | 10MB | 建议 1MB 以下 |
| 总图片大小 | 20MB | 建议更小 |
| 支持格式 | PNG/JPEG/GIF/WebP | 建议 JPEG |
| 最大尺寸 | 2048px | 建议 900px |

## 与其他 Skill 协作

### 从 content-analyzer 接收

```javascript
// 获取需要处理的图片列表
{
  "image_references": [
    {"id": "img_001", "page": 1, "position": "after:paragraph:3"},
    {"id": "img_002", "page": 2, "position": "after:paragraph:5"}
  ]
}
```

### 输出到 formatter

```javascript
// 传递处理好的图片信息
{
  "images": [
    {
      "id": "img_001",
      "path": "optimized/img_001.jpg",
      "caption": "机器学习流程图",
      "position": "after:paragraph:3"
    }
  ]
}
```

## 依赖

| 依赖 | 用途 |
|------|------|
| Pillow (PIL) | 图片处理 |
| pdfplumber | PDF 图片提取 |
| pymupdf (fitz) | PDF 备用提取器 |
| requests | 网络图片下载 |
| Python 3.8+ | 运行环境 |
