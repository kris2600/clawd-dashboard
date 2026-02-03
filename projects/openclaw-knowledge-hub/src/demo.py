#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Knowledge Hub - Simple Demo
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime

# Data directory
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "knowledge.db"

def init_db():
    """Initialize database"""
    with sqlite3.connect(DB_PATH) as conn:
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
        conn.commit()
    print(f"✅ Database initialized at {DB_PATH}")

def scan_local_skills():
    """Scan local skills from openclaw skills directory"""
    skills = []
    
    # Scan ~/.openclaw/skills or similar directories
    skill_locations = [
        Path.home() / ".openclaw" / "skills",
        Path("/usr/local/lib/node_modules/openclaw/skills"),
    ]
    
    # Also check the workspace skills
    workspace_skills = Path("/Users/kris2600/.nvm/versions/node/v22.22.0/lib/node_modules/openclaw/skills")
    if workspace_skills.exists():
        skill_locations.insert(0, workspace_skills)
    
    for skill_dir in skill_locations:
        if not skill_dir.exists():
            continue
        
        print(f"Scanning: {skill_dir}")
        for item in skill_dir.iterdir():
            if item.is_dir() and not item.name.startswith("."):
                skill = parse_skill(item)
                if skill:
                    skills.append(skill)
    
    return skills

def parse_skill(skill_path):
    """Parse a single skill"""
    skill_id = skill_path.name
    
    # Find SKILL.md or README.md
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        skill_md = skill_path / "README.md"
    
    if not skill_md.exists():
        return None
    
    try:
        content = skill_md.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        # Extract name from title
        name = skill_id
        for line in lines[:5]:
            if line.startswith('# '):
                name = line[2:].strip()
                break
        
        # Extract description from first paragraph
        description = ""
        for line in lines[1:20]:
            if line.strip() and not line.startswith('#') and not line.startswith('<'):
                description = line.strip()[:200]
                break
        
        # Find docs
        docs = [f.name for f in skill_path.glob("*.md")]
        
        now = datetime.now().isoformat()
        return {
            'id': skill_id,
            'name': name,
            'description': description,
            'location': str(skill_path),
            'tags': json.dumps(['skill']),
            'docs': json.dumps(docs),
            'created_at': now,
            'updated_at': now
        }
    except Exception as e:
        print(f"Error parsing {skill_id}: {e}")
        return None

def index_skills():
    """Index all skills"""
    skills = scan_local_skills()
    
    with sqlite3.connect(DB_PATH) as conn:
        for skill in skills:
            conn.execute(
                """INSERT OR REPLACE INTO skills 
                   (id, name, description, location, tags, docs, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    skill['id'], skill['name'], skill['description'],
                    skill['location'], skill['tags'], skill['docs'],
                    skill['created_at'], skill['updated_at']
                )
            )
        conn.commit()
    
    print(f"✅ Indexed {len(skills)} skills")
    return len(skills)

def list_skills():
    """List all indexed skills"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("SELECT id, name, description FROM skills")
        rows = cursor.fetchall()
        
    print(f"\n📚 Total skills: {len(rows)}\n")
    for row in rows:
        skill_id, name, desc = row
        print(f"  📌 {name}")
        print(f"     ID: {skill_id}")
        print(f"     {desc[:80]}..." if desc and len(desc) > 80 else f"     {desc}")
        print()

def search_skills(query):
    """Search skills"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """SELECT id, name, description FROM skills 
               WHERE name LIKE ? OR description LIKE ?""",
            (f"%{query}%", f"%{query}%")
        )
        rows = cursor.fetchall()
    
    print(f"\n🔍 Found {len(rows)} results for '{query}':\n")
    for row in rows:
        skill_id, name, desc = row
        print(f"  📌 {name}")
        print(f"     {desc[:80]}..." if desc and len(desc) > 80 else f"     {desc}")
        print()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("OpenClaw Knowledge Hub - Skill Indexer")
        print()
        print("Usage: python demo.py <command>")
        print()
        print("Commands:")
        print("  init    - Initialize database")
        print("  index   - Index all skills")
        print("  list    - List all skills")
        print("  search  - Search skills")
        print()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "init":
        init_db()
    elif cmd == "index":
        init_db()
        index_skills()
    elif cmd == "list":
        list_skills()
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Usage: search <query>")
            sys.exit(1)
        search_skills(sys.argv[2])
    else:
        print(f"Unknown command: {cmd}")
