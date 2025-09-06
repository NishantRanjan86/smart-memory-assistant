import sys
import os

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import json
from datetime import datetime
from database.connection import db_manager
from database.models import Project, Memory

# Page configuration
st.set_page_config(
    page_title="Smart Memory Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
@st.cache_resource
def init_database():
    db_manager.create_tables()
    return db_manager

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.db = init_database()

def get_projects():
    """Get all projects from database"""
    db = db_manager.get_db_session()
    try:
        projects = db.query(Project).all()
        return [(p.name, p.id) for p in projects]
    finally:
        db.close()

def get_memories(project_id=None):
    """Get memories from database with project names"""
    db = db_manager.get_db_session()
    try:
        query = db.query(Memory, Project).join(Project)
        if project_id:
            query = query.filter(Memory.project_id == project_id)
        results = query.order_by(Memory.updated_at.desc()).limit(10).all()
        
        # Convert to memory objects with project names attached
        memories = []
        for memory, project in results:
            memory.project_name = project.name  # Add project name as attribute
            memories.append(memory)
        
        return memories
    finally:
        db.close()

def get_project_memories(project_id):
    """Get memories for a specific project"""
    db = db_manager.get_db_session()
    try:
        memories = db.query(Memory).filter(Memory.project_id == project_id).order_by(Memory.updated_at.desc()).all()
        return memories
    finally:
        db.close()

def save_memory(project_name, memory_type, title, content, tags, importance):
    """Save memory to database"""
    db = db_manager.get_db_session()
    try:
        # Get or create project
        project = db.query(Project).filter(Project.name == project_name).first()
        if not project:
            project = Project(name=project_name, description=f"Project: {project_name}")
            db.add(project)
            db.commit()
            db.refresh(project)
        
        # Create memory
        memory = Memory(
            project_id=project.id,
            memory_type=memory_type,
            title=title,
            content=content,
            tags=tags if tags else [],
            importance_score=importance,
            source_platform="streamlit"
        )
        
        db.add(memory)
        db.commit()
        return True, f"Memory saved to project '{project_name}'"
        
    except Exception as e:
        db.rollback()
        return False, f"Error saving memory: {str(e)}"
    finally:
        db.close()

# Main App
st.title("🧠 Smart Memory Assistant")
st.markdown("**Your AI-powered persistent memory system**")

# Sidebar
st.sidebar.title("📊 Status")
st.sidebar.success("✅ Database Connected")
st.sidebar.success("✅ Streamlit Running")

# Get current stats
projects = get_projects()
recent_memories = get_memories()

st.sidebar.metric("Projects", len(projects))
st.sidebar.metric("Total Memories", len(recent_memories))

# Main content tabs
tab1, tab2, tab3 = st.tabs(["💾 Add Memory", "🔍 View Memories", "📊 Projects"])

with tab1:
    st.subheader("Add New Memory")
    
    with st.form("memory_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            project_name = st.text_input(
                "Project Name", 
                placeholder="my-awesome-project",
                help="Name of the project this memory belongs to"
            )
            
            memory_type = st.selectbox(
                "Memory Type",
                ["solution", "code_pattern", "preference", "context"],
                help="What type of memory is this?"
            )
            
            title = st.text_input(
                "Memory Title",
                placeholder="Fixed authentication bug with JWT tokens",
                help="Brief, descriptive title"
            )
            
            content = st.text_area(
                "Memory Content",
                placeholder="Describe what you learned, solved, or want to remember...",
                height=100,
                help="Detailed content of the memory"
            )
        
        with col2:
            importance = st.slider(
                "Importance", 
                min_value=1, 
                max_value=10, 
                value=5,
                help="How important is this memory?"
            )
            
            tags_input = st.text_input(
                "Tags (comma-separated)",
                placeholder="authentication, jwt, bug-fix",
                help="Tags to categorize this memory"
            )
        
        submitted = st.form_submit_button("💾 Save Memory", type="primary", use_container_width=True)
        
        if submitted:
            if not all([project_name, title, content]):
                st.error("Please fill in Project Name, Title, and Content")
            else:
                # Process tags
                tags = [tag.strip() for tag in tags_input.split(",")] if tags_input else []
                
                # Save memory
                success, message = save_memory(project_name, memory_type, title, content, tags, importance)
                
                if success:
                    st.success(message)
                    st.balloons()
                    st.rerun()  # Refresh the page to show new memory
                else:
                    st.error(message)

with tab2:
    st.subheader("Recent Memories")
    
    # Filter options
    col1, col2 = st.columns([1, 1])
    with col1:
        filter_project = st.selectbox(
            "Filter by Project", 
            ["All Projects"] + [name for name, _ in projects],
            key="filter_project"
        )
    
    with col2:
        filter_type = st.selectbox(
            "Filter by Type",
            ["All Types", "solution", "code_pattern", "preference", "context"],
            key="filter_type"
        )
    
    # Get filtered memories
    project_id = None
    if filter_project != "All Projects":
        project_id = next((pid for name, pid in projects if name == filter_project), None)
    
    memories = get_memories(project_id)
    
    # Filter by type
    if filter_type != "All Types":
        memories = [m for m in memories if m.memory_type == filter_type]
    
    if memories:
        for memory in memories:
            with st.expander(f"💭 {memory.title} ({memory.memory_type}) - Importance: {memory.importance_score}/10"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Content:** {memory.content}")
                    if memory.tags:
                        st.write(f"**Tags:** {', '.join(memory.tags)}")
                
                with col2:
                    st.write(f"**Project:** {memory.project_name}")
                    st.write(f"**Created:** {memory.created_at.strftime('%Y-%m-%d %H:%M')}")
                    st.write(f"**Updated:** {memory.updated_at.strftime('%Y-%m-%d %H:%M')}")
                    st.write(f"**Source:** {memory.source_platform}")
    else:
        st.info("No memories found. Add some memories to get started!")

with tab3:
    st.subheader("Projects Overview")
    
    if projects:
        for project_name, project_id in projects:
            project_memories = get_project_memories(project_id)
            
            with st.expander(f"📁 {project_name} ({len(project_memories)} memories)"):
                if project_memories:
                    for memory in project_memories[:5]:  # Show first 5
                        st.write(f"• **{memory.title}** ({memory.memory_type}) - {memory.created_at.strftime('%m/%d')}")
                    
                    if len(project_memories) > 5:
                        st.write(f"... and {len(project_memories) - 5} more memories")
                else:
                    st.write("No memories in this project yet.")
    else:
        st.info("No projects yet. Create your first memory to start a project!")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    **Smart Memory Assistant v1.0**
    
    🔧 Built with Streamlit
    💾 SQLite Database  
    🧠 AI-Powered Memory
    """
)
