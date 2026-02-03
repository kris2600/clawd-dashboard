# 公众号文章自动化流程

## 🚀 快速开始

### 安装

```bash
# 确保脚本可执行
chmod +x ~/bin/wechat-article-flow.sh
chmod +x ~/bin/wechat-publisher.py
```

### 使用方法

#### 方法 1: 使用 Shell 脚本（简单版）

```bash
wechat-article-flow.sh '你的文章主题'

# 示例
wechat-article-flow.sh '中美科技竞争新动向'
wechat-article-flow.sh '新能源汽车市场变化' 'https://参考链接.com'
```

#### 方法 2: 使用 Python 脚本（交互版）

```bash
wechat-publisher.py '你的文章主题'

# 示例
wechat-publisher.py '全球经济格局重塑'
```

## 📝 完整流程

### Step 1: 生成 Prompt
脚本会自动生成「战略解盘者」风格的完整 Prompt

### Step 2: 打开 Gemini
浏览器自动打开 https://gemini.google.com

### Step 3: 生成文章
1. 复制 Prompt 到 Gemini
2. 等待 AI 生成文章
3. 复制生成的文章内容

### Step 4: 粘贴文章
回到终端，粘贴文章内容，按 `Ctrl+D` 结束

### Step 5: 自动处理
- ✅ 保存文章到 `~/Documents/公众号文章/`
- ✅ 复制文章到剪贴板
- ✅ 打开微信公众号平台

### Step 6: 手动发布
1. 登录微信公众号
2. 新建图文消息
3. 粘贴文章（已在剪贴板）
4. 使用「一键排版」
5. 插入图片
6. 保存草稿

## 📁 文件结构

```
~/Documents/公众号文章/
├── YYYYMMDD_HHMMSS_prompt.txt      # Prompt 文件
├── YYYYMMDD_HHMMSS_topic.md        # 生成的文章
└── ...
```

## 🎨 文章风格

笔名：**战略解盘者**

特点：
- 强逻辑、强立场
- 宏观战略分析
- 大白话讲清大战略
- 回答"大多数人看错了什么"

结构：
1. 开篇定调
2. 表象为何具有迷惑性
3. 战略解盘（核心）
4. 大势判断
5. 收口与认知升维

## ⚡ 快捷命令

添加到 `.zshrc` 或 `.bashrc`:

```bash
alias wxarticle='~/bin/wechat-publisher.py'
alias wxflow='~/bin/wechat-article-flow.sh'
```

然后使用:
```bash
wxarticle '文章主题'
```

## 🔧 高级配置

### 设置环境变量（可选）

```bash
# 添加到 ~/.zshrc
export GEMINI_API_KEY='your-api-key'  # 如果使用 API 方式
export WECHAT_EMAIL='your@email.com'   # 预留
export WECHAT_PASSWORD='your-password' # 预留
```

## 📝 示例主题

- "中美科技竞争新动向"
- "新能源汽车市场格局变化"
- "全球经济格局重塑"
- "人工智能产业竞争态势"
- "地缘政治新变局"
- "产业链重构趋势"
- "金融市场结构性变化"

## ❓ 常见问题

**Q: 能否完全自动化？**  
A: 目前 Gemini 生成和微信发布需要人工操作。未来可以考虑接入 Gemini API 和微信 API 实现完全自动化。

**Q: 能否使用其他 AI 模型？**  
A: 可以。Prompt 文件保存后，你可以复制到 Claude、ChatGPT 或其他 AI 模型使用。

**Q: 文章质量如何保证？**  
A: Prompt 已经过优化，包含详细的写作约束和结构要求。但最终质量取决于 AI 的输出和你的调整。

## 📞 需要帮助？

运行脚本时遇到问题，可以：
1. 检查脚本权限：`ls -la ~/bin/wechat-*`
2. 查看脚本内容：`cat ~/bin/wechat-publisher.py`
3. 直接运行测试：`python3 ~/bin/wechat-publisher.py '测试主题'`