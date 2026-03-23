# 微信公众号智能排版与发布工具

一款 AI 驱动的多 Agent 协作微信公众号排版系统，支持 OpenClaw 多 Skill 架构。

## 功能特性

- **多格式输入**：支持 PDF、Markdown、纯文本、微信公众号链接
- **AI 内容分析**：深度理解文本语义，识别结构、提取关键信息
- **AI 风格匹配**：从参考链接学习风格，或根据内容类型自动推荐
- **智能排版**：生成精美、响应式的微信公众号兼容 HTML
- **一键发布**：可选直接推送到公众号草稿箱

## 架构设计

```
┌─────────────────────────────────────────────────────────┐
│                    wechat-publisher                     │
│                      (主 Skill)                         │
│                                                          │
│   用户输入 → 意图分析 → 任务分解 → Agent 协作           │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   content    │ │    style     │ │    image     │
│  -analyzer   │ │  -extractor  │ │  -processor  │
│   内容分析    │ │   风格提取    │ │   图片处理   │
└──────┬───────┘ └──────┬───────┘ └──────┬───────┘
       │                │                │
       └────────────────┼────────────────┘
                        ▼
              ┌──────────────┐
              │   formatter  │
              │   排版生成    │
              └──────┬───────┘
                     │
                     ▼
              ┌──────────────┐
              │   publisher  │
              │   发布推送    │
              └──────────────┘
```

## 安装到 OpenClaw

### 方式一：使用 ClawHub（推荐）

```bash
# 未来支持从 ClawHub 直接安装
openclaw skills install wechat-publisher
```

### 方式二：手动安装到全局

```bash
# 克隆仓库
git clone https://github.com/wechat-publisher/wechat-publisher.git

# 复制到 OpenClaw 全局技能目录
cp -r wechat-publisher ~/.openclaw/skills/

# 或者复制到工作区
mkdir -p /skills
cp -r wechat-publisher /skills/
```

### 方式三：复制到特定项目

```bash
# 在项目根目录
mkdir -p .cursor/skills
cp -r wechat-publisher .cursor/skills/
```

## 配置

### 获取微信凭证

1. 登录 [微信公众平台](https://mp.weixin.qq.com)
2. 进入「设置与开发」→「基本配置」
3. 记录 AppID 和 AppSecret

### 配置方式

#### 方式一：OpenClaw 配置文件

编辑 `~/.openclaw/openclaw.json`：

```json
{
  "skills": {
    "entries": {
      "wechat-publisher": {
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

#### 方式二：环境变量

```bash
export WECHAT_APP_ID=wx1234567890
export WECHAT_APP_SECRET=your_secret_here
```

#### 方式三：配置文件

在 skill 目录创建 `config.json`：

```json
{
  "app_id": "wx1234567890",
  "app_secret": "your_secret_here"
}
```

## 使用方式

### 基本使用

```
用户: 帮我排版这篇 PDF
AI: 正在分析内容并排版...
```

### 指定风格

```
用户: 用科技风排版这个文件
AI: 检测到技术内容，选择科技风模板
```

### 参考链接

```
用户: 按这个链接的风格排版：
https://mp.weixin.qq.com/s/xxx
AI: 正在分析参考链接的风格...
```

### 发布到草稿箱

```
用户: 帮我排版并发布到公众号
AI: 排版完成，正在推送到草稿箱...
```

## 排版风格

### 预设模板

| 模板 | 适用场景 | 特点 |
|------|----------|------|
| 简约风 | 深度文章、资讯 | 简洁留白、专注内容 |
| 科技风 | 技术文章、评测 | 深色标题块、蓝色点缀 |
| 温暖风 | 生活随笔、情感 | 暖色调、宋体字 |

### AI 智能匹配

系统会根据内容自动推荐最合适的风格：
- 检测到代码 → 推荐科技风
- 检测到情感词汇 → 推荐温暖风
- 检测到新闻结构 → 推荐简约风

### 自定义指令

支持自然语言：
- "标题用红色，24px"
- "正文灰色，行距大一点"
- "重点部分加粗标注"

## 子 Skill 列表

| Skill | 职责 |
|-------|------|
| content-analyzer | AI 内容分析与提取 |
| style-extractor | AI 风格分析与提取 |
| image-processor | 图片提取与优化 |
| formatter | HTML 智能生成 |
| publisher | 微信草稿箱发布 |

## 开发

### 目录结构

```
wechat-publisher/
├── SKILL.md                    # 主 Skill 入口
├── openclaw.yaml              # OpenClaw 安装配置
├── README.md                  # 本文件
├── skills/
│   ├── content-analyzer/       # 内容分析 Skill
│   │   └── SKILL.md
│   ├── style-extractor/       # 风格提取 Skill
│   │   └── SKILL.md
│   ├── image-processor/       # 图片处理 Skill
│   │   └── SKILL.md
│   ├── formatter/             # 排版生成 Skill
│   │   └── SKILL.md
│   └── publisher/             # 发布 Skill
│       └── SKILL.md
└── references/                 # 参考文档
    ├── templates.md           # 排版模板详解
    └── wechat-api.md          # 微信 API 文档
```

### 扩展开发

1. **新增模板**：在 `references/templates.md` 添加新模板定义
2. **新增 Skill**：创建新目录并编写 `SKILL.md`
3. **修改主 Skill**：编辑 `SKILL.md` 中的工作流程

## 注意事项

- access_token 有效期 2 小时，系统会自动缓存复用
- 图片会自动压缩到适合手机查看的大小
- 仅支持推送到草稿箱，需用户在公众号后台手动发布
- 建议文章长度不超过 2 万字

## 错误处理

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| 40001 | access_token 无效 | 检查 AppID 和 AppSecret |
| 40013 | AppID 无效 | 确认公众号已认证 |
| 44002 | 内容为空 | 检查输入文件 |
| 44004 | 标题为空 | 提供 --title 参数 |

## 相关链接

- [微信公众平台](https://mp.weixin.qq.com)
- [OpenClaw 文档](https://docs.openclaw.ai)
- [ClawHub](https://clawhub.com)

## 许可证

MIT License
