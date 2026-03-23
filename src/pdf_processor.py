#!/usr/bin/env python3
"""
PDF 内容提取与处理模块
支持文本提取、图片提取、语义分段
"""

import re
import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class TextSegment:
    """文本段落"""
    id: str
    type: str  # heading, paragraph, quote, code, list, divider
    text: str
    level: int = 1  # 标题级别
    language: str = ""  # 代码语言
    importance: str = "normal"  # normal, key, highlight


@dataclass
class ImageInfo:
    """图片信息"""
    id: str
    page: int
    bbox: Tuple[float, float, float, float]  # x0, y0, x1, y1
    width: int
    height: int
    extracted_path: Optional[str] = None


@dataclass
class PDFContent:
    """PDF 解析结果"""
    text: str
    segments: List[TextSegment]
    images: List[ImageInfo]
    metadata: Dict


class PDFProcessor:
    """PDF 内容提取与处理"""

    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def extract_text(self, pdf_path: str) -> str:
        """
        从 PDF 提取文本内容

        Args:
            pdf_path: PDF 文件路径

        Returns:
            提取的纯文本
        """
        text = ""

        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- 第 {page_num} 页 ---\n"
                        text += page_text + "\n"
        except ImportError:
            # 备用方案：pypdf
            try:
                from pypdf import PdfReader
                reader = PdfReader(pdf_path)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            except ImportError:
                raise ImportError(
                    "请安装 pdfplumber 或 pypdf: pip install pdfplumber"
                )

        return text.strip()

    def extract_images(self, pdf_path: str) -> List[ImageInfo]:
        """
        从 PDF 提取图片信息（不提取像素数据）

        Args:
            pdf_path: PDF 文件路径

        Returns:
            图片信息列表
        """
        images = []

        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    for img_idx, img in enumerate(page.images, 1):
                        img_id = f"img_p{page_num}_{img_idx}"
                        images.append(ImageInfo(
                            id=img_id,
                            page=page_num,
                            bbox=(
                                img.get("x0", 0),
                                img.get("y0", 0),
                                img.get("x1", 0),
                                img.get("y1", 0)
                            ),
                            width=int(img.get("width", 0)),
                            height=int(img.get("height", 0))
                        ))
        except ImportError:
            pass  # 图片提取需要 pdfplumber

        return images

    def extract_all(self, pdf_path: str) -> PDFContent:
        """
        提取 PDF 的全部内容

        Args:
            pdf_path: PDF 文件路径

        Returns:
            PDFContent 对象
        """
        text = self.extract_text(pdf_path)
        images = self.extract_images(pdf_path)
        segments = self._segment_text(text)

        return PDFContent(
            text=text,
            segments=segments,
            images=images,
            metadata={
                "file": pdf_path,
                "page_count": len(images) if images else 0,
                "word_count": len(text)
            }
        )

    def _segment_text(self, text: str) -> List[TextSegment]:
        """
        将文本智能分段

        Args:
            text: 原始文本

        Returns:
            段落列表
        """
        segments = []
        lines = text.split("\n")
        segment_id = 1

        for line in lines:
            line = line.strip()
            if not line:
                continue

            seg_type = self._detect_segment_type(line)
            level = 1

            if seg_type == "heading":
                # 检测标题级别
                if line.startswith("#"):
                    level = len(re.match(r'^#+', line).group())
                    line = re.sub(r'^#+\s*', '', line)
                elif len(line) < 30 and (":" in line or "：" in line):
                    level = 2
                elif line.isupper() or (len(line) < 20 and not line.endswith(("。", "！", "？"))):
                    level = 1

            segment = TextSegment(
                id=f"seg_{segment_id:03d}",
                type=seg_type,
                text=line,
                level=level
            )
            segments.append(segment)
            segment_id += 1

        return segments

    def _detect_segment_type(self, text: str) -> str:
        """检测文本类型"""
        # 代码块标记
        if text.startswith("```") or text.startswith("    "):
            return "code"

        # 引用
        if text.startswith(">") or text.startswith("「"):
            return "quote"

        # 分割线
        if re.match(r'^[-*_]{3,}$', text):
            return "divider"

        # 列表项
        if re.match(r'^[\d\-\*]\s+', text):
            return "list"

        # 标题（简短且以特定字符结尾）
        if len(text) < 40 and (
            text.endswith("：") or text.endswith(":") or
            text.endswith("?") or text.endswith("？") or
            text.startswith("#")
        ):
            return "heading"

        # 默认段落
        return "paragraph"

    def to_structured_json(self, content: PDFContent) -> Dict:
        """
        转换为结构化 JSON 格式

        Args:
            content: PDFContent 对象

        Returns:
            结构化字典
        """
        return {
            "metadata": {
                "title": self._extract_title(content.text) or "未命名文章",
                "type": self._detect_content_type(content.text),
                "word_count": len(content.text),
                "reading_time": f"{len(content.text) // 500 + 1}分钟"
            },
            "structure": {
                "segments": [
                    {
                        "id": seg.id,
                        "type": seg.type,
                        "text": seg.text,
                        "level": seg.level
                    }
                    for seg in content.segments
                ]
            },
            "images": [
                {
                    "id": img.id,
                    "page": img.page,
                    "width": img.width,
                    "height": img.height
                }
                for img in content.images
            ]
        }

    def _extract_title(self, text: str) -> Optional[str]:
        """提取文章标题"""
        lines = text.split("\n")
        for line in lines[:10]:  # 只看前10行
            line = line.strip()
            if len(line) > 3 and len(line) < 50:
                if not line.startswith("---") and "第" not in line:
                    return line
        return None

    def _detect_content_type(self, text: str) -> str:
        """检测内容类型"""
        # 关键词检测
        tech_keywords = ["代码", "Python", "Java", "API", "函数", "编程", "技术"]
        life_keywords = ["感受", "心情", "故事", "回忆", "生活", "今天"]
        business_keywords = ["投资", "市场", "商业", "金融", "股票", "经济"]

        for kw in tech_keywords:
            if kw in text:
                return "technical"
        for kw in life_keywords:
            if kw in text:
                return "lifestyle"
        for kw in business_keywords:
            if kw in text:
                return "business"

        return "other"


class MarkdownProcessor:
    """Markdown 内容处理"""

    @staticmethod
    def parse(md_content: str) -> List[TextSegment]:
        """
        解析 Markdown 为结构化段落

        Args:
            md_content: Markdown 文本

        Returns:
            段落列表
        """
        segments = []
        segment_id = 1

        # 分割代码块（保留格式）
        parts = re.split(r'(```[\s\S]*?```)', md_content)

        for part in parts:
            if part.startswith("```"):
                # 代码块
                lang_match = re.match(r'```(\w*)\n?', part)
                language = lang_match.group(1) if lang_match else ""
                code = re.sub(r'```\w*\n?', '', part).strip()

                segments.append(TextSegment(
                    id=f"seg_{segment_id:03d}",
                    type="code",
                    text=code,
                    language=language
                ))
                segment_id += 1
            else:
                # 普通内容
                lines = part.split("\n")
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    seg_type = MarkdownProcessor._detect_type(line)

                    if line.startswith("#"):
                        level = len(re.match(r'^#+', line).group())
                        line = re.sub(r'^#+\s*', '', line)
                        segments.append(TextSegment(
                            id=f"seg_{segment_id:03d}",
                            type="heading",
                            text=line,
                            level=level
                        ))
                    elif line.startswith(">"):
                        segments.append(TextSegment(
                            id=f"seg_{segment_id:03d}",
                            type="quote",
                            text=line[1:].strip()
                        ))
                    elif re.match(r'^[\d\-\*]\s+', line):
                        segments.append(TextSegment(
                            id=f"seg_{segment_id:03d}",
                            type="list",
                            text=re.sub(r'^[\d\-\*]\s+', '', line)
                        ))
                    else:
                        segments.append(TextSegment(
                            id=f"seg_{segment_id:03d}",
                            type="paragraph",
                            text=line
                        ))
                    segment_id += 1

        return segments

    @staticmethod
    def _detect_type(line: str) -> str:
        """检测行类型"""
        if line.startswith("#"):
            return "heading"
        if line.startswith(">"):
            return "quote"
        if re.match(r'^[\d\-\*]\s+', line):
            return "list"
        return "paragraph"


if __name__ == "__main__":
    print("PDF/文本处理模块")
    print("用法: from pdf_processor import PDFProcessor, MarkdownProcessor")
