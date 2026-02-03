#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Knowledge Hub - Core Module
"""

import json
import sqlite3
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from datetime import datetime


@dataclass
class Skill:
    """Skill 实体"""
    id: str
    name: str
    description: str
    location: str
    tags: List[str]
    docs: List[str]
    created_at: str
    updated_at: str
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Skill':
        return cls(**data)


class KnowledgeStore:
    """知识存储层"""
    
    def __init__(self, db_path: str = "data/knowledge.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()
    
    def init_db(self):
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS skills (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    location TEXT,
                    tags TEXT,
                    docs TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS index_entries (
                    term TEXT,
                    doc_id TEXT,
                    field TEXT,
                    weight REAL,
                    PRIMARY KEY (term, doc_id)
                )
            """)
            
            conn.commit()
    
    def add_skill(self, skill: Skill):
        """添加 skill"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """INSERT OR REPLACE INTO skills 
                   (id, name, description, location, tags, docs, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    skill.id,
                    skill.name,
                    skill.description,
                    skill.location,
                    json.dumps(skill.tags),
                    json.dumps(skill.docs),
                    skill.created_at,
                    skill.updated_at
                )
            )
            conn.commit()
    
    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """获取 skill"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT * FROM skills WHERE id = ?", (skill_id,)
            )
            row = cursor.fetchone()
            if row:
                return Skill(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    location=row[3],
                    tags=json.loads(row[4]),
                    docs=json.loads(row[5]),
                    created_at=row[6],
                    updated_at=row[7]
                )
            return None
    
    def search_skills(self, query: str) -> List[Skill]:
        """搜索 skills"""
        results = []
        with sqlite3.connect(self.db_path) as conn:
            # 简单模糊搜索
            cursor = conn.execute(
                """SELECT * FROM skills 
                   WHERE name LIKE ? OR description LIKE ? OR tags LIKE ?""",
                (f"%{query}%", f"%{query}%", f"%{query}%")
            )
            for row in cursor.fetchall():
                results.append(Skill(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    location=row[3],
                    tags=json.loads(row[4]),
                    docs=json.loads(row[5]),
                    created_at=row[6],
                    updated_at=row[7]
                ))
        return results
    
    def list_all_skills(self) -> List[Skill]:
        """列出所有 skills"""
        results = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM skills")
            for row in cursor.fetchall():
                results.append(Skill(
                    id=row[0],
                    name=row[1],
                    description=row[2],
                    location=row[3],
                    tags=json.loads(row[4]),
                    docs=json.loads(row[5]),
                    created_at=row[6],
                    updated_at=row[7]
                ))
        return results


class SkillIndexer:
    """Skill 索引器"""
    
    def __init__(self, store: KnowledgeStore):
        self.store = store
    
    def scan_skills_directory(self, skills_path: str) -> List[Skill]:
        """扫描 skills 目录"""
        skills = []
        skills_dir = Path(skills_path)
        
        # 扫描 ~/.openclaw/skills 或系统 skills
        skill_dirs = [
            Path.home() / ".openclaw" / "skills",
            Path("/usr/local/share/openclaw/skills"),
        ]
        
        for skill_dir in skill_dirs:
            if not skill_dir.exists():
                continue
            
            for skill_path in skill_dir.iterdir():
                if skill_path.is_dir():
                    skill = self.parse_skill(skill_path)
                    if skill:
                        skills.append(skill)
        
        return skills
    
    def parse_skill(self, skill_path: Path) -> Optional[Skill]:
        """解析单个 skill"""
        skill_id = skill_path.name
        
        # 查找 SKILL.md
        skill_md = skill_path / "SKILL.md"
        if not skill_md.exists():
            # 尝试其他位置
            skill_md = skill_path / "README.md"
        
        if not skill_md.exists():
            return None
        
        # 解析 SKILL.md
        name = skill_id
        description = ""
        tags = []
        docs = []
        
        try:
            content = skill_md.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            # 提取标题
            for line in lines[:10]:
                if line.startswith('# '):
                    name = line[2:].strip()
                elif line.startswith('**') and 'description' in line.lower():
                    description = line.split(':')[-1].strip().strip('*')
                elif 'tag' in line.lower() and ':' in line:
                    tag_part = line.split(':')[-1].strip()
                    tags = [t.strip() for t in tag_part.split(',')]
            
            # 如果没有提取到描述，使用第一段文字
            if not description:
                for line in lines[1:20]:
                    if line.strip() and not line.startswith('#'):
                        description = line.strip()[:200]
                        break
            
            # 查找其他文档
            for doc_file in skill_path.glob("*.md"):
                docs.append(doc_file.name)
            
        except Exception as e:
            print(f"解析 skill {skill_id} 失败: {e}")
        
        now = datetime.now().isoformat()
        return Skill(
            id=skill_id,
            name=name,
            description=description,
            location=str(skill_path),
            tags=tags or ["skill"],
            docs=docs,
            created_at=now,
            updated_at=now
        )
    
    def index_all(self) -> int:
        """索引所有 skills"""
        skills = self.scan_skills_directory("")
        for skill in skills:
            self.store.add_skill(skill)
        return len(skills)


class KnowledgeHub:
    """知识库主类"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.store = KnowledgeStore(str(self.data_dir / "knowledge.db"))
        self.indexer = SkillIndexer(self.store)
    
    def init(self):
        """初始化知识库"""
        print(f"✅ Knowledge Hub 初始化完成")
        print(f"📁 数据目录: {self.data_dir.absolute()}")
    
    def index_skills(self):
        """索引 skills"""
        print("🔍 开始扫描 skills...")
        count = self.indexer.index_all()
        print(f"✅ 已索引 {count} 个 skills")
    
    def search(self, query: str) -> List[Skill]:
        """搜索"""
        results = self.store.search_skills(query)
        return results
    
    def list_skills(self) -> List[Skill]:
        """列出所有 skills"""
        return self.store.list_all_skills()
    
    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """获取 skill 详情"""
        return self.store.get_skill(skill_id)


if __name__ == "__main__":
    import sys
    
    hub = KnowledgeHub()
    
    if len(sys.argv) < 2:
        print("Usage: python knowledge_hub.py <command>")
        print("Commands: init, index, search, list")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "init":
        hub.init()
    elif cmd == "index":
        hub.index_skills()
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Usage: search <query>")
            sys.exit(1)
        query = sys.argv[2]
        results = hub.search(query)
        print(f"找到 {len(results)} 个结果:")
        for skill in results:
            print(f"  - {skill.name}: {skill.description[:50]}...")
    elif cmd == "list":
        skills = hub.list_skills()
        print(f"共 {len(skills)} 个 skills:")
        for skill in skills:
            print(f"  - {skill.name} ({skill.id})")
    else:
        print(f"未知命令: {cmd}")
