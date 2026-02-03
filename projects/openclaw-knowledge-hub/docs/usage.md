# OpenClaw Knowledge Hub 使用指南

## 🚀 快速开始

### 1. 初始化
```bash
cd ~/clawd/projects/openclaw-knowledge-hub
python3 src/demo.py init
```

### 2. 索引 Skills
```bash
python3 src/demo.py index
```

系统会扫描 OpenClaw 的 skills 目录，构建索引。

### 3. 列出所有 Skills
```bash
python3 src/demo.py list
```

### 4. 搜索 Skills
```bash
python3 src/demo.py search pdf
python3 src/demo.py search video
python3 src/demo.py search github
```

---

## 📊 当前数据

- **已索引 Skills**: 52 个
- **数据来源**: OpenClaw 系统 skills 目录
- **存储位置**: `data/knowledge.db`

---

## 🔍 已发现的 Skills 示例

| Skill | 功能 |
|-------|------|
| nano-pdf | PDF 编辑 |
| video-frames | 视频帧提取 |
| github | GitHub 操作 |
| notion | Notion 集成 |
| 1password | 密码管理 |
| weather | 天气查询 |
| ... | ... |

完整列表运行: `python3 src/demo.py list`

---

## 🛠️ 后续开发计划

### Phase 1: 搜索增强
- [ ] 标签搜索
- [ ] 模糊匹配
- [ ] 相关性排序

### Phase 2: 知识共享
- [ ] OpenClaw 间同步
- [ ] 共享协议设计

### Phase 3: Web 界面
- [ ] Streamlit 界面
- [ ] 实时搜索

---

*最后更新: 2026-02-03*  
*状态: ✅ 基础功能完成，可正常使用*
