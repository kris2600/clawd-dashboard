#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw Knowledge Hub - Enhanced Version
Advanced skill indexing and search system
"""

import json
import sqlite3
import re
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Data directory
DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "knowledge.db"
INDEX_PATH = DATA_DIR / "skills_index.json"

# Skill categories mapping
SKILL_CATEGORIES = {
    'productivity': ['todo', 'task', 'note', 'reminder', 'calendar'],
    'communication': ['message', 'chat', 'email', 'discord', 'slack', 'imsg'],
    'media': ['video', 'audio', 'image', 'photo', 'music', 'spotify'],
    'development': ['github', 'git', 'code', 'dev', 'programming'],
    'document': ['pdf', 'doc', 'note', 'obsidian', 'notion'],
    'system': ['mac', 'ios', 'system', 'control', 'automation'],
    'data': ['database', 'search', 'query', 'index'],
    'ai': ['ai', 'ml', 'gpt', 'openai', 'gemini', 'llm'],
    'utility': ['tool', 'util', 'helper', 'converter'],
}

def init_db():
    """Initialize database with enhanced schema"""
    with sqlite3.connect(DB_PATH) as conn:
        # Skills table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skills (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                location TEXT,
                tags TEXT,
                category TEXT,
                docs TEXT,
                dependencies TEXT,
                usage_count INTEGER DEFAULT 0,
                rating REAL DEFAULT 0,
                created_at TEXT,
                updated_at TEXT
            )
        """)
        
        # Search index table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS search_index (
                term TEXT,
                skill_id TEXT,
                field TEXT,
                weight REAL,
                PRIMARY KEY (term, skill_id)
            )
        """)
        
        # Usage log
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usage_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                skill_id TEXT,
                action TEXT,
                timestamp TEXT
            )
        """)
        
        conn.commit()
    print(f"✅ Enhanced database initialized at {DB_PATH}")

def categorize_skill(skill_data):
    """Auto-categorize skill based on name and description"""
    text = f"{skill_data.get('name', '')} {skill_data.get('description', '')}".lower()
    
    scores = defaultdict(int)
    for category, keywords in SKILL_CATEGORIES.items():
        for keyword in keywords:
            if keyword in text:
                scores[category] += 1
    
    if scores:
        return max(scores, key=scores.get)
    return 'utility'

def extract_tags_from_content(content):
    """Extract tags from skill documentation"""
    tags = set()
    
    # Look for tags in markdown
    tag_patterns = [
        r'#(\w+)',  # Hashtags
        r'tags?:\s*([^\n]+)',  # Tags: line
        r'category:\s*(\w+)',  # Category line
    ]
    
    for pattern in tag_patterns:
        matches = re.findall(pattern, content.lower())
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]
            tags.update(t.strip() for t in match.split(','))
    
    return list(tags)

def scan_local_skills():
    """Enhanced skill scanner"""
    skills = []
    
    skill_locations = [
        Path.home() / ".nvm/versions/node/v22.22.0/lib/node_modules/openclaw/skills",
        Path.home() / ".openclaw/skills",
    ]
    
    for skill_dir in skill_locations:
        if not skill_dir.exists():
            continue
        
        print(f"🔍 Scanning: {skill_dir}")
        for item in skill_dir.iterdir():
            if item.is_dir() and not item.name.startswith("."):
                skill = parse_skill_enhanced(item)
                if skill:
                    skills.append(skill)
    
    return skills

def parse_skill_enhanced(skill_path):
    """Enhanced skill parser"""
    skill_id = skill_path.name
    
    # Find documentation
    docs = []
    for doc_name in ["SKILL.md", "README.md", "skill.json", "package.json"]:
        doc_path = skill_path / doc_name
        if doc_path.exists():
            docs.append(doc_name)
    
    if not docs:
        return None
    
    try:
        # Read primary documentation
        primary_doc = skill_path / docs[0]
        content = primary_doc.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        # Extract name
        name = skill_id
        for line in lines[:10]:
            if line.startswith('# '):
                name = line[2:].strip()
                break
            elif line.startswith('**') and 'name' in line.lower():
                name = line.split(':')[-1].strip().strip('*')
        
        # Extract description
        description = ""
        for line in lines[1:30]:
            if line.strip() and not line.startswith('#') and not line.startswith('<'):
                description = line.strip()
                break
        
        # Extract tags
        tags = extract_tags_from_content(content)
        if not tags:
            tags = ['skill']
        
        # Auto-categorize
        category = categorize_skill({'name': name, 'description': description})
        
        # Extract dependencies if package.json exists
        dependencies = []
        pkg_json = skill_path / "package.json"
        if pkg_json.exists():
            try:
                pkg_data = json.loads(pkg_json.read_text())
                deps = pkg_data.get('dependencies', {})
                dependencies = list(deps.keys())
            except:
                pass
        
        now = datetime.now().isoformat()
        return {
            'id': skill_id,
            'name': name,
            'description': description,
            'location': str(skill_path),
            'tags': json.dumps(tags),
            'category': category,
            'docs': json.dumps(docs),
            'dependencies': json.dumps(dependencies),
            'usage_count': 0,
            'rating': 0,
            'created_at': now,
            'updated_at': now
        }
    except Exception as e:
        print(f"⚠️ Error parsing {skill_id}: {e}")
        return None

def build_search_index():
    """Build inverted index for search"""
    with sqlite3.connect(DB_PATH) as conn:
        # Clear existing index
        conn.execute("DELETE FROM search_index")
        
        # Get all skills
        cursor = conn.execute("SELECT id, name, description, tags, category FROM skills")
        
        for row in cursor.fetchall():
            skill_id, name, description, tags_json, category = row
            
            # Tokenize and index
            terms = set()
            
            # Index name (high weight)
            if name:
                terms.update((t.lower(), 3.0) for t in name.split())
            
            # Index description (medium weight)
            if description:
                words = re.findall(r'\b\w+\b', description.lower())
                terms.update((w, 1.5) for w in words if len(w) > 2)
            
            # Index tags (high weight)
            if tags_json:
                tags = json.loads(tags_json)
                terms.update((t.lower(), 2.5) for t in tags)
            
            # Index category (medium weight)
            if category:
                terms.add((category.lower(), 2.0))
            
            # Insert to index
            for term, weight in terms:
                conn.execute(
                    "INSERT OR REPLACE INTO search_index (term, skill_id, field, weight) VALUES (?, ?, ?, ?)",
                    (term, skill_id, 'content', weight)
                )
        
        conn.commit()
    print("✅ Search index built")

def index_skills():
    """Enhanced indexing"""
    skills = scan_local_skills()
    
    with sqlite3.connect(DB_PATH) as conn:
        for skill in skills:
            conn.execute(
                """INSERT OR REPLACE INTO skills 
                   (id, name, description, location, tags, category, docs, dependencies,
                    usage_count, rating, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    skill['id'], skill['name'], skill['description'],
                    skill['location'], skill['tags'], skill['category'],
                    skill['docs'], skill['dependencies'],
                    skill['usage_count'], skill['rating'],
                    skill['created_at'], skill['updated_at']
                )
            )
        conn.commit()
    
    print(f"✅ Indexed {len(skills)} skills")
    
    # Build search index
    build_search_index()
    
    # Export to JSON
    export_to_json()
    
    return len(skills)

def export_to_json():
    """Export skills to JSON for sharing"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("SELECT * FROM skills")
        columns = [description[0] for description in cursor.description]
        
        skills = []
        for row in cursor.fetchall():
            skill = dict(zip(columns, row))
            # Parse JSON fields
            for field in ['tags', 'docs', 'dependencies']:
                if skill.get(field):
                    try:
                        skill[field] = json.loads(skill[field])
                    except:
                        skill[field] = []
            skills.append(skill)
    
    # Export
    export_data = {
        'version': '1.0',
        'generated_at': datetime.now().isoformat(),
        'count': len(skills),
        'skills': skills
    }
    
    with open(INDEX_PATH, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Exported to {INDEX_PATH}")

def search_skills(query, limit=10):
    """Enhanced search with ranking"""
    query_terms = query.lower().split()
    
    with sqlite3.connect(DB_PATH) as conn:
        # Search using index
        results = defaultdict(float)
        
        for term in query_terms:
            cursor = conn.execute(
                "SELECT skill_id, weight FROM search_index WHERE term LIKE ?",
                (f"%{term}%",)
            )
            for skill_id, weight in cursor.fetchall():
                results[skill_id] += weight
        
        # Get top results
        top_results = sorted(results.items(), key=lambda x: x[1], reverse=True)[:limit]
        
        # Fetch full details
        skills = []
        for skill_id, score in top_results:
            cursor = conn.execute(
                "SELECT id, name, description, category, tags FROM skills WHERE id = ?",
                (skill_id,)
            )
            row = cursor.fetchone()
            if row:
                skills.append({
                    'id': row[0],
                    'name': row[1],
                    'description': row[2],
                    'category': row[3],
                    'tags': json.loads(row[4]) if row[4] else [],
                    'score': score
                })
    
    return skills

def list_skills_by_category():
    """List skills grouped by category"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT category, COUNT(*) FROM skills GROUP BY category ORDER BY COUNT(*) DESC"
        )
        categories = cursor.fetchall()
        
        print("\n📊 Skills by Category:\n")
        for category, count in categories:
            print(f"  {category.upper()}: {count} skills")
            
            # List skills in this category
            cursor2 = conn.execute(
                "SELECT name, description FROM skills WHERE category = ? LIMIT 5",
                (category,)
            )
            for name, desc in cursor2.fetchall():
                short_desc = desc[:60] + "..." if desc and len(desc) > 60 else desc
                print(f"    • {name}: {short_desc}")
            print()

def list_all_skills():
    """List all skills with details"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name, description, category FROM skills ORDER BY category, name"
        )
        rows = cursor.fetchall()
        
    print(f"\n📚 Total skills: {len(rows)}\n")
    
    current_category = None
    for name, desc, category in rows:
        if category != current_category:
            current_category = category
            print(f"\n【{category.upper()}】")
        
        short_desc = desc[:70] + "..." if desc and len(desc) > 70 else desc
        print(f"  📌 {name}")
        if short_desc:
            print(f"     {short_desc}")

def get_skill_details(skill_id):
    """Get detailed info about a skill"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT * FROM skills WHERE id = ?",
            (skill_id,)
        )
        row = cursor.fetchone()
        
        if not row:
            print(f"❌ Skill '{skill_id}' not found")
            return
        
        columns = [description[0] for description in cursor.description]
        skill = dict(zip(columns, row))
        
        # Parse JSON fields
        for field in ['tags', 'docs', 'dependencies']:
            if skill.get(field):
                try:
                    skill[field] = json.loads(skill[field])
                except:
                    skill[field] = []
        
        print(f"\n📋 Skill Details: {skill['name']}\n")
        print(f"  ID: {skill['id']}")
        print(f"  Category: {skill['category']}")
        print(f"  Description: {skill['description']}")
        print(f"  Location: {skill['location']}")
        print(f"  Tags: {', '.join(skill['tags'])}")
        print(f"  Docs: {', '.join(skill['docs'])}")
        if skill['dependencies']:
            print(f"  Dependencies: {', '.join(skill['dependencies'])}")

def show_stats():
    """Show knowledge hub statistics"""
    with sqlite3.connect(DB_PATH) as conn:
        # Total skills
        cursor = conn.execute("SELECT COUNT(*) FROM skills")
        total = cursor.fetchone()[0]
        
        # Categories
        cursor = conn.execute("SELECT COUNT(DISTINCT category) FROM skills")
        categories = cursor.fetchone()[0]
        
        # Index terms
        cursor = conn.execute("SELECT COUNT(*) FROM search_index")
        index_terms = cursor.fetchone()[0]
        
    print("\n📊 Knowledge Hub Statistics\n")
    print(f"  Total Skills: {total}")
    print(f"  Categories: {categories}")
    print(f"  Index Terms: {index_terms}")
    print(f"  Database: {DB_PATH}")
    print(f"  JSON Export: {INDEX_PATH}")

def interactive_search():
    """Interactive search mode"""
    print("\n🔍 Interactive Search Mode")
    print("Type 'quit' to exit\n")
    
    while True:
        query = input("Search: ").strip()
        if query.lower() == 'quit':
            break
        
        if not query:
            continue
        
        results = search_skills(query)
        
        if not results:
            print("  No results found\n")
            continue
        
        print(f"\n  Found {len(results)} results:\n")
        for i, skill in enumerate(results, 1):
            print(f"  {i}. {skill['name']} ({skill['category']})")
            if skill['description']:
                desc = skill['description'][:80] + "..." if len(skill['description']) > 80 else skill['description']
                print(f"     {desc}")
            print()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("OpenClaw Knowledge Hub - Enhanced")
        print()
        print("Usage: python enhanced.py <command>")
        print()
        print("Commands:")
        print("  init          - Initialize database")
        print("  index         - Index all skills")
        print("  list          - List all skills by category")
        print("  search <q>    - Search skills")
        print("  find <id>     - Get skill details")
        print("  stats         - Show statistics")
        print("  interactive   - Interactive search mode")
        print("  export        - Export to JSON")
        print()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "init":
        init_db()
    elif cmd == "index":
        init_db()
        index_skills()
    elif cmd == "list":
        list_all_skills()
    elif cmd == "categories":
        list_skills_by_category()
    elif cmd == "search":
        if len(sys.argv) < 3:
            print("Usage: search <query>")
            sys.exit(1)
        query = " ".join(sys.argv[2:])
        results = search_skills(query)
        print(f"\n🔍 Found {len(results)} results for '{query}':\n")
        for skill in results:
            print(f"  📌 {skill['name']} [{skill['category']}] (score: {skill['score']:.1f})")
            if skill['description']:
                desc = skill['description'][:70] + "..." if len(skill['description']) > 70 else skill['description']
                print(f"     {desc}")
            print()
    elif cmd == "find":
        if len(sys.argv) < 3:
            print("Usage: find <skill_id>")
            sys.exit(1)
        get_skill_details(sys.argv[2])
    elif cmd == "stats":
        show_stats()
    elif cmd == "interactive":
        init_db()
        interactive_search()
    elif cmd == "export":
        export_to_json()
    else:
        print(f"Unknown command: {cmd}")
