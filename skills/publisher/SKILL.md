---
name: publisher
version: 1.0.0
author: wechat-publisher
description: 微信公众号草稿箱发布工具。将排版好的 HTML 文章推送到公众号草稿箱，支持作者、摘要、封面图等完整参数。AI 增强：智能生成摘要、自动提取关键词、优化草稿设置。
triggers:
  - 推送草稿箱
  - 公众号发布
  - 微信 API
  - 发布文章
  - 推送到公众号
tools:
  - http
  - filesystem
metadata:
  openclaw:
    requires:
      env:
        - WECHAT_APP_ID
        - WECHAT_APP_SECRET
    primaryEnv: WECHAT_APP_ID
    skillKey: publisher
---

# 微信公众号发布子 Skill

## 职责

将排版好的 HTML 文章安全、可靠地推送到微信公众号草稿箱。

**AI 增强能力：**
- 智能摘要：从文章内容自动生成摘要
- 关键词提取：自动识别文章关键词
- 封面建议：根据内容推荐封面风格
- 发布预览：生成草稿预览链接

## 工作流程

```
接收 HTML 内容 → AI 增强（如需要）→ 获取 Token → 创建草稿 → 返回结果
```

## API 调用

### 1. 获取 Access Token

```python
import requests
import time

class WeChatPublisher:
    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.access_token = None
        self.token_expires = 0
        self.token_path = ".access_token_cache"  # 缓存文件
    
    def get_access_token(self) -> str:
        """获取 access_token，带缓存"""
        # 检查内存缓存
        if self.access_token and time.time() < self.token_expires:
            return self.access_token
        
        # 检查文件缓存
        cached = self._load_token_cache()
        if cached and time.time() < cached["expires"]:
            self.access_token = cached["token"]
            self.token_expires = cached["expires"]
            return self.access_token
        
        # 请求新 token
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.app_id,
            "secret": self.app_secret
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if "access_token" in data:
            self.access_token = data["access_token"]
            # 提前 5 分钟过期，留出刷新时间
            self.token_expires = time.time() + data.get("expires_in", 7200) - 300
            
            # 保存到缓存
            self._save_token_cache(self.access_token, self.token_expires)
            
            return self.access_token
        else:
            error_msg = data.get("errmsg", "Unknown error")
            raise Exception(f"获取 access_token 失败: {error_msg}")
    
    def _load_token_cache(self):
        """加载 token 缓存"""
        try:
            import json
            if os.path.exists(self.token_path):
                with open(self.token_path, "r") as f:
                    cached = json.load(f)
                    return cached
        except:
            pass
        return None
    
    def _save_token_cache(self, token, expires):
        """保存 token 缓存"""
        try:
            import json
            with open(self.token_path, "w") as f:
                json.dump({"token": token, "expires": expires}, f)
        except:
            pass
```

### 2. 创建草稿

```python
def create_draft(self, title: str, content: str,
                author: str = "",
                digest: str = "",
                thumb_media_id: str = "",
                need_open_comment: int = 1,
                only_fans_can_comment: int = 0) -> dict:
    """
    创建草稿箱文章
    
    参数：
    - title: 文章标题
    - content: HTML 内容
    - author: 作者
    - digest: 摘要（不填则自动生成）
    - thumb_media_id: 封面图片 media_id（可选）
    - need_open_comment: 是否打开评论（0/1）
    - only_fans_can_comment: 是否仅粉丝可评论（0/1）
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
        raise Exception(f"创建草稿失败: {error_info}")

def _get_error_info(self, errcode):
    """获取错误信息"""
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
```

### 3. AI 增强：生成摘要

```javascript
const DIGEST_GENERATION_PROMPT = `
根据文章内容，生成简洁有力的摘要。

文章标题：${title}
文章内容：${content}

要求：
1. 长度：40-80 字
2. 突出文章的核心价值
3. 吸引读者点击
4. 不重复标题

生成摘要：
{
  "digest": "摘要内容...",
  "keywords": ["关键词1", "关键词2", "关键词3"]
}
`
```

### 4. 生成预览链接

```python
def generate_preview_url(self, media_id: str) -> str:
    """生成草稿预览链接"""
    # 注意：微信没有直接的预览 API，需要通过前端生成
    # 用户可以在公众号后台预览
    return f"https://mp.weixin.qq.com/cgi-bin/readtemplate?t=姆斯基草稿预览&content={media_id}"
```

## 配置方式

### 方式一：OpenClaw 配置（推荐）

在 `~/.openclaw/openclaw.json` 中配置：

```json
{
  "skills": {
    "entries": {
      "publisher": {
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

### 方式四：调用参数

```python
publisher = WeChatPublisher(
    app_id="wx1234567890",
    app_secret="your_secret_here"
)
```

## 输入格式

```json
{
  "title": "文章标题",
  "author": "作者名",
  "content": "<!DOCTYPE html>...</html>",
  "digest": "文章摘要（可选，不填则 AI 生成）",
  "thumb_media_id": "封面图 media_id（可选）",
  "options": {
    "open_comment": true,
    "fans_only_comment": false
  }
}
```

## 输出格式

### 成功

```json
{
  "success": true,
  "media_id": "xxxxx",
  "preview_url": "https://mp.weixin.qq.com/...",
  "message": "已成功推送到草稿箱",
  "ai_enhanced": {
    "digest_generated": true,
    "digest": "AI 生成的摘要...",
    "keywords": ["关键词1", "关键词2"]
  }
}
```

### 失败

```json
{
  "success": false,
  "error": {
    "code": 40001,
    "message": "access_token 无效或已过期"
  },
  "suggestion": "请检查 WECHAT_APP_ID 和 WECHAT_APP_SECRET 配置"
}
```

## AI 增强功能

### 自动摘要生成

```javascript
function generateSmartDigest(content) {
    // 使用 AI 分析内容
    const prompt = `
分析以下公众号文章，生成吸引人的摘要。

标题：${title}
正文：${content.substring(0, 2000)}

要求：
- 40-80 字
- 突出文章价值
- 吸引点击
- 中文输出
    `;
    
    // 调用 AI（根据实际使用的 AI 服务）
    return callAI(prompt);
}
```

### 自动关键词提取

```javascript
function extractKeywords(content) {
    const prompt = `
从以下文章中提取 3-5 个核心关键词。

${content.substring(0, 2000)}

要求：
- 选择最能代表文章主题的词
- 使用中文
- 返回 JSON 数组
    `;
    
    return callAI(prompt);
}
```

### 封面建议

```javascript
function suggestCover(title, content) {
    const prompt = `
根据文章内容，推荐封面图片风格。

标题：${title}
类型：${detectType(content)}

可选封面风格：
1. 清新简约 - 白色背景 + 标题文字
2. 科技感 - 深色背景 + 几何图形
3. 温暖人文 - 暖色调 + 场景图片
4. 专业商务 - 蓝色调 + 图表元素

输出：
{
  "style": "风格名称",
  "colors": ["#颜色1", "#颜色2"],
  "suggestion": "建议描述"
}
    `;
    
    return callAI(prompt);
}
```

## 使用示例

### 基本发布

```
推送文章到草稿箱：
- 标题：AI 入门指南
- 作者：张三
- 内容：{html_content}
```

### 带 AI 摘要

```
发布文章，自动生成摘要：
- 标题：Python 教程
- 内容：{html}
- AI 生成摘要：true
```

### 完整参数

```
完整参数发布：
- 标题：深度学习入门
- 作者：李四
- 摘要：本文介绍深度学习的基本概念...
- 封面：使用默认封面
- 评论：开启
```

## 错误处理

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 40001 | access_token 无效 | 重新获取 token |
| 40013 | AppID 无效 | 检查 AppID 配置 |
| 41002 | 缺少 appid | 检查环境变量 |
| 41004 | 缺少 secret | 检查环境变量 |
| 44002 | 内容为空 | 检查 HTML 内容 |
| 44004 | 标题为空 | 提供标题参数 |
| 40006 | 封面无效 | 检查 thumb_media_id |

### 错误处理代码

```python
ERROR_MESSAGES = {
    40001: "access_token 无效或已过期，请检查 AppID 和 AppSecret",
    40013: "AppID 无效，请确认使用的是正确的公众号 AppID",
    41002: "缺少 appid 参数，请提供微信公众号 AppID",
    41004: "缺少 secret 参数，请提供微信公众号 AppSecret",
    44002: "文章内容为空，请检查 HTML 内容是否有效",
    44004: "文章标题为空，请提供标题参数",
    40006: "thumb_media_id 无效，请使用公众号素材库中的图片"
}

def handle_error(errcode, errmsg=None):
    if errcode in ERROR_MESSAGES:
        return {
            "code": errcode,
            "message": ERROR_MESSAGES[errcode],
            "suggestion": ERROR_MESSAGES[errcode]
        }
    return {
        "code": errcode,
        "message": errmsg or f"未知错误: {errcode}",
        "suggestion": "请检查配置或稍后重试"
    }
```

## 草稿箱说明

1. **位置**：登录微信公众平台 → 内容与互动 → 草稿箱
2. **编辑**：在草稿箱中可以继续编辑修改
3. **发布**：编辑完成后点击群发
4. **限制**：草稿箱最多保存 100 篇

## 安全建议

1. **不要泄露 AppSecret**：AppSecret 等同于公众号密码
2. **使用环境变量**：避免将凭证写入代码
3. **限制 Token 访问**：只在必要时刷新 token
4. **定期更换**：建议定期更换 AppSecret
5. **审计日志**：记录所有发布操作

## 高级功能

### 批量发布

```python
def batch_publish(self, articles: List[dict]) -> List[dict]:
    """批量发布多篇文章"""
    results = []
    for article in articles:
        try:
            result = self.create_draft(**article)
            results.append({"success": True, "result": result})
        except Exception as e:
            results.append({"success": False, "error": str(e)})
    return results
```

### 更新草稿

```python
def update_draft(self, media_id: str, article: dict) -> dict:
    """更新已有草稿"""
    # 注意：微信草稿 API 不支持更新，需要删除后重新创建
    # 1. 先获取原草稿内容
    # 2. 删除原草稿
    # 3. 使用新内容创建草稿
    pass
```

### 草稿列表

```python
def list_drafts(self, offset: int = 0, count: int = 20) -> dict:
    """获取草稿列表"""
    token = self.get_access_token()
    url = f"https://api.weixin.qq.com/cgi-bin/draft/count?access_token={token}"
    
    response = requests.get(url)
    total = response.json().get("total_count", 0)
    
    # 获取详细列表需要其他接口或前端
    return {"total": total, "drafts": []}
```

## 性能考虑

1. **Token 缓存**：避免频繁请求 token
2. **批量操作**：多篇文章批量处理
3. **异步处理**：长时间操作异步执行
4. **重试机制**：网络问题自动重试

## 与其他 Skill 协作

### 从 formatter 接收

```javascript
// 接收排版好的 HTML
{
  "html": generatedHTML,
  "title": metadata.title,
  "author": metadata.author || "默认作者",
  "word_count": metadata.word_count
}
```

### 返回结果

```javascript
// 发布结果
{
  "success": true,
  "media_id": "xxxxx",
  "preview_url": "预览链接",
  "stats": {
    "word_count": 1234,
    "image_count": 5,
    "published_at": "2024-01-01T12:00:00Z"
  }
}
```

## 相关链接

- [微信公众平台](https://mp.weixin.qq.com)
- [草稿箱接口文档](https://developers.weixin.qq.com/doc/offiaccount/Draft_Box/Add_draft.html)
- [Access Token 文档](https://developers.weixin.qq.com/doc/offiaccount/Access_Token/Get_access_token.html)
