# OpenClaw Knowledge Hub - 架构设计

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Knowledge Hub                          │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Web/API    │  │    CLI       │  │   Sync       │      │
│  │   Layer      │  │   Interface  │  │   Service    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         └─────────────────┼─────────────────┘               │
│                           ▼                                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Core Engine                            │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐          │   │
│  │  │ Crawler  │ │ Indexer  │ │ Search   │          │   │
│  │  │ Module   │ │ Module   │ │ Engine   │          │   │
│  │  └──────────┘ └──────────┘ └──────────┘          │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ▼                                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Storage Layer                          │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐          │   │
│  │  │ SQLite   │ │ JSON     │ │ File     │          │   │
│  │  │ (Meta)   │ │ (Index)  │ │ (Docs)   │          │   │
│  │  └──────────┘ └──────────┘ └──────────┘          │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 模块设计

### 1. 爬虫模块 (Crawler)

**职责**: 信息收集

**组件**:
- `WebCrawler` - 网页爬取
- `SkillScanner` - Skill 扫描
- `DocParser` - 文档解析

**数据流**:
```
Source → Crawler → Parser → Normalizer → Storage
```

### 2. 索引模块 (Indexer)

**职责**: 构建搜索索引

**组件**:
- `SkillIndexer` - Skill 索引
- `DocIndexer` - 文档索引
- `TagIndexer` - 标签索引

**索引结构**:
```json
{
  "skills": {
    "skill_id": {
      "name": "nano-pdf",
      "description": "PDF编辑工具",
      "tags": ["pdf", "document", "editor"],
      "path": "/path/to/skill",
      "docs": ["README.md", "API.md"],
      "last_updated": "2026-02-03"
    }
  }
}
```

### 3. 搜索模块 (Search)

**职责**: 信息检索

**功能**:
- 全文搜索
- 标签过滤
- 模糊匹配
- 相关性排序

**搜索语法**:
```
skill:pdf tag:document name:editor
```

### 4. 存储模块 (Storage)

**职责**: 数据持久化

**层次**:
- **L1**: SQLite (元数据、索引)
- **L2**: JSON (结构化数据)
- **L3**: File System (原始文档)

### 5. 同步模块 (Sync)

**职责**: OpenClaw 间数据共享

**协议**:
- 增量同步
- 冲突解决 (Last-Write-Wins)
- 压缩传输

---

## 🗄️ 数据模型

### Skill 实体
```python
@dataclass
class Skill:
    id: str
    name: str
    description: str
    location: Path
    tags: List[str]
    dependencies: List[str]
    docs: List[Doc]
    created_at: datetime
    updated_at: datetime
    version: str
    author: Optional[str]
```

### 知识条目
```python
@dataclass
class KnowledgeItem:
    id: str
    title: str
    content: str
    source: str
    category: str
    tags: List[str]
    created_at: datetime
    updated_at: datetime
    metadata: Dict
```

### 索引条目
```python
@dataclass
class IndexEntry:
    term: str
    doc_id: str
    field: str
    position: int
    weight: float
```

---

## 🔌 API 设计

### REST API

```
GET  /api/v1/skills              # 列出所有 skills
GET  /api/v1/skills/{id}         # 获取 skill 详情
GET  /api/v1/search?q={query}    # 搜索
POST /api/v1/index               # 触发索引
POST /api/v1/sync                # 触发同步
```

### CLI 接口

```bash
# 索引
kh index skills                    # 索引所有 skills
kh index docs /path/to/docs        # 索引文档

# 搜索
kh search "pdf editor"             # 搜索
kh search skill:pdf tag:document   # 高级搜索

# 同步
kh sync pull                       # 拉取更新
kh sync push                       # 推送更新

# 管理
kh status                          # 查看状态
kh stats                           # 统计信息
```

---

## 🔄 同步协议

### 消息格式
```json
{
  "version": "1.0",
  "timestamp": "2026-02-03T08:00:00Z",
  "sender": "clawd-instance-id",
  "type": "delta",
  "data": {
    "added": [...],
    "modified": [...],
    "deleted": [...]
  }
}
```

### 同步流程
```
1. A 计算本地数据哈希
2. B 计算本地数据哈希
3. 比较哈希，确定差异
4. A 发送增量数据
5. B 合并数据
6. 确认同步完成
```

---

## 🛡️ 安全设计

- 数据验证 (Schema validation)
- 沙箱执行 (Skill 扫描)
- 权限控制 (同步操作)
- 审计日志

---

## 📈 扩展性

- 插件系统 (自定义爬虫)
- 多后端支持 (SQLite/PostgreSQL/Elasticsearch)
- 分布式架构 (未来)

---

*文档版本: 1.0*  
*最后更新: 2026-02-03*
