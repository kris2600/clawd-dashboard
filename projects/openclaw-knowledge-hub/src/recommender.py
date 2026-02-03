#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Skill Recommender - Recommend skills based on user needs
"""

import json
import sqlite3
from pathlib import Path
from collections import defaultdict

DB_PATH = Path(__file__).parent.parent / "data" / "knowledge.db"

# Use case to skill mapping
USE_CASES = {
    "I want to edit PDF files": {
        "skills": ["nano-pdf"],
        "keywords": ["pdf", "edit", "document"]
    },
    "I need to extract frames from video": {
        "skills": ["video-frames"],
        "keywords": ["video", "frame", "extract", "ffmpeg"]
    },
    "I want to manage my emails": {
        "skills": ["himalaya"],
        "keywords": ["email", "mail", "imap", "gmail"]
    },
    "I need to use GitHub": {
        "skills": ["github"],
        "keywords": ["github", "git", "repo", "pr", "issue"]
    },
    "I want to take notes": {
        "skills": ["bear-notes", "apple-notes", "obsidian", "notion"],
        "keywords": ["note", "write", "memo"]
    },
    "I need to set reminders": {
        "skills": ["apple-reminders", "things-mac"],
        "keywords": ["reminder", "todo", "task", "alarm"]
    },
    "I want to play music": {
        "skills": ["spotify-player"],
        "keywords": ["music", "spotify", "audio", "play"]
    },
    "I need AI image generation": {
        "skills": ["openai-image-gen", "nano-banana-pro"],
        "keywords": ["image", "generate", "ai", "art", "picture"]
    },
    "I want to transcribe audio": {
        "skills": ["openai-whisper", "openai-whisper-api", "sag"],
        "keywords": ["transcribe", "audio", "speech", "text", "whisper"]
    },
    "I need to control smart home": {
        "skills": ["openhue", "eightctl", "blucli"],
        "keywords": ["smart", "home", "light", "hue", "nest"]
    },
    "I want to send messages": {
        "skills": ["imsg", "discord", "slack", "bluebubbles"],
        "keywords": ["message", "chat", "send", "text"]
    },
    "I need weather information": {
        "skills": ["weather"],
        "keywords": ["weather", "forecast", "temperature", "rain"]
    },
    "I want to check my calendar": {
        "skills": ["goplaces", "local-places"],
        "keywords": ["calendar", "schedule", "event", "appointment"]
    },
    "I need to create a skill": {
        "skills": ["skill-creator"],
        "keywords": ["skill", "create", "build", "develop"]
    },
}


def get_skill_info(skill_id):
    """Get skill info from database"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name, description, category, tags FROM skills WHERE id = ?",
            (skill_id,)
        )
        row = cursor.fetchone()
        if row:
            return {
                'id': skill_id,
                'name': row[0],
                'description': row[1],
                'category': row[2],
                'tags': json.loads(row[3]) if row[3] else []
            }
        return None


def recommend_by_use_case(query):
    """Recommend skills based on use case"""
    query_lower = query.lower()
    
    # Match against use cases
    matches = []
    for use_case, data in USE_CASES.items():
        score = 0
        for keyword in data['keywords']:
            if keyword in query_lower:
                score += 1
        
        if score > 0:
            matches.append({
                'use_case': use_case,
                'skills': data['skills'],
                'score': score
            })
    
    # Sort by score
    matches.sort(key=lambda x: x['score'], reverse=True)
    
    return matches[:3]  # Top 3 matches


def find_similar_skills(skill_id, limit=5):
    """Find skills similar to given skill"""
    # Get source skill
    source = get_skill_info(skill_id)
    if not source:
        return []
    
    # Find skills in same category
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT id, name, description, category, tags FROM skills WHERE category = ? AND id != ?",
            (source['category'], skill_id)
        )
        
        similar = []
        for row in cursor.fetchall():
            similar.append({
                'id': row[0],
                'name': row[1],
                'description': row[2],
                'category': row[3],
                'tags': json.loads(row[4]) if row[4] else []
            })
    
    return similar[:limit]


def show_recommendations(query):
    """Show skill recommendations"""
    print(f"\n🎯 Recommendations for: \"{query}\"\n")
    
    matches = recommend_by_use_case(query)
    
    if not matches:
        print("  No specific recommendations found.")
        print("  Try searching with: python enhanced.py search <keyword>")
        return
    
    for match in matches:
        print(f"  💡 {match['use_case']}")
        print(f"     Relevant skills:")
        for skill_id in match['skills']:
            skill = get_skill_info(skill_id)
            if skill:
                print(f"       • {skill['name']} ({skill_id})")
                if skill['description']:
                    desc = skill['description'][:60] + "..." if len(skill['description']) > 60 else skill['description']
                    print(f"         {desc}")
        print()


def show_skill_alternatives(skill_id):
    """Show alternative skills"""
    skill = get_skill_info(skill_id)
    if not skill:
        print(f"❌ Skill '{skill_id}' not found")
        return
    
    print(f"\n🔄 Alternatives to {skill['name']}:\n")
    
    similar = find_similar_skills(skill_id)
    
    if not similar:
        print("  No similar skills found in the same category.")
        return
    
    for s in similar:
        print(f"  📌 {s['name']}")
        if s['description']:
            desc = s['description'][:70] + "..." if len(s['description']) > 70 else s['description']
            print(f"     {desc}")
        print()


def show_popular_skills():
    """Show popular/useful skills"""
    popular = [
        ('github', 'Essential for developers'),
        ('nano-pdf', 'PDF editing made easy'),
        ('video-frames', 'Extract frames from videos'),
        ('himalaya', 'Email management in CLI'),
        ('obsidian', 'Note-taking powerhouse'),
        ('openai-whisper', 'Audio transcription'),
        ('weather', 'Quick weather checks'),
        ('1password', 'Password management'),
    ]
    
    print("\n⭐ Popular Skills:\n")
    for skill_id, reason in popular:
        skill = get_skill_info(skill_id)
        if skill:
            print(f"  📌 {skill['name']}")
            print(f"     Why: {reason}")
            print()


def interactive_recommender():
    """Interactive skill recommender"""
    print("\n🎯 Skill Recommender")
    print("=" * 50)
    print("\nWhat do you want to do?")
    print()
    
    use_cases = list(USE_CASES.keys())
    for i, use_case in enumerate(use_cases, 1):
        print(f"  {i}. {use_case}")
    
    print("\n  0. Custom search")
    print()
    
    try:
        choice = input("Enter number (0-{}): ".format(len(use_cases)))
        
        if choice == '0':
            query = input("\nDescribe what you need: ")
            show_recommendations(query)
        elif choice.isdigit() and 1 <= int(choice) <= len(use_cases):
            selected = use_cases[int(choice) - 1]
            show_recommendations(selected)
        else:
            print("Invalid choice")
    except (ValueError, IndexError):
        print("Invalid input")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Skill Recommender")
        print()
        print("Usage: python recommender.py <command>")
        print()
        print("Commands:")
        print("  recommend <query>  - Get recommendations")
        print("  similar <skill_id> - Find similar skills")
        print("  popular            - Show popular skills")
        print("  interactive        - Interactive mode")
        print()
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "recommend":
        if len(sys.argv) < 3:
            print("Usage: recommend <what you want to do>")
            sys.exit(1)
        query = " ".join(sys.argv[2:])
        show_recommendations(query)
    elif cmd == "similar":
        if len(sys.argv) < 3:
            print("Usage: similar <skill_id>")
            sys.exit(1)
        show_skill_alternatives(sys.argv[2])
    elif cmd == "popular":
        show_popular_skills()
    elif cmd == "interactive":
        interactive_recommender()
    else:
        print(f"Unknown command: {cmd}")
