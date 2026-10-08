# ✍️ wechat-typesetting-cy — 微信公众号多模板排版技能

将纯文本或 Markdown 自动转换为精美排版的 HTML，直接复制粘贴到公众号编辑器即可发布。

![13 套风格模板总览](assets/preview-13-templates.png)

> 上图为 13 套模板的真实渲染效果（本地克隆后打开 `preview.html` 可交互浏览）

## 功能特性

- **13 套视觉模板** — 覆盖教程、分析、新闻、文艺、科技、极简等各种文章类型
- **自动选模板** — 根据文章内容智能匹配最合适的模板
- **全内联样式** — 生成的 HTML 完全兼容微信公众号编辑器
- **浏览器预览** — 自动打开浏览器预览排版效果，所见即所得
- **一键推送草稿箱** — 支持通过 API 直接推送到公众号草稿箱
- **排版检查** — 对已有 HTML 进行规范性检查并给出改进建议

## 可用模板

| 模板 | 视觉风格 | 适合内容 |
|------|----------|----------|
| `blue-minimal` | 白底蓝色，衬线字体，杂志感 | 深度分析、思考、随笔、观点文 |
| `mono-gray` | 白底墨黑灰单色系，无衬线，瑞士极简 | 深度观点、分析、评论，极简党首选 |
| `dark-tech` | 黑底橙红，无衬线，卡片化 | 产品介绍、科技报道、数据驱动 |
| `warm-tutorial` | 暖白底橙色，无衬线，教程风 | 教程、踩坑实录、工具推荐、step-by-step |
| `indigo-porcelain` | 浅灰底靛蓝，衬线字体，科技人文 | 研究报告、数据分析、AI基础设施 |
| `kraft-paper` | 卡其底深棕，衬线字体，手工文艺 | 个人随笔、踩坑记录、手作回忆 |
| `swiss-blue` | 纯白底克莱因蓝，无衬线，瑞士国际风 | 产品发布、工具推荐、硬核技术文 |
| `swiss-green` | 纯白底柠檬绿，无衬线，瑞士国际风 | 新工具体验、AI快讯、动态更新 |
| `noir-gothic` | 纯黑底金色/暗红，衬线，暗黑哥特风 | 音乐评论、影评、创意写作、个人感悟 |
| `ink-wash` | 宣纸底墨黑/朱砂红，宋体，水墨中国风 | 中国文化、国学、中医、节日内容 |
| `fantasy-dream` | 薰衣草白底柔粉/紫，圆润无衬线，梦幻风 | 创意灵感、梦想故事、音乐分享、生活方式 |
| `cyberpunk-neon` | 深蓝黑底霓虹青/粉，等宽+无衬线，赛博风 | AI前沿、Web3、黑客文化、编程文化 |
| `retro-press` | 泛黄纸色墨黑/深红，旧衬线，复古报纸风 | 新闻周报、月度盘点、行业速递 |

## 安装使用

### 添加为 Claude Code 技能

```bash
# 方式一：通过 claude skill 命令安装
claude skill add --url https://github.com/CY-CHENYUE/wechat-typesetting-cy

# 方式二：手动添加
# 将本仓库克隆到本地，在 Claude Code 的 settings.json 中添加技能路径
```

### 环境变量配置（草稿箱推送功能）

如需使用「一键推送草稿箱」功能，需配置以下环境变量：

```bash
# Windows
setx WECHAT_APPID "你的AppID"
setx WECHAT_APPSECRET "你的AppSecret"

# macOS/Linux
export WECHAT_APPID="你的AppID"
export WECHAT_APPSECRET="你的AppSecret"
```

> 在微信公众平台 → 基本配置 中获取 AppID 和 AppSecret，并设置 IP 白名单。

### 触发方式

在 Claude Code 对话中使用以下关键词即可触发：

- "帮我排版"、"公众号排版"、"排版成微信格式"
- "蓝色模板"、"暗黑模板"、"科技风排版"
- "微信文章"、"公众号文章"、"发公众号"

### 使用流程

1. 给 Claude 你的文章内容（纯文本或 Markdown）
2. 技能自动选择合适模板（也可手动指定）
3. 生成排版后的 HTML 文件，保存到 `output/` 目录
4. 自动在浏览器中打开预览
5. 选中内容 → 复制 → 粘贴到公众号编辑器

## 目录结构

```
wechat-typesetting-cy/
├── SKILL.md                        # Claude Code 技能定义
├── README.md
├── preview.html                    # 13 套模板总览预览页
├── showcase.html                   # 模板风格色卡展示
├── assets/
│   ├── preview-13-templates.png   # README 总览大图
│   ├── wechat-qr.jpg              # 联系二维码
│   └── templates/                  # HTML 模板文件
│       ├── blue-minimal.html
│       ├── dark-tech.html
│       ├── mono-gray.html
│       ├── warm-tutorial.html
│       ├── indigo-porcelain.html
│       ├── kraft-paper.html
│       ├── swiss-blue.html
│       ├── swiss-green.html
│       ├── noir-gothic.html
│       ├── ink-wash.html
│       ├── fantasy-dream.html
│       ├── cyberpunk-neon.html
│       ├── retro-press.html
│       └── images/                 # 模板内引用图片
├── references/                     # 样式规范文档
│   ├── guidelines.md              # 通用排版规范
│   └── {模板名}.md               # 各模板样式规范
├── scripts/
│   ├── upload_to_wechat.py        # 草稿箱上传脚本
│   └── wechat_publish_server.py   # 服务器中转发布（固定 IP 白名单方案）
└── output/                         # 排版输出目录（不纳入版本控制）
```

## 扩展新模板

添加新模板只需 3 步：

1. 添加 `assets/templates/{模板名}.html` — HTML 模板文件
2. 添加 `references/{模板名}.md` — 样式规范文档
3. 在 `SKILL.md` 的"可用模板"表格和"组件映射"部分添加对应内容

## 许可证

MIT License

---

<div align="center">
  <h3>联系作者</h3>
  <p>扫码加微信，交流反馈</p>
  <img src="assets/wechat-qr.jpg" alt="WeChat QR Code" width="200">
</div>
