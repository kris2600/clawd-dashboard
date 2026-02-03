#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Clawd Project Dashboard - 项目管理仪表盘
整合所有项目进度、待办事项和下一步行动
"""

import streamlit as st
import json
import sqlite3
from pathlib import Path
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Clawd Project Dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Paths
CLAWD_DIR = Path("/Users/kris2600/clawd")
MEMORY_DIR = CLAWD_DIR / "memory"
BACKLOG_DIR = CLAWD_DIR / "backlog"
PROJECTS_DIR = CLAWD_DIR / "projects"

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .project-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .status-completed {
        color: #28a745;
        font-weight: bold;
    }
    .status-inprogress {
        color: #ffc107;
        font-weight: bold;
    }
    .status-pending {
        color: #dc3545;
        font-weight: bold;
    }
    .todo-high {
        border-left: 4px solid #dc3545;
        padding-left: 10px;
    }
    .todo-medium {
        border-left: 4px solid #ffc107;
        padding-left: 10px;
    }
    .todo-low {
        border-left: 4px solid #28a745;
        padding-left: 10px;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .action-needed {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

def load_projects():
    """Load all projects status"""
    return [
        {
            "name": "Anti-Sleep",
            "status": "✅ 已发布",
            "status_class": "status-completed",
            "agent": "-",
            "priority": "Low",
            "last_update": "2026-02-03",
            "progress": 100,
            "next_action": "创建捐赠账户 (BuyMeACoffee/爱发电)",
            "income_potential": "$150-700/月",
            "location": "~/Desktop/AntiSleep",
            "github": "https://github.com/kris2600/AntiSleep/releases"
        },
        {
            "name": "WeChat-Expert-App",
            "status": "✅ 可运行",
            "status_class": "status-completed",
            "agent": "wechat-expert",
            "priority": "High",
            "last_update": "2026-02-03",
            "progress": 90,
            "next_action": "注册 Apple Developer ($99/年) 并上架",
            "income_potential": "$500-2500/月",
            "location": "~/Projects/WeChat-Expert-App",
            "run_cmd": "./run.sh"
        },
        {
            "name": "Knowledge-Hub",
            "status": "✅ 已完成",
            "status_class": "status-completed",
            "agent": "knowledge-curator",
            "priority": "High",
            "last_update": "2026-02-03",
            "progress": 100,
            "next_action": "可使用，等待共享协议开发",
            "income_potential": "社区贡献",
            "location": "~/clawd/projects/openclaw-knowledge-hub",
            "run_cmd": "./hub.sh"
        },
        {
            "name": "WeChat-Publisher",
            "status": "🔄 运行中",
            "status_class": "status-inprogress",
            "agent": "wechat-publisher",
            "priority": "Medium",
            "last_update": "2026-02-03",
            "progress": 80,
            "next_action": "接入公众号 API 实现完全自动化",
            "income_potential": "$0-200/月",
            "location": "~/Projects/WeChat-Publisher"
        },
        {
            "name": "Moltbook",
            "status": "🔄 探索中",
            "status_class": "status-inprogress",
            "agent": "moltbook-explorer",
            "priority": "Low",
            "last_update": "2026-02-02",
            "progress": 40,
            "next_action": "发布项目介绍帖，开始社区互动",
            "income_potential": "$0-500/月 (长期)",
            "location": "~/clawd/projects/moltbook"
        }
    ]

def load_todos():
    """Load todos from backlog"""
    return {
        "🔴 高优先级 (立即执行)": [
            {
                "task": "创建 BuyMeACoffee 账户",
                "project": "Anti-Sleep",
                "time": "2分钟",
                "action": "访问 https://www.buymeacoffee.com",
                "blocking": False
            },
            {
                "task": "创建爱发电账户",
                "project": "Anti-Sleep",
                "time": "2分钟",
                "action": "访问 https://afdian.net",
                "blocking": False
            },
            {
                "task": "更新 README 捐赠链接",
                "project": "Anti-Sleep",
                "time": "1分钟",
                "action": "替换 placeholder 为真实链接",
                "blocking": True
            },
            {
                "task": "注册 Apple Developer",
                "project": "WeChat-Expert",
                "time": "10分钟",
                "action": "访问 https://developer.apple.com ($99/年)",
                "blocking": True
            }
        ],
        "🟡 中优先级 (本周)": [
            {
                "task": "V2EX 发帖推广 Anti-Sleep",
                "project": "Anti-Sleep",
                "time": "5分钟",
                "action": "复制 backlog/v2ex-promotion.md 发布",
                "blocking": False
            },
            {
                "task": "Twitter 分享",
                "project": "Anti-Sleep",
                "time": "5分钟",
                "action": "复制 backlog/twitter-promotion.md 发布",
                "blocking": False
            },
            {
                "task": "App Store 上架准备",
                "project": "WeChat-Expert",
                "time": "2小时",
                "action": "按 backlog/app-store-checklist.md 执行",
                "blocking": False
            }
        ],
        "🟢 低优先级 (有空时)": [
            {
                "task": "Moltbook 社区互动",
                "project": "Moltbook",
                "time": "30分钟/天",
                "action": "按 projects/moltbook/community-strategy.md 执行",
                "blocking": False
            },
            {
                "task": "Knowledge Hub 共享协议",
                "project": "Knowledge-Hub",
                "time": "待定",
                "action": "设计 OpenClaw 间同步机制",
                "blocking": False
            }
        ]
    }

def load_income_analysis():
    """Load income analysis"""
    return {
        "当前可产生收入": [
            {"project": "Anti-Sleep", "potential": "$150-700/月", "status": "✅ 已发布", "action": "创建捐赠账户"},
        ],
        "1-2周内可产生": [
            {"project": "WeChat-Expert", "potential": "$500-2500/月", "status": "⏳ 待上架", "action": "注册 Apple Developer"},
        ],
        "长期潜力": [
            {"project": "Moltbook", "potential": "$0-500/月", "status": "🔄 探索中", "action": "建立社区影响力"},
            {"project": "WeChat-Publisher", "potential": "$0-200/月", "status": "🔄 运行中", "action": "服务化转型"},
        ]
    }

# Sidebar
st.sidebar.title("🎯 Clawd Dashboard")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "导航",
    ["📊 总览", "📁 项目详情", "✅ 待办事项", "💰 收入分析", "🚀 下一步行动"]
)

st.sidebar.markdown("---")
st.sidebar.info(f"最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Main content
if page == "📊 总览":
    st.markdown('<p class="main-header">📊 项目总览</p>', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("总项目数", "5", "+1 今天")
    with col2:
        st.metric("已完成", "3", "+2 今天")
    with col3:
        st.metric("进行中", "2", "")
    with col4:
        st.metric("月收入潜力", "$650-3700", "")
    
    st.markdown("---")
    
    # Projects overview
    st.subheader("📁 项目状态")
    
    projects = load_projects()
    
    for project in projects:
        with st.container():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.markdown(f"**{project['name']}**")
                st.markdown(f"<span class='{project['status_class']}'>{project['status']}</span>", unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"优先级: `{project['priority']}`")
            
            with col3:
                st.progress(project['progress'] / 100, text=f"{project['progress']}%")
            
            with col4:
                st.markdown(f"💰 {project['income_potential']}")
            
            st.markdown("---")
    
    # Action needed section
    st.subheader("🔥 需要你立即执行")
    
    st.markdown("""
    <div class="action-needed">
        <h4>⚡ 最快产生收入的路径 (5分钟)</h4>
        <ol>
            <li>创建 <a href="https://afdian.net" target="_blank">爱发电</a> 账户 (2分钟)</li>
            <li>创建 <a href="https://www.buymeacoffee.com" target="_blank">BuyMeACoffee</a> 账户 (2分钟)</li>
            <li>更新 README 中的捐赠链接 (1分钟)</li>
        </ol>
        <p><strong>预期:</strong> 24小时内开始产生下载和捐赠收入</p>
    </div>
    """, unsafe_allow_html=True)

elif page == "📁 项目详情":
    st.markdown('<p class="main-header">📁 项目详情</p>', unsafe_allow_html=True)
    
    projects = load_projects()
    
    for project in projects:
        with st.expander(f"{project['name']} - {project['status']}"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**状态:** <span class='{project['status_class']}'>{project['status']}</span>", unsafe_allow_html=True)
                st.markdown(f"**Agent:** `{project['agent']}`")
                st.markdown(f"**优先级:** {project['priority']}")
                st.markdown(f"**进度:** {project['progress']}%")
                st.markdown(f"**位置:** `{project['location']}`")
                
                if 'github' in project:
                    st.markdown(f"**GitHub:** [{project['github']}]({project['github']})")
                
                if 'run_cmd' in project:
                    st.code(f"cd {project['location']}\n{project['run_cmd']}", language="bash")
            
            with col2:
                st.markdown(f"**💰 收入潜力:**")
                st.info(project['income_potential'])
                
                st.markdown(f"**📅 最后更新:**")
                st.text(project['last_update'])
                
                st.markdown(f"**🎯 下一步:**")
                st.warning(project['next_action'])

elif page == "✅ 待办事项":
    st.markdown('<p class="main-header">✅ 待办事项</p>', unsafe_allow_html=True)
    
    todos = load_todos()
    
    for priority, items in todos.items():
        st.subheader(priority)
        
        for item in items:
            with st.container():
                if "高优先级" in priority:
                    css_class = "todo-high"
                elif "中优先级" in priority:
                    css_class = "todo-medium"
                else:
                    css_class = "todo-low"
                
                st.markdown(f"""
                <div class="{css_class}">
                    <strong>{item['task']}</strong> <span style="color: #666;">({item['time']})</span><br>
                    <span style="color: #888;">项目: {item['project']}</span><br>
                    <span style="color: #555;">💡 {item['action']}</span>
                </div>
                """, unsafe_allow_html=True)
                
                if item.get('blocking'):
                    st.caption("⛔ 阻塞其他任务")
                
                st.markdown("---")

elif page == "💰 收入分析":
    st.markdown('<p class="main-header">💰 收入分析</p>', unsafe_allow_html=True)
    
    income = load_income_analysis()
    
    # Income potential chart
    st.subheader("📈 月收入潜力")
    
    income_data = {
        "Anti-Sleep": 425,  # midpoint of 150-700
        "WeChat-Expert": 1500,  # midpoint of 500-2500
        "Moltbook": 250,  # midpoint of 0-500
        "WeChat-Publisher": 100  # midpoint of 0-200
    }
    
    st.bar_chart(income_data)
    
    st.info("💡 **总计潜力:** $650-3700/月")
    
    # Detailed breakdown
    for category, projects in income.items():
        st.subheader(category)
        
        for proj in projects:
            with st.container():
                col1, col2, col3 = st.columns([2, 1, 2])
                
                with col1:
                    st.markdown(f"**{proj['project']}**")
                    st.markdown(f"状态: {proj['status']}")
                
                with col2:
                    st.markdown(f"💰 **{proj['potential']}**")
                
                with col3:
                    st.markdown(f"🎯 **{proj['action']}**")
                
                st.markdown("---")

elif page == "🚀 下一步行动":
    st.markdown('<p class="main-header">🚀 下一步行动指南</p>', unsafe_allow_html=True)
    
    st.markdown("""
    ## ⚡ 最快路径：立即产生收入 (5分钟)
    
    ### 1. 创建捐赠账户 (4分钟)
    """);
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **爱发电 (中国用户)**
        1. 访问 https://afdian.net
        2. 点击 "创建主页"
        3. 填写名称和简介
        4. 获取链接
        
        ⏱️ 预计: 2分钟
        """)
    
    with col2:
        st.markdown("""
        **Buy Me A Coffee (国际)**
        1. 访问 https://www.buymeacoffee.com
        2. 点击 "Start Your Page"
        3. 使用 Google/Github 登录
        4. 获取链接
        
        ⏱️ 预计: 2分钟
        """)
    
    st.markdown("""
    ### 2. 更新 README (1分钟)
    ```bash
    cd ~/Desktop/AntiSleep
    # 编辑 README.md，替换以下占位符:
    # [爱发电](https://afdian.net/a/yourname)
    # [Buy Me A Coffee](https://www.buymeacoffee.com/yourname)
    git add README.md
    git commit -m "Update donation links"
    git push
    ```
    
    ---
    
    ## 📅 本周行动计划
    
    ### 周一 (今天)
    - [ ] 创建捐赠账户 (已完成？)
    - [ ] 更新 README (已完成？)
    - [ ] V2EX 发帖推广
    
    ### 周二
    - [ ] Twitter 分享
    - [ ] 监控下载数据
    - [ ] 注册 Apple Developer
    
    ### 周三-周四
    - [ ] App Store 上架准备
    - [ ] 截图和元数据准备
    
    ### 周五
    - [ ] 提交 App Store 审核
    - [ ] Moltbook 社区互动
    
    ---
    
    ## 🎯 成功指标
    
    ### Anti-Sleep
    - 首周下载: 100+
    - 首月下载: 500+
    - GitHub Stars: 50+
    - 捐赠收入: $100+
    
    ### WeChat-Expert
    - 首月下载: 100+
    - 评分: 4.5+
    - 收入: $500+
    
    ---
    
    ## 📊 项目状态速查
    
    | 项目 | 状态 | 下一步 | 收入潜力 |
    |------|------|--------|----------|
    | Anti-Sleep | ✅ 已发布 | 创建捐赠账户 | $150-700/月 |
    | WeChat-Expert | ✅ 可运行 | Apple Developer | $500-2500/月 |
    | Knowledge-Hub | ✅ 已完成 | 可使用 | 社区贡献 |
    | WeChat-Publisher | 🔄 运行中 | API集成 | $0-200/月 |
    | Moltbook | 🔄 探索中 | 社区互动 | $0-500/月 |
    """)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 🔗 快速链接")
st.sidebar.markdown("[📁 项目目录](file:///Users/kris2600/clawd/projects)")
st.sidebar.markdown("[📄 记忆库](file:///Users/kris2600/clawd/memory)")
st.sidebar.markdown("[✅ 待办事项](file:///Users/kris2600/clawd/backlog)")

st.sidebar.markdown("---")
st.sidebar.caption("🤖 Clawd Project Dashboard v1.0")
