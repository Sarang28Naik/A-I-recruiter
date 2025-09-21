"""
Streamlit Application with Enhanced UI

This module provides a comprehensive Streamlit web application for the Job Creation workflow.
It includes conversational job creation, AI-powered job description generation, admin dashboard, and JSON export features.
Enhanced with modern HTML/CSS/JS styling similar to the reference design.
"""

import os
import json
import logging
import streamlit as st
from typing import Dict, Optional, List, Any
import uuid
from datetime import datetime
import time
import hashlib

# Import the conversation engine
from src.conversation_engine import JobCreationAgent, JobDescriptionGenerator

# Set up logging
logging.basicConfig(level=logging.DEBUG,
                    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    handlers=[
                        logging.StreamHandler(),
                        logging.FileHandler("job_creation_streamlit.log")
                    ])
logger = logging.getLogger("job_creation_streamlit")

# Page configuration
st.set_page_config(
    page_title="Job Creation Assistant",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load external CSS
def load_custom_css():
    try:
        with open("styles.css", "r") as f:
            css = f.read()
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.error("styles.css file not found. Please ensure it exists in the same directory as this script.")
        logger.error("styles.css file not found")

def initialize_session_state():
    """Initialize Streamlit session state with no pre-loaded conversation."""
    if "form_state" not in st.session_state:
        st.session_state.form_state = {
            "title": None,
            "department": None,
            "level": None,
            "location": None,
            "job_type": None,
            "salary_range": None,
            "description": None,
            "requirements": None,
            "responsibilities": None,
            "benefits": None
        }
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = [
            {"role": "assistant", "content": "Hello! I'm your job creation assistant. I'll help you create a comprehensive job posting by asking a series of questions. Let's start with the job title. What position are you looking to fill?", "message_id": str(uuid.uuid4())}
        ]
    if "job_postings" not in st.session_state:
        st.session_state.job_postings = {}
    if "next_field" not in st.session_state:
        st.session_state.next_field = "title"
    if "show_admin_dashboard" not in st.session_state:
        st.session_state.show_admin_dashboard = False
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "conversation_started" not in st.session_state:
        st.session_state.conversation_started = True
    if "created_at" not in st.session_state:
        st.session_state.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if "job_agent" not in st.session_state:
        try:
            api_key = os.environ.get("HUGGINGFACE_API_KEY")
            if not api_key:
                st.error("HUGGINGFACE_API_KEY environment variable not set. Please set it to use the application.")
                st.session_state.job_agent = None
                st.session_state.description_generator = None
            else:
                st.session_state.job_agent = JobCreationAgent()
                st.session_state.description_generator = JobDescriptionGenerator()
                logger.info("Job Creation Agent and Description Generator initialized successfully")
        except Exception as e:
            st.error(f"Failed to initialize components: {str(e)}")
            logger.error(f"Initialization error: {str(e)}", exc_info=True)
            st.session_state.job_agent = None
            st.session_state.description_generator = None
    if "last_submission_time" not in st.session_state:
        st.session_state.last_submission_time = 0
    if "submission_processing" not in st.session_state:
        st.session_state.submission_processing = False
    if "message_ids" not in st.session_state:
        st.session_state.message_ids = set()
    if "validation_attempts" not in st.session_state:
        st.session_state.validation_attempts = {}

def get_next_field():
    """Determine the next field that needs to be filled."""
    try:
        field_order = [
            "title", "department", "level", "location", "job_type",
            "salary_range", "description", "requirements", "responsibilities", "benefits"
        ]
        for field in field_order:
            if st.session_state.form_state[field] is None:
                logger.debug(f"Next field: {field}")
                return field
        logger.debug("All fields filled")
        return None
    except Exception as e:
        logger.error(f"Error in get_next_field: {str(e)}", exc_info=True)
        return None

def start_conversation():
    """Start a new conversation session."""
    try:
        if not st.session_state.conversation_started:
            initial_message = {
                "role": "assistant",
                "content": "Hello! I'm your job creation assistant. I'll help you create a comprehensive job posting by asking a series of questions. Let's start with the job title. What position are you looking to fill?",
                "message_id": str(uuid.uuid4())
            }
            st.session_state.conversation_history.append(initial_message)
            st.session_state.message_ids.add(initial_message["message_id"])
            st.session_state.conversation_started = True
            st.session_state.next_field = "title"
            logger.debug("Conversation started")
    except Exception as e:
        logger.error(f"Error in start_conversation: {str(e)}", exc_info=True)

def clean_conversation_history():
    """Remove duplicate messages based on message_id."""
    try:
        if not st.session_state.conversation_history:
            return
        cleaned_history = []
        seen_ids = set()
        for message in st.session_state.conversation_history:
            message_id = message.get("message_id")
            if message_id and message_id not in seen_ids:
                cleaned_history.append(message)
                seen_ids.add(message_id)
            else:
                logger.warning(f"Removed duplicate message: {message['content']}")
        st.session_state.conversation_history = cleaned_history
        st.session_state.message_ids = seen_ids
        logger.debug(f"Conversation history cleaned: {len(cleaned_history)} messages")
    except Exception as e:
        logger.error(f"Error in clean_conversation_history: {str(e)}", exc_info=True)

def process_user_message(user_message: str):
    """Process a user message and return the assistant's response."""
    if not st.session_state.job_agent:
        st.error("Job Creation Agent is not initialized. Please check your API key.")
        return
    current_time = time.time()
    message_hash = hashlib.md5((user_message + str(current_time)).encode()).hexdigest()
    if st.session_state.submission_processing or message_hash in st.session_state.message_ids:
        logger.debug("Ignoring duplicate or concurrent submission")
        return
    if current_time - st.session_state.last_submission_time < 2:
        logger.debug("Ignoring rapid submission")
        return
    st.session_state.submission_processing = True
    st.session_state.last_submission_time = current_time
    st.session_state.message_ids.add(message_hash)
    try:
        logger.debug(f"Processing user message: {user_message}")
        logger.debug(f"Before: form_state={st.session_state.form_state}, history_length={len(st.session_state.conversation_history)}")
        clean_conversation_history()
        user_message_entry = {
            "role": "user",
            "content": user_message,
            "message_id": message_hash
        }
        st.session_state.conversation_history.append(user_message_entry)
        next_field = get_next_field()
        st.session_state.next_field = next_field
        success, assistant_response, extracted_data = st.session_state.job_agent.process_message(
            user_message=user_message,
            current_state=st.session_state.form_state,
            next_field=next_field,
            conversation_history=st.session_state.conversation_history
        )
        if success:
            if extracted_data:
                for field, value in extracted_data.items():
                    if field in st.session_state.form_state:
                        st.session_state.form_state[field] = value
                        logger.debug(f"Updated form_state: {field} = {value}")
            assistant_message_entry = {
                "role": "assistant",
                "content": assistant_response,
                "message_id": str(uuid.uuid4())
            }
            st.session_state.conversation_history.append(assistant_message_entry)
            st.session_state.message_ids.add(assistant_message_entry["message_id"])
            st.session_state.next_field = get_next_field()
            st.session_state.validation_attempts.pop(next_field, None)
            logger.debug(f"After: form_state={st.session_state.form_state}, history_length={len(st.session_state.conversation_history)}")
            st.rerun()
        else:
            # Track validation attempts
            attempts = st.session_state.validation_attempts.get(next_field, 0) + 1
            st.session_state.validation_attempts[next_field] = attempts
            if attempts >= 3:
                st.warning(f"Having trouble with {next_field.replace('_', ' ')}. Skipping to next field.")
                st.session_state.form_state[next_field] = user_message  # Accept input anyway
                st.session_state.next_field = get_next_field()
                assistant_message_entry = {
                    "role": "assistant",
                    "content": f"Alright, I'll accept '{user_message}' for {next_field.replace('_', ' ')} and move on. {st.session_state.job_agent.field_prompts[st.session_state.next_field]['prompt']} (e.g., {st.session_state.job_agent.field_prompts[st.session_state.next_field]['example']})",
                    "message_id": str(uuid.uuid4())
                }
                st.session_state.conversation_history.append(assistant_message_entry)
                st.session_state.message_ids.add(assistant_message_entry["message_id"])
                st.session_state.validation_attempts.pop(next_field, None)
                logger.debug(f"Skipped {next_field} after {attempts} failed attempts")
                st.rerun()
            else:
                st.error(f"Error processing message: {assistant_response}")
                logger.warning(f"Processing failed: {assistant_response}")
        clean_conversation_history()
    except Exception as e:
        st.error(f"Unexpected error: {str(e)}. Please try again or check logs.")
        logger.error(f"Error in process_user_message: {str(e)}", exc_info=True)
    finally:
        st.session_state.submission_processing = False

def generate_job_description():
    """Generate a complete job description using the collected data."""
    if not st.session_state.description_generator:
        st.error("Job Description Generator is not initialized.")
        return None
    required_fields = ["title", "department", "level"]
    missing_fields = [field for field in required_fields if not st.session_state.form_state.get(field)]
    if missing_fields:
        st.warning(f"Please provide the following information before generating a job description: {', '.join(missing_fields)}")
        return None
    try:
        success, job_description = st.session_state.description_generator.generate_description(st.session_state.form_state)
        if success:
            return job_description
        else:
            st.error(f"Failed to generate job description: {job_description}")
            return None
    except Exception as e:
        logger.error(f"Error in generate_job_description: {str(e)}", exc_info=True)
        st.error(f"Generation error: {str(e)}")
        return None

def save_job_posting():
    """Save the current job posting to session state."""
    try:
        job_data = st.session_state.form_state.copy()
        job_id = str(uuid.uuid4())
        st.session_state.job_postings[job_id] = {
            'data': job_data,
            'conversation_history': st.session_state.conversation_history.copy(),
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        logger.info(f"Saved job posting with ID: {job_id}")
        return job_id
    except Exception as e:
        logger.error(f"Error saving job posting: {str(e)}", exc_info=True)
        return None

def export_job_details():
    """Export current job details as JSON."""
    try:
        job_data = {
            'session_id': st.session_state.session_id,
            'form_state': st.session_state.form_state,
            'created_at': st.session_state.created_at
        }
        json_data = json.dumps(job_data, indent=2)
        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name=f"job_posting_{st.session_state.session_id[:8]}.json",
            mime="application/json"
        )
    except Exception as e:
        logger.error(f"Error exporting job details: {str(e)}", exc_info=True)
        st.error("Failed to export job details.")

def reset_conversation():
    """Reset the conversation and form state."""
    try:
        st.session_state.form_state = {k: None for k in st.session_state.form_state.keys()}
        st.session_state.conversation_history = []
        st.session_state.next_field = "title"
        st.session_state.conversation_started = False
        st.session_state.message_ids.clear()
        st.session_state.validation_attempts.clear()
        logger.info("Conversation reset")
    except Exception as e:
        logger.error(f"Error resetting conversation: {str(e)}", exc_info=True)

def render_job_creation_interface():
    """Render the main job creation interface with enhanced styling."""
    try:
        # App header
        st.markdown("""
        <div class="app-header">
            <div class="logo">
                <i class="fas fa-briefcase"></i>
                Job Creation Assistant
            </div>
            <div class="app-subtitle">Create professional job postings through natural conversation</div>
        </div>
        """, unsafe_allow_html=True)
        
        start_conversation()
        
        # Main content layout
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Chat container
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            
            # Conversation display
            st.markdown('<div class="chat-messages">', unsafe_allow_html=True)
            chat_container = st.container()
            with chat_container:
                clean_conversation_history()
                for message in st.session_state.conversation_history:
                    message_content = f"{message['content']}"
                    message_class = "assistant-message" if message["role"] == "assistant" else "user-message"
                    st.markdown(f'<div class="chat-message {message_class}">{message_content}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Input section
            st.subheader("✍️ Your Response")
            with st.form(key=f"chat_form_{st.session_state.session_id}", clear_on_submit=True):
                user_input = st.text_input(
                    "Type your message here:",
                    key=f"user_input_{st.session_state.session_id}",
                    placeholder="Enter your response...",
                    label_visibility="collapsed"
                )
                
                col_send, col_generate, col_export = st.columns([2, 1, 1])
                
                with col_send:
                    send_button = st.form_submit_button(
                        "📤 Send Message", 
                        type="primary", 
                        disabled=st.session_state.submission_processing,
                        use_container_width=True
                    )
                
                if send_button and user_input.strip():
                    process_user_message(user_input.strip())
            
            # Action buttons outside the form
            col_generate, col_export = st.columns(2)
            
            with col_generate:
                if st.button("🎯 Generate Job Description", key="generate_desc", use_container_width=True):
                    with st.spinner("Generating job description..."):
                        job_description = generate_job_description()
                        if job_description:
                            st.success("Job description generated successfully!")
                            st.markdown(f"""
                            <div class="generated-content">
                                <h3><i class="fas fa-file-alt"></i> Generated Job Description</h3>
                                <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #667eea;">
                                    {job_description.replace(chr(10), '<br>')}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if st.button("💾 Save Job Posting", key="save_job"):
                                job_id = save_job_posting()
                                if job_id:
                                    st.success(f"Job posting saved with ID: {job_id}")
            
            with col_export:
                if st.button("📥 Export Details", key="export_details", use_container_width=True):
                    export_job_details()
            st.markdown('</div>', unsafe_allow_html=True)  # Close chat-container
        
        with col2:
            # Sidebar with job details
            st.markdown("""
            <div class="sidebar-container">
                <div class="sidebar-header">
                    <h3><i class="fas fa-clipboard-list"></i> Job Details</h3>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Progress indicator
            filled_fields = sum(1 for v in st.session_state.form_state.values() if v is not None and str(v).strip())
            total_fields = len(st.session_state.form_state)
            progress = filled_fields / total_fields
            
            st.progress(progress)
            st.markdown(f"**Progress:** {filled_fields}/{total_fields} fields completed ({int(progress * 100)}%)")
            
            # Job details display
            fields = [
                ("title", "Job Title", "💼"),
                ("level", "Job Level", "📊"),
                ("department", "Department", "🏢"),
                ("location", "Location", "📍"),
                ("job_type", "Job Type", "⏰"),
                ("salary_range", "Salary Range", "💰"),
                ("description", "Description", "📝"),
                ("requirements", "Requirements", "✅"),
                ("responsibilities", "Responsibilities", "🎯"),
                ("benefits", "Benefits", "🎁")
            ]
            
            for field_key, field_label, icon in fields:
                value = st.session_state.form_state.get(field_key)
                if value and str(value).strip():
                    st.markdown(f"""
                    <div class="detail-item">
                        <label>{icon} {field_label}</label>
                        <div class="detail-value filled">{value}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="detail-item">
                        <label>{icon} {field_label}</label>
                        <div class="detail-value">Not provided yet</div>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Action buttons
            st.markdown("---")
            if st.button("🔄 Start New Job Posting", use_container_width=True):
                reset_conversation()
                st.rerun()
        
    except Exception as e:
        logger.error(f"Error in render_job_creation_interface: {str(e)}", exc_info=True)
        st.error(f"Interface error: {str(e)}")

def render_admin_dashboard():
    """Render the admin dashboard with enhanced styling."""
    try:
        # Admin header
        st.markdown("""
        <div class="admin-header">
            <div class="logo">
                <i class="fas fa-shield-alt"></i>
                Admin Dashboard
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if not st.session_state.job_postings:
            st.info("📋 No job postings have been created yet.")
            return
        
        # Statistics
        st.subheader("📊 Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        total_jobs = len(st.session_state.job_postings)
        completed_jobs = sum(1 for job in st.session_state.job_postings.values() 
                           if all(job['data'].get(field) for field in ['title', 'department', 'level']))
        
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{total_jobs}</div>
                <div class="stat-label">Total Jobs</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{completed_jobs}</div>
                <div class="stat-label">Completed</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{total_jobs - completed_jobs}</div>
                <div class="stat-label">In Progress</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            completion_rate = int((completed_jobs / total_jobs * 100)) if total_jobs > 0 else 0
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{completion_rate}%</div>
                <div class="stat-label">Completion Rate</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Job postings list
        st.subheader(f"📋 Job Postings ({len(st.session_state.job_postings)})")
        
        for job_id, job_posting in st.session_state.job_postings.items():
            with st.expander(f"💼 {job_posting['data'].get('title', 'Untitled')} (ID: {job_id[:8]}...)"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📝 Job Details")
                    for field, value in job_posting['data'].items():
                        if value is not None and str(value).strip():
                            st.write(f"**{field.replace('_', ' ').title()}:** {value}")
                
                with col2:
                    st.subheader("💬 Conversation Summary")
                    conversation_length = len(job_posting.get('conversation_history', []))
                    st.write(f"**Conversation turns:** {conversation_length}")
                    st.write(f"**Created at:** {job_posting.get('created_at', 'Unknown')}")
                    
                    if st.button(f"👁️ View Full Conversation", key=f"view_conv_{job_id}"):
                        st.subheader("📜 Full Conversation History")
                        for message in job_posting.get('conversation_history', []):
                            role = "👤 You" if message["role"] == "user" else "🤖 Assistant"
                            if message["role"] == "user":
                                st.markdown(f'<div class="user-message">{role}: {message["content"]}</div>', unsafe_allow_html=True)
                            else:
                                st.markdown(f'<div class="assistant-message">{role}: {message["content"]}</div>', unsafe_allow_html=True)
                
    except Exception as e:
        logger.error(f"Error in render_admin_dashboard: {str(e)}", exc_info=True)
        st.error(f"Dashboard error: {str(e)}")

def main():
    """Main application function with enhanced UI."""
    try:
        # Load custom CSS
        load_custom_css()
        
        initialize_session_state()
        
        # Sidebar navigation
        with st.sidebar:
            st.markdown("""
            <div style="text-align: center; padding: 20px;">
                <h2 style="color: #667eea;">🚀 Navigation</h2>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("💼 Job Creation", type="primary", use_container_width=True):
                st.session_state.show_admin_dashboard = False
                st.rerun()
            
            if st.button("🛡️ Admin Dashboard", use_container_width=True):
                st.session_state.show_admin_dashboard = True
                st.rerun()
            
            st.markdown("---")
            
            # Session info
            st.markdown("**📊 Session Info**")
            st.write(f"**Session ID:** {st.session_state.session_id[:8]}...")
            st.write(f"**Job Postings:** {len(st.session_state.job_postings)}")
            
            # API status
            api_key = os.environ.get("HUGGINGFACE_API_KEY")
            if api_key:
                st.success("✅ API Key Configured")
            else:
                st.error("❌ API Key Missing")
                st.markdown("Set `HUGGINGFACE_API_KEY` environment variable")
        
        # Main content
        if st.session_state.show_admin_dashboard:
            render_admin_dashboard()
        else:
            render_job_creation_interface()
            
    except Exception as e:
        st.error(f"Application error: {str(e)}. Please restart the app or check logs.")
        logger.error(f"Main application error: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()