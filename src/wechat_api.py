#!/usr/bin/env python3
"""
微信公众号 API 封装
处理 access_token 获取、缓存和草稿箱操作
"""

import json
import time
import requests
from pathlib import Path
from typing import Optional, Dict, Any


class WeChatAPI:
    """微信公众号 API 封装类"""

    def __init__(
        self,
        app_id: str,
        app_secret: str,
        token_cache_path: str = ".wechat_token_cache.json"
    ):
        self.app_id = app_id
        self.app_secret = app_secret
        self.token_cache_path = Path(token_cache_path)
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0

    def get_access_token(self, force_refresh: bool = False) -> str:
        """
        获取 access_token，带内存和文件缓存

        Args:
            force_refresh: 强制刷新 token

        Returns:
            access_token 字符串

        Raises:
            Exception: 获取失败时抛出
        """
        current_time = time.time()

        # 检查内存缓存
        if not force_refresh and self._access_token:
            if current_time < self._token_expires_at:
                return self._access_token

        # 检查文件缓存
        if not force_refresh:
            cached = self._load_token_cache()
            if cached and current_time < cached["expires_at"]:
                self._access_token = cached["token"]
                self._token_expires_at = cached["expires_at"]
                return self._access_token

        # 请求新 token
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.app_id,
            "secret": self.app_secret
        }

        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if "access_token" not in data:
            error_msg = data.get("errmsg", "Unknown error")
            raise WeChatAPIError(
                f"获取 access_token 失败: {error_msg}",
                errcode=data.get("errcode")
            )

        self._access_token = data["access_token"]
        # 提前 5 分钟过期，留出刷新时间
        expires_in = data.get("expires_in", 7200)
        self._token_expires_at = current_time + expires_in - 300

        # 保存到缓存
        self._save_token_cache(self._access_token, self._token_expires_at)

        return self._access_token

    def _load_token_cache(self) -> Optional[Dict]:
        """加载 token 缓存"""
        try:
            if self.token_cache_path.exists():
                with open(self.token_cache_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
        return None

    def _save_token_cache(self, token: str, expires_at: float) -> None:
        """保存 token 缓存"""
        try:
            with open(self.token_cache_path, "w", encoding="utf-8") as f:
                json.dump({"token": token, "expires_at": expires_at}, f)
        except IOError:
            pass

    def create_draft(
        self,
        title: str,
        content: str,
        author: str = "",
        digest: str = "",
        thumb_media_id: str = "",
        need_open_comment: int = 1,
        only_fans_can_comment: int = 0
    ) -> Dict[str, Any]:
        """
        创建草稿箱文章

        Args:
            title: 文章标题
            content: HTML 内容
            author: 作者
            digest: 摘要
            thumb_media_id: 封面图片 media_id
            need_open_comment: 是否打开评论 (0/1)
            only_fans_can_comment: 是否仅粉丝可评论 (0/1)

        Returns:
            包含 success、media_id 等字段的字典
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"

        article = {
            "title": title,
            "author": author,
            "digest": digest,
            "content": content,
            "content_source_url": "",
            "thumb_media_id": thumb_media_id,
            "need_open_comment": need_open_comment,
            "only_fans_can_comment": only_fans_can_comment,
            "show_cover_pic": 1 if thumb_media_id else 0
        }

        payload = {"articles": [article]}

        response = requests.post(url, json=payload, timeout=30)
        result = response.json()

        if result.get("errcode") == 0:
            return {
                "success": True,
                "media_id": result.get("media_id"),
                "msg": result.get("errmsg", "success")
            }
        else:
            error_info = self._get_error_info(result.get("errcode"))
            raise WeChatAPIError(
                f"创建草稿失败: {error_info}",
                errcode=result.get("errcode")
            )

    def upload_thumb_image(self, image_path: str) -> str:
        """
        上传封面图片到素材库

        Args:
            image_path: 图片文件路径

        Returns:
            thumb_media_id

        Raises:
            WeChatAPIError: 上传失败时抛出
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/media/upload?access_token={token}&type=image"

        with open(image_path, "rb") as f:
            files = {"media": f}
            response = requests.post(url, files=files, timeout=60)

        result = response.json()

        if result.get("errcode") == 0:
            return result.get("media_id")
        else:
            raise WeChatAPIError(
                f"封面上传失败: {result.get('errmsg')}",
                errcode=result.get("errcode")
            )

    @staticmethod
    def _get_error_info(errcode: int) -> str:
        """获取错误码对应的中文说明"""
        errors = {
            40001: "access_token 无效或已过期",
            40013: "AppID 无效",
            41002: "缺少 appid 参数",
            41004: "缺少 secret 参数",
            44002: "内容为空",
            44004: "标题为空",
            40006: "thumb_media_id 无效"
        }
        return errors.get(errcode, f"未知错误码: {errcode}")


class WeChatAPIError(Exception):
    """微信 API 异常"""

    def __init__(self, message: str, errcode: int = None):
        super().__init__(message)
        self.errcode = errcode


# 便捷函数
def create_publisher(
    app_id: str = None,
    app_secret: str = None,
    config_path: str = None
) -> WeChatAPI:
    """
    创建 WeChatAPI 实例

    Args:
        app_id: 微信公众号 AppID
        app_secret: 微信公众号 AppSecret
        config_path: 配置文件路径（JSON 格式）

    Returns:
        WeChatAPI 实例
    """
    import os

    # 优先级：参数 > 环境变量 > 配置文件
    app_id = app_id or os.environ.get("WECHAT_APP_ID")
    app_secret = app_secret or os.environ.get("WECHAT_APP_SECRET")

    if not app_id or not app_secret:
        if config_path and Path(config_path).exists():
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                app_id = app_id or config.get("app_id")
                app_secret = app_secret or config.get("app_secret")

    if not app_id or not app_secret:
        raise ValueError(
            "缺少微信公众号凭证。请提供 app_id 和 app_secret，"
            "或设置 WECHAT_APP_ID 和 WECHAT_APP_SECRET 环境变量，"
            "或创建配置文件。"
        )

    return WeChatAPI(app_id, app_secret)


if __name__ == "__main__":
    # 简单测试
    print("WeChatAPI 模块测试")
    print(f"WeChatAPI 版本: 1.0.0")
    print("请通过 CLI 或其他模块调用")
