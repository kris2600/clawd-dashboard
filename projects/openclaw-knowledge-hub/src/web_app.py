import streamlit as st
import sqlite3
import json
from pathlib import Path

# Page config
st.set_page_config(
    page_title="OpenClaw Knowledge Hub",
    page_icon="📚",
    layout="wide"
)

# Database path
DB_PATH = Path(__file__).parent.parent / "data" / "knowledge.db"

@st.cache_data
def get_all_skills():
    """Get all skills from database"""
    if not DB_PATH.exists():
        return []
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT id, name, description, category, tags, location FROM skills ORDER BY name"
        )
        skills = []
        for row in cursor.fetchall():
            skills.append({
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'category': row[3],
                'tags': json.loads(row[4]) if row[4] else [],
                'location': row[5]
            })
    return skills

@st.cache_data
def get_categories():
    """Get all categories"""
    if not DB_PATH.exists():
        return []
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT category, COUNT(*) FROM skills GROUP BY category ORDER BY COUNT(*) DESC"
        )
        return cursor.fetchall()

def search_skills(query):
    """Search skills"""
    if not DB_PATH.exists() or not query:
        return []
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """SELECT id, name, description, category, tags 
               FROM skills 
               WHERE name LIKE ? OR description LIKE ? OR tags LIKE ?
               ORDER BY name""",
            (f"%{query}%", f"%{query}%", f"%{query}%")
        )
        skills = []
        for row in cursor.fetchall():
            skills.append({
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'category': row[3],
                'tags': json.loads(row[4]) if row[4] else []
            })
    return skills

# Sidebar
st.sidebar.title("📚 Knowledge Hub")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "🔍 Search", "📂 Categories", "⭐ Popular"]
)

st.sidebar.markdown("---")
st.sidebar.info(f"Database: {DB_PATH.exists()}")

# Main content
if page == "🏠 Home":
    st.title("Welcome to OpenClaw Knowledge Hub")
    
    # Stats
    skills = get_all_skills()
    categories = get_categories()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Skills", len(skills))
    with col2:
        st.metric("Categories", len(categories))
    with col3:
        st.metric("Database", "✅ Ready" if DB_PATH.exists() else "❌ Not found")
    
    st.markdown("---")
    
    # Quick search
    st.subheader("🔍 Quick Search")
    query = st.text_input("Search for skills...", placeholder="e.g., pdf, video, github")
    
    if query:
        results = search_skills(query)
        if results:
            st.success(f"Found {len(results)} results")
            for skill in results[:5]:
                with st.expander(f"📌 {skill['name']} ({skill['category']})"):
                    st.write(skill['description'] or "No description")
                    st.caption(f"Tags: {', '.join(skill['tags'])}")
                    st.code(f"Skill ID: {skill['id']}")
        else:
            st.warning("No results found")
    
    st.markdown("---")
    
    # Categories preview
    st.subheader("📂 Browse by Category")
    
    cols = st.columns(4)
    for i, (category, count) in enumerate(categories[:8]):
        with cols[i % 4]:
            st.info(f"**{category.upper()}**\n{count} skills")

elif page == "🔍 Search":
    st.title("🔍 Search Skills")
    
    query = st.text_input("Enter search query", placeholder="Try: pdf, video, email, github...")
    
    if query:
        results = search_skills(query)
        
        if results:
            st.success(f"Found {len(results)} results for '{query}'")
            
            for skill in results:
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.subheader(skill['name'])
                        st.caption(f"Category: {skill['category']}")
                        st.write(skill['description'] or "No description available")
                    with col2:
                        st.markdown("**Tags:**")
                        for tag in skill['tags'][:5]:
                            st.badge(tag)
                        st.markdown("---")
                        st.code(f"ID: {skill['id']}")
                    st.markdown("---")
        else:
            st.warning(f"No results found for '{query}'")
            st.info("Try searching for: pdf, video, github, email, notes, ai...")

elif page == "📂 Categories":
    st.title("📂 Browse by Category")
    
    categories = get_categories()
    
    for category, count in categories:
        with st.expander(f"**{category.upper()}** ({count} skills)"):
            skills = get_all_skills()
            category_skills = [s for s in skills if s['category'] == category]
            
            for skill in category_skills:
                st.markdown(f"**{skill['name']}**")
                if skill['description']:
                    st.write(skill['description'][:100] + "..." if len(skill['description']) > 100 else skill['description'])
                st.caption(f"ID: `{skill['id']}` | Tags: {', '.join(skill['tags'][:3])}")
                st.markdown("---")

elif page == "⭐ Popular":
    st.title("⭐ Popular & Recommended Skills")
    
    popular_skills = [
        ('github', 'Essential for developers - manage repos, PRs, issues'),
        ('nano-pdf', 'PDF editing made simple'),
        ('video-frames', 'Extract frames from videos using ffmpeg'),
        ('himalaya', 'Email management in CLI'),
        ('obsidian', 'Note-taking and knowledge management'),
        ('openai-whisper', 'Audio transcription with AI'),
        ('weather', 'Quick weather information'),
        ('1password', 'Password management integration'),
        ('notion', 'Notion workspace integration'),
        ('discord', 'Discord messaging automation'),
    ]
    
    skills_data = get_all_skills()
    skills_dict = {s['id']: s for s in skills_data}
    
    for skill_id, reason in popular_skills:
        skill = skills_dict.get(skill_id)
        if skill:
            with st.container():
                col1, col2 = st.columns([1, 3])
                with col1:
                    st.subheader(f"⭐ {skill['name']}")
                    st.caption(f"Category: {skill['category']}")
                with col2:
                    st.write(f"**Why use it:** {reason}")
                    if skill['description']:
                        st.write(skill['description'])
                    st.caption(f"Tags: {', '.join(skill['tags'])}")
                    st.code(f"Skill ID: {skill_id}")
                st.markdown("---")

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("OpenClaw Knowledge Hub v1.0")
