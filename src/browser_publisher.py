#!/usr/bin/env python3
"""
微信公众号浏览器自动化发布模块
使用 Playwright 实现扫码登录，无需 AppID/AppSecret
"""

import json
import os
import time
import base64
from pathlib import Path
from typing import Optional, Dict, List
from dataclasses import dataclass


@dataclass
class DraftInfo:
    """草稿信息"""
    app_id: str
    title: str
    author: str = ""
    digest: str = ""
    cover_url: str = ""
    content: str = ""


class BrowserPublisher:
    """浏览器自动化发布器"""

    LOGIN_URL = "https://mp.weixin.qq.com/"
    DRAFT_URL = "https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isEdit=1&lang=zh_CN&token="
    COOKIE_FILE = ".wechat_cookies.json"

    def __init__(
        self,
        cookies_file: str = None,
        headless: bool = False,
        browser_type: str = "chromium"
    ):
        """
        初始化浏览器发布器

        Args:
            cookies_file: Cookies 保存文件路径
            headless: 是否无头模式运行
            browser_type: 浏览器类型 (chromium/firefox/webkit)
        """
        self.cookies_file = cookies_file or self.COOKIE_FILE
        self.headless = headless
        self.browser_type = browser_type
        self.browser = None
        self.context = None
        self.page = None

    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self._init_browser()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()

    def _check_playwright(self) -> bool:
        """检查 Playwright 是否安装"""
        try:
            from playwright.sync_api import sync_playwright
            return True
        except ImportError:
            return False

    def _init_playwright(self):
        """确保 Playwright 已安装"""
        if not self._check_playwright():
            raise ImportError(
                "请先安装 Playwright:\n"
                "pip install playwright\n"
                "playwright install chromium"
            )

    async def _init_browser(self):
        """初始化浏览器"""
        self._init_playwright()

        from playwright.async_api import async_playwright

        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-infobars',
                '--no-sandbox'
            ]
        )

        # 加载已保存的 cookies
        self.context = await self.browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )

        await self._load_cookies()

    async def _load_cookies(self):
        """加载保存的 Cookies"""
        cookie_path = Path(self.cookies_file)
        if cookie_path.exists():
            try:
                cookies = json.loads(cookie_path.read_text(encoding="utf-8"))
                await self.context.add_cookies(cookies)
                print(f"✅ 已加载 {len(cookies)} 个 Cookies")
            except (json.JSONDecodeError, IOError) as e:
                print(f"⚠️ Cookie 文件读取失败: {e}")

    async def _save_cookies(self):
        """保存 Cookies"""
        cookies = await self.context.cookies()
        Path(self.cookies_file).write_text(
            json.dumps(cookies, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print(f"✅ 已保存 {len(cookies)} 个 Cookies 到 {self.cookies_file}")

    async def close(self):
        """关闭浏览器"""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()

    async def login(self, timeout: int = 120) -> bool:
        """
        扫码登录

        Args:
            timeout: 超时时间（秒）

        Returns:
            是否登录成功
        """
        print("📱 正在打开微信公众平台...")

        self.page = await self.context.new_page()
        await self.page.goto(self.LOGIN_URL, wait_until="networkidle")

        # 检查是否已登录
        if await self._check_logged_in():
            print("✅ 已登录状态")
            await self._save_cookies()
            return True

        # 等待扫码
        print("⏳ 请在 2 分钟内使用微信扫码登录...")
        print("   等待扫码中...")

        try:
            # 等待登录完成（检查 URL 变化或页面内容）
            start_time = time.time()
            while time.time() - start_time < timeout:
                if await self._check_logged_in():
                    print("✅ 扫码成功！")
                    await self._save_cookies()
                    return True

                # 检查是否有二维码
                try:
                    qr_code = await self.page.query_selector('.qrcode img')
                    if qr_code:
                        # 获取二维码图片并保存
                        qr_src = await qr_code.get_attribute('src')
                        if qr_src and qr_src.startswith('data:image'):
                            # 保存二维码到本地
                            img_data = qr_src.split(',')[1]
                            img_bytes = base64.b64decode(img_data)
                            Path('.wechat_qrcode.png').write_bytes(img_bytes)
                            print("📷 二维码已保存到 .wechat_qrcode.png")
                except Exception:
                    pass

                await self.page.wait_for_timeout(1000)

            print("❌ 登录超时")
            return False

        except Exception as e:
            print(f"❌ 登录过程出错: {e}")
            return False

    async def _check_logged_in(self) -> bool:
        """检查是否已登录"""
        try:
            current_url = self.page.url
            # 已登录会跳转到后台页面
            if 'mp.weixin.qq.com' in current_url and 'login' not in current_url:
                # 尝试检查页面内容
                title = await self.page.title()
                if '微信公众平台' in title or '公众号' in title:
                    return True
            return False
        except Exception:
            return False

    async def is_logged_in(self) -> bool:
        """检查登录状态"""
        if not self.browser:
            await self._init_browser()

        self.page = await self.context.new_page()
        await self.page.goto(self.LOGIN_URL, wait_until="networkidle", timeout=10000)

        try:
            # 检查是否有"登录"相关元素
            login_btn = await self.page.query_selector('a[href*="login"]')
            if login_btn:
                return False
            # 检查是否跳转到后台
            if 'mp.weixin.qq.com' in self.page.url and 'token' in self.page.url:
                return True
            return await self._check_logged_in()
        except Exception:
            return False

    async def get_drafts(self) -> List[Dict]:
        """获取草稿箱列表"""
        print("📋 正在获取草稿列表...")

        await self.page.goto(
            "https://mp.weixin.qq.com/cgi-bin/appmsg?t=message/list&lang=zh_CN&token=&pagesize=20&pageidx=0&type=99&action=list",
            wait_until="networkidle"
        )

        # 提取草稿数据
        content = await self.content()
        # 解析 JSON 数据
        try:
            # 从页面中提取数据
            data_match = content.split('appmsg_list":')[1].split(',"file_count')[0] if 'appmsg_list"' in content else "[]"
            return json.loads(f"[{data_match}]")
        except (IndexError, json.JSONDecodeError):
            return []

    async def create_draft(
        self,
        title: str,
        content: str,
        author: str = "",
        digest: str = "",
        cover_url: str = ""
    ) -> Dict:
        """
        创建草稿

        Args:
            title: 文章标题
            content: HTML 内容
            author: 作者
            digest: 摘要
            cover_url: 封面图 URL

        Returns:
            结果字典
        """
        print(f"📝 正在创建草稿: {title}")

        # 访问草稿编辑页面
        await self.page.goto(
            "https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isEdit=1&lang=zh_CN&token=&share=1",
            wait_until="networkidle"
        )

        # 等待编辑器加载
        await self.page.wait_for_timeout(2000)

        try:
            # 填写标题
            title_input = await self.page.query_selector('#title')
            if title_input:
                await title_input.fill(title)
                print("   ✅ 标题已填写")

            # 填写作者（如果有）
            if author:
                author_input = await self.page.query_selector('#author')
                if author_input:
                    await author_input.fill(author)
                    print("   ✅ 作者已填写")

            # 填写正文 - 使用富文本编辑器
            # 切换到可视化编辑模式
            edit_area = await self.page.query_selector('#ueditor_0')
            if not edit_area:
                edit_area = await self.page.query_selector('.edit_area')

            if edit_area:
                await edit_area.click()
                # 清空内容并输入
                await self.page.keyboard.press('Control+a')
                await self.page.keyboard.type(content[:5000])  # 限制长度
                print("   ✅ 正文已填写")

            # 填写摘要
            if digest:
                digest_input = await self.page.query_selector('#digest')
                if digest_input:
                    await digest_input.fill(digest)
                    print("   ✅ 摘要已填写")

            # 上传封面（如果有本地图片）
            # 这里简化处理，实际需要处理图片上传

            # 保存草稿
            save_btn = await self.page.query_selector('.btn_primary:has-text("保存")')
            if save_btn:
                await save_btn.click()
                await self.page.wait_for_timeout(2000)
                print("   ✅ 草稿已保存")
                return {"success": True, "msg": "草稿保存成功"}

            return {"success": False, "msg": "未找到保存按钮"}

        except Exception as e:
            return {"success": False, "msg": str(e)}

    async def content(self) -> str:
        """获取页面内容"""
        return await self.page.content()

    def save_session(self):
        """手动保存会话"""
        if self.context:
            # 在同步方式下无法直接获取 cookies，需要改造
            print("请使用 async with 或手动调用 _save_cookies")


class SyncBrowserPublisher:
    """同步版本的浏览器发布器"""

    def __init__(
        self,
        cookies_file: str = None,
        headless: bool = False
    ):
        self.cookies_file = cookies_file or BrowserPublisher.COOKIE_FILE
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None

    def _check_playwright(self) -> bool:
        try:
            from playwright.sync_api import sync_playwright
            return True
        except ImportError:
            return False

    def ensure_playwright(self):
        if not self._check_playwright():
            raise ImportError(
                "请先安装 Playwright:\n"
                "pip install playwright\n"
                "playwright install chromium"
            )

    def login(self, timeout: int = 120) -> bool:
        """同步版本的扫码登录"""
        self.ensure_playwright()

        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            self.browser = p.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
            self.context = self.browser.new_context(
                viewport={'width': 1280, 'height': 800}
            )

            # 加载 cookies
            self._load_cookies()

            self.page = self.context.new_page()
            self.page.goto(BrowserPublisher.LOGIN_URL, wait_until="networkidle")

            # 检查是否已登录
            if self._check_logged_in():
                print("✅ 已登录状态")
                self._save_cookies()
                return True

            print("⏳ 请使用微信扫码登录...")
            print("   等待扫码中...")

            start_time = time.time()
            while time.time() - start_time < timeout:
                if self._check_logged_in():
                    print("✅ 扫码成功！")
                    self._save_cookies()
                    return True
                time.sleep(1)

            return False

    def _check_logged_in(self) -> bool:
        try:
            url = self.page.url
            if 'mp.weixin.qq.com' in url and 'login' not in url:
                return True
            return False
        except Exception:
            return False

    def _load_cookies(self):
        cookie_path = Path(self.cookies_file)
        if cookie_path.exists():
            try:
                cookies = json.loads(cookie_path.read_text(encoding="utf-8"))
                self.context.add_cookies(cookies)
                print(f"✅ 已加载 Cookies")
            except Exception:
                pass

    def _save_cookies(self):
        cookies = self.context.cookies()
        Path(self.cookies_file).write_text(
            json.dumps(cookies, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print(f"✅ Cookies 已保存")

    def create_draft(
        self,
        title: str,
        content: str,
        author: str = "",
        digest: str = ""
    ) -> Dict:
        """同步版本创建草稿"""
        if not self.page:
            raise RuntimeError("请先调用 login() 方法")

        print(f"📝 正在创建草稿: {title}")

        # 访问编辑页面
        self.page.goto(
            "https://mp.weixin.qq.com/cgi-bin/appmsg?t=media/appmsg_edit_v2&action=edit&isEdit=1&lang=zh_CN",
            wait_until="networkidle"
        )
        time.sleep(2)

        try:
            # 填写标题
            self.page.fill('#title', title)
            print("   ✅ 标题已填写")

            # 填写作者
            if author:
                self.page.fill('#author', author)
                print("   ✅ 作者已填写")

            # 填写正文
            self.page.click('.edit_area')
            self.page.keyboard.press('Control+a')
            self.page.keyboard.type(content[:5000])
            print("   ✅ 正文已填写")

            # 填写摘要
            if digest:
                self.page.fill('#digest', digest)
                print("   ✅ 摘要已填写")

            # 点击保存
            self.page.click('.btn_primary:has-text("保存")')
            self.page.wait_for_timeout(2000)
            print("   ✅ 草稿已保存")

            return {"success": True, "msg": "草稿保存成功"}

        except Exception as e:
            return {"success": False, "msg": str(e)}

    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.close()


# CLI 入口函数
def login_browser():
    """登录命令"""
    publisher = SyncBrowserPublisher(headless=False)

    try:
        success = publisher.login(timeout=120)
        if success:
            print("\n🎉 登录成功！Cookies 已保存")
            return 0
        else:
            print("\n❌ 登录失败或超时")
            return 1
    finally:
        publisher.close()


def publish_browser(title: str, content: str, author: str = "", digest: str = ""):
    """发布命令"""
    publisher = SyncBrowserPublisher()

    try:
        # 先加载 cookies
        publisher._load_cookies()

        # 尝试访问页面检查登录状态
        with publisher.browser.contexts()[0].new_page() as page:
            page.goto(BrowserPublisher.LOGIN_URL, wait_until="networkidle", timeout=10000)

            if 'login' in page.url:
                print("❌ 未登录，请先运行 login 命令")
                return {"success": False, "msg": "未登录"}

        # 创建草稿
        return publisher.create_draft(title, content, author, digest)

    except Exception as e:
        return {"success": False, "msg": str(e)}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="微信浏览器自动化发布工具")
    subparsers = parser.add_subparsers(dest="command")

    # login 命令
    login_parser = subparsers.add_parser("login", help="扫码登录")

    # publish 命令
    pub_parser = subparsers.add_parser("publish", help="发布草稿")
    pub_parser.add_argument("title", help="文章标题")
    pub_parser.add_argument("-c", "--content", required=True, help="HTML 内容文件")
    pub_parser.add_argument("-a", "--author", help="作者")
    pub_parser.add_argument("-d", "--digest", help="摘要")

    args = parser.parse_args()

    if args.command == "login":
        exit(login_browser())
    elif args.command == "publish":
        content = Path(args.content).read_text(encoding="utf-8")
        result = publish_browser(args.title, content, args.author, args.digest)
        print(result)
    else:
        parser.print_help()
