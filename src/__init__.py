"""
微信公众号排版工具包
"""

from .wechat_api import WeChatAPI, WeChatAPIError, create_publisher
from .pdf_processor import PDFProcessor, MarkdownProcessor, PDFContent, TextSegment, ImageInfo
from .formatter import Formatter, format_from_json

__version__ = "1.0.0"
__all__ = [
    "WeChatAPI",
    "WeChatAPIError",
    "create_publisher",
    "PDFProcessor",
    "MarkdownProcessor",
    "PDFContent",
    "TextSegment",
    "ImageInfo",
    "Formatter",
    "format_from_json",
]

# 可选模块，需要额外安装 playwright
try:
    from .browser_publisher import BrowserPublisher, SyncBrowserPublisher
    __all__.extend(["BrowserPublisher", "SyncBrowserPublisher"])
except ImportError:
    pass
