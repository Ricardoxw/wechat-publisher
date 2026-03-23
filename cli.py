#!/usr/bin/env python3
"""
微信公众号排版与发布工具 CLI
命令行入口
"""

import sys
import json
import argparse
from pathlib import Path

# 导入本地模块
from src.wechat_api import create_publisher, WeChatAPIError
from src.pdf_processor import PDFProcessor, MarkdownProcessor
from src.formatter import Formatter


def cmd_format(args):
    """排版命令"""
    input_file = Path(args.input)
    output_file = Path(args.output) if args.output else None

    # 根据文件类型选择处理器
    if input_file.suffix.lower() == ".pdf":
        processor = PDFProcessor()
        content = processor.extract_all(str(input_file))
        content_json = processor.to_structured_json(content)
    elif input_file.suffix.lower() in (".md", ".markdown"):
        with open(input_file, "r", encoding="utf-8") as f:
            md_content = f.read()
        processor = MarkdownProcessor()
        segments = processor.parse(md_content)
        content_json = {
            "metadata": {
                "title": input_file.stem,
                "type": "other",
                "word_count": len(md_content),
                "reading_time": f"{len(md_content) // 500 + 1}分钟"
            },
            "structure": {
                "segments": [
                    {
                        "id": seg.id,
                        "type": seg.type,
                        "text": seg.text,
                        "level": seg.level,
                        "language": seg.language
                    }
                    for seg in segments
                ]
            },
            "images": []
        }
    else:
        # 纯文本
        with open(input_file, "r", encoding="utf-8") as f:
            text = f.read()
        content_json = {
            "metadata": {
                "title": input_file.stem,
                "type": "other",
                "word_count": len(text),
                "reading_time": f"{len(text) // 500 + 1}分钟"
            },
            "structure": {
                "segments": [
                    {"id": f"seg_{i:03d}", "type": "paragraph", "text": line, "level": 2}
                    for i, line in enumerate(text.split("\n")) if line.strip()
                ]
            },
            "images": []
        }

    # 解析自定义样式
    custom_styles = None
    if args.style:
        try:
            custom_styles = json.loads(args.style)
        except json.JSONDecodeError:
            print(f"警告: 自定义样式解析失败，将使用模板样式")

    # 格式化
    from src.formatter import format_from_json
    html = format_from_json(content_json, args.template, custom_styles)

    # 输出
    if output_file:
        output_file.write_text(html, encoding="utf-8")
        print(f"✅ 已保存到: {output_file}")
        if args.preview:
            print(f"\n📄 生成完成，可直接粘贴到公众号编辑器")
    else:
        print("\n" + "=" * 50)
        print("生成的 HTML:")
        print("=" * 50)
        print(html)

    return 0


def cmd_publish(args):
    """发布命令"""
    input_file = Path(args.input)

    # 读取 HTML 内容
    if input_file.suffix.lower() == ".html":
        html_content = input_file.read_text(encoding="utf-8")
        title = args.title or input_file.stem
    else:
        # 处理其他格式
        if input_file.suffix.lower() == ".pdf":
            processor = PDFProcessor()
            content = processor.extract_all(str(input_file))
            content_json = processor.to_structured_json(content)
        else:
            with open(input_file, "r", encoding="utf-8") as f:
                text = f.read()
            content_json = {
                "metadata": {
                    "title": args.title or input_file.stem,
                    "type": "other",
                    "word_count": len(text)
                },
                "structure": {
                    "segments": [
                        {"id": f"seg_{i:03d}", "type": "paragraph", "text": line, "level": 2}
                        for i, line in enumerate(text.split("\n")) if line.strip()
                    ]
                },
                "images": []
            }

        from src.formatter import format_from_json
        html_content = format_from_json(content_json, args.template)

        if args.output:
            Path(args.output).write_text(html_content, encoding="utf-8")
            print(f"📄 HTML 已保存到: {args.output}")

    # 创建发布者
    try:
        publisher = create_publisher(
            app_id=args.app_id,
            app_secret=args.app_secret,
            config_path=args.config
        )

        print(f"📤 正在推送到公众号草稿箱...")
        result = publisher.create_draft(
            title=title,
            content=html_content,
            author=args.author or "",
            digest=args.digest or ""
        )

        if result.get("success"):
            print(f"✅ 发布成功!")
            print(f"   media_id: {result.get('media_id')}")
            print(f"   链接: https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isEdit=1&share=1&lang=zh_CN")
        else:
            print(f"❌ 发布失败: {result.get('msg')}")
            return 1

    except WeChatAPIError as e:
        print(f"❌ API 错误: {e}")
        return 1
    except Exception as e:
        print(f"❌ 错误: {e}")
        return 1

    return 0


def cmd_list_templates(args):
    """列出模板命令"""
    print("可用排版模板:")
    print("-" * 40)
    for name in Formatter.list_templates():
        info = Formatter.get_template_info(name)
        print(f"\n📌 {info['name']}")
        print(f"   {info['description']}")
    print()
    return 0


def cmd_browser_login(args):
    """浏览器扫码登录"""
    print("🔐 浏览器模式 - 扫码登录")
    print("-" * 40)

    try:
        from src.browser_publisher import SyncBrowserPublisher

        publisher = SyncBrowserPublisher(
            cookies_file=args.cookies,
            headless=args.headless
        )

        try:
            success = publisher.login(timeout=args.timeout)
            if success:
                print("\n🎉 登录成功！Cookies 已保存")
                return 0
            else:
                print("\n❌ 登录失败或超时")
                return 1
        finally:
            publisher.close()

    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("\n请安装 Playwright:")
        print("  pip install playwright")
        print("  playwright install chromium")
        return 1


def cmd_browser_publish(args):
    """浏览器模式发布"""
    input_file = Path(args.input)

    # 读取 HTML 内容
    if input_file.suffix.lower() == ".html":
        html_content = input_file.read_text(encoding="utf-8")
        title = args.title or input_file.stem
    else:
        # 处理其他格式 -> 排版 -> 发布
        if input_file.suffix.lower() == ".pdf":
            processor = PDFProcessor()
            content = processor.extract_all(str(input_file))
            content_json = processor.to_structured_json(content)
        else:
            with open(input_file, "r", encoding="utf-8") as f:
                text = f.read()
            content_json = {
                "metadata": {
                    "title": args.title or input_file.stem,
                    "type": "other",
                    "word_count": len(text)
                },
                "structure": {
                    "segments": [
                        {"id": f"seg_{i:03d}", "type": "paragraph", "text": line, "level": 2}
                        for i, line in enumerate(text.split("\n")) if line.strip()
                    ]
                },
                "images": []
            }

        from src.formatter import format_from_json
        html_content = format_from_json(content_json, args.template)
        title = args.title or input_file.stem

        if args.output:
            Path(args.output).write_text(html_content, encoding="utf-8")
            print(f"📄 HTML 已保存到: {args.output}")

    # 浏览器发布
    try:
        from src.browser_publisher import SyncBrowserPublisher

        publisher = SyncBrowserPublisher(cookies_file=args.cookies)

        try:
            # 加载 cookies
            publisher._load_cookies()

            # 检查登录状态
            print("🔍 检查登录状态...")

            # 创建草稿
            print(f"📝 正在创建草稿: {title}")
            result = publisher.create_draft(
                title=title,
                content=html_content,
                author=args.author or "",
                digest=args.digest or ""
            )

            if result.get("success"):
                print(f"\n✅ 草稿创建成功!")
                print(f"   请前往公众号后台查看: https://mp.weixin.qq.com")
                return 0
            else:
                print(f"\n❌ 创建失败: {result.get('msg')}")
                return 1

        finally:
            publisher.close()

    except ImportError:
        print(f"❌ 缺少 Playwright 依赖")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="微信公众号文章排版与发布工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # === 排版功能 ===
  # 排版 PDF 文件
  python cli.py format article.pdf -o output.html --template 科技风

  # 排版 Markdown 文件
  python cli.py format article.md -o output.html

  # 使用自定义样式
  python cli.py format article.pdf --style '{"title": {"color": "red"}}'

  # 列出所有模板
  python cli.py list-templates

  # === API 模式发布 (需要 AppID/AppSecret) ===
  python cli.py publish article.pdf --title "文章标题" --author "作者"

  # === 浏览器模式发布 (扫码登录，无需 AppID) ===
  # 1. 先扫码登录
  python cli.py browser-login

  # 2. 发布草稿
  python cli.py browser-publish article.pdf --title "文章标题"
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # format 命令
    format_parser = subparsers.add_parser("format", help="排版文件")
    format_parser.add_argument("input", help="输入文件 (PDF/MD/TXT)")
    format_parser.add_argument("-o", "--output", help="输出 HTML 文件")
    format_parser.add_argument("-t", "--template", default="简约风",
                               choices=Formatter.list_templates(),
                               help="排版模板")
    format_parser.add_argument("-s", "--style", help="自定义样式 (JSON)")
    format_parser.add_argument("--preview", action="store_true",
                               help="生成后预览")
    format_parser.set_defaults(func=cmd_format)

    # publish 命令
    publish_parser = subparsers.add_parser("publish", help="发布到草稿箱")
    publish_parser.add_argument("input", help="输入文件")
    publish_parser.add_argument("-t", "--title", help="文章标题")
    publish_parser.add_argument("-a", "--author", help="作者")
    publish_parser.add_argument("-d", "--digest", help="摘要")
    publish_parser.add_argument("-o", "--output", help="保存 HTML 到文件")
    publish_parser.add_argument("--template", default="简约风",
                              choices=Formatter.list_templates())
    publish_parser.add_argument("--app-id", help="微信公众号 AppID")
    publish_parser.add_argument("--app-secret", help="微信公众号 AppSecret")
    publish_parser.add_argument("-c", "--config", help="配置文件路径")
    publish_parser.set_defaults(func=cmd_publish)

    # list-templates 命令
    list_parser = subparsers.add_parser("list-templates", help="列出可用模板")
    list_parser.set_defaults(func=cmd_list_templates)

    # browser-login 命令
    browser_login_parser = subparsers.add_parser("browser-login", help="浏览器扫码登录")
    browser_login_parser.add_argument(
        "--cookies", default=".wechat_cookies.json",
        help="Cookies 保存文件路径"
    )
    browser_login_parser.add_argument(
        "--timeout", type=int, default=120,
        help="登录超时时间（秒）"
    )
    browser_login_parser.add_argument(
        "--headless", action="store_true",
        help="无头模式运行（不显示浏览器）"
    )
    browser_login_parser.set_defaults(func=cmd_browser_login)

    # browser-publish 命令
    browser_pub_parser = subparsers.add_parser("browser-publish", help="浏览器模式发布草稿")
    browser_pub_parser.add_argument("input", help="输入文件 (PDF/MD/TXT/HTML)")
    browser_pub_parser.add_argument("-t", "--title", help="文章标题")
    browser_pub_parser.add_argument("-a", "--author", help="作者")
    browser_pub_parser.add_argument("-d", "--digest", help="摘要")
    browser_pub_parser.add_argument("-o", "--output", help="保存 HTML 到文件")
    browser_pub_parser.add_argument("--template", default="简约风",
                                    choices=Formatter.list_templates())
    browser_pub_parser.add_argument("--cookies", default=".wechat_cookies.json",
                                    help="Cookies 文件路径")
    browser_pub_parser.set_defaults(func=cmd_browser_publish)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
