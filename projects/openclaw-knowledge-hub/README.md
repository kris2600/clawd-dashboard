# OpenClaw Knowledge Hub v2.0

**OpenClaw 全能信息检索与知识库系统**

[![Skills](https://img.shields.io/badge/Skills-52-blue)](data/skills_index.json)
[![Categories](https://img.shields.io/badge/Categories-8-green)]()
[![Status](https://img.shields.io/badge/Status-Active-success)]()

---

## ✨ 功能特性

### 🔍 高级搜索
- **关键词搜索** - 快速查找 skills
- **分类浏览** - 按类别查看 skills
- **智能推荐** - 基于使用场景的推荐
- **相似技能** - 查找相关 alternatives

### 📊 数据统计
- 52 个 skills 已索引
- 8 个类别自动分类
- 299+ 搜索索引词条
- JSON 导出支持

### 🌐 多界面支持
- **CLI 工具** - 快速命令行操作
- **Web 界面** - Streamlit 可视化浏览
- **交互模式** - 对话式技能发现

---

## 🚀 快速开始

### 一键启动
```bash
cd ~/clawd/projects/openclaw-knowledge-hub
./hub.sh
```

### 或手动操作

```bash
# 初始化并索引
python3 src/enhanced.py init
python3 src/enhanced.py index

# 搜索
python3 src/enhanced.py search pdf
python3 src/enhanced.py search video

# 查看统计
python3 src/enhanced.py stats

# 分类浏览
python3 src/enhanced.py categories
```

---

## 📖 使用指南

### 1. 基础搜索

```bash
# 搜索关键词
python3 src/enhanced.py search pdf

# 结果示例:
🔍 Found 1 results for 'pdf':
  📌 nano-pdf [document] (score: 4.5)
     PDF editing made simple
```

### 2. 分类查看

```bash
python3 src/enhanced.py categories

# 输出:
📊 Skills by Category:

  UTILITY: 32 skills
    • Peekaboo
    • Model usage
    ...

  COMMUNICATION: 4 skills
    • Himalaya Email CLI
    • Discord Actions
    ...
```

### 3. 智能推荐

```bash
python3 src/recommender.py recommend "I want to edit PDF files"

# 输出:
🎯 Recommendations for "I want to edit PDF files"
  💡 I want to edit PDF files
     Relevant skills:
       • nano-pdf
         PDF editing made simple
```

### 4. Web 界面

```bash
streamlit run src/web_app.py

# 打开 http://localhost:8501
```

功能:
- 🔍 实时搜索
- 📂 分类浏览
- ⭐ 热门推荐
- 📊 数据统计

---

## 📁 项目结构

```
openclaw-knowledge-hub/
├── hub.sh                    # 启动脚本
├── src/
│   ├── enhanced.py          # 增强版 CLI (推荐)
│   ├── demo.py              # 基础版 CLI
│   ├── recommender.py       # 智能推荐
│   └── web_app.py           # Web 界面
├── data/
│   ├── knowledge.db         # SQLite 数据库
│   └── skills_index.json    # JSON 导出
├── docs/
│   ├── architecture.md      # 架构设计
│   └── usage.md             # 使用指南
└── README.md               # 项目文档
```

---

## 📊 数据统计

| 指标 | 数值 |
|------|------|
| 总 Skills | 52 |
| 分类数 | 8 |
| 索引词条 | 299+ |
| 搜索响应 | < 100ms |

### Skills 分类

| 分类 | 数量 | 示例 |
|------|------|------|
| Utility | 32 | coding-agent, blogwatcher |
| Communication | 4 | himalaya, discord, slack |
| AI | 4 | gemini, openai-whisper |
| Productivity | 3 | bear-notes, apple-reminders |
| Media | 3 | video-frames, spotify-player |
| Document | 3 | nano-pdf, notion, obsidian |
| System | 2 | canvas, things-mac |
| Development | 1 | github |

---

## 🛠️ CLI 命令参考

### enhanced.py (推荐)

```bash
python3 src/enhanced.py <command>

Commands:
  init          - 初始化数据库
  index         - 索引所有 skills
  list          - 列出所有 skills
  search <q>    - 搜索 skills
  find <id>     - 查看 skill 详情
  categories    - 按分类查看
  stats         - 显示统计
  interactive   - 交互模式
  export        - 导出 JSON
```

### recommender.py

```bash
python3 src/recommender.py <command>

Commands:
  recommend <query>  - 获取推荐
  similar <skill_id> - 查找相似
  popular            - 热门 skills
  interactive        - 交互模式
```

---

## 🔮 未来规划

### Phase 2 (本周)
- [x] 高级搜索 (权重排序)
- [x] 智能推荐
- [x] Web 界面
- [ ] 使用统计追踪
- [ ] 评分系统

### Phase 3 (下周)
- [ ] OpenClaw 间同步
- [ ] 知识共享协议
- [ ] 版本控制

### Phase 4 (未来)
- [ ] 插件系统
- [ ] 多后端支持
- [ ] 分布式架构

---

## 🤝 贡献

欢迎提交 Issue 和 PR！

---

## 📄 许可

MIT License

---

**Made with ❤️ for OpenClaw ecosystem**

*Last updated: 2026-02-03*
