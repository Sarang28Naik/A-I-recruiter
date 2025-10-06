Enhanced Job Creation & Management Platform
A Streamlit-based application featuring conversational job creation, AI-powered job description generation, and an administrative dashboard for managing job postings. Enhanced with modern UI styling, responsive design, and a smooth user experience.
Features
🤖 Conversational Job Creation
Natural language interface for creating job postings
Step-by-step guidance through all required fields
Real-time job details tracking and validation
Human-like conversation flow without technical jargon
✨ AI-Powered Job Description Generation
Automatic generation of professional job descriptions
Based on collected job details and requirements
Preview and editing capabilities before approval
Multiple format support (HTML, Markdown, Plain text)
📊 Admin Dashboard
Comprehensive job posting management
View all created job postings
Review conversation history for each posting
Job status management (Draft, Saved)
💡 UI Enhancements
Custom CSS Styling: Inter font, gradient backgrounds, glassmorphism, modern card layouts, hover effects, improved color scheme
Enhanced Chat Interface: Styled message bubbles, visual separation, improved input
Sidebar: Card-based job details display, progress indicators, action buttons
Admin Dashboard: Statistics cards, improved job listings, enhanced conversation history
Installation
Prerequisites

Python 3.11 or higher

Hugging Face API key (for AI functionality)

Setup Instructions

Clone or extract the project:

cd job_creation_platform


Install dependencies:

pip install -r requirements.txt


Set up your Hugging Face API key:

Linux / Mac:

export HUGGINGFACE_API_KEY=your-api-key-here


Windows (Command Prompt):

set HUGGINGFACE_API_KEY=your-api-key-here


Windows (PowerShell):

$env:HUGGINGFACE_API_KEY = "your-api-key-here"


Alternative using .env file:

HUGGINGFACE_API_KEY=your-api-key-here


Run the application:

streamlit run streamlit_app.py


Access the application:
Open your browser at http://localhost:8501
Usage Guide
Creating a Job Posting
Start Conversation: Open the main interface and begin chatting with the AI assistant
Provide Information: Answer questions about job title, level, department, location, etc. Submit responses with Enter or the "Send" button
Generate Description: Use the "Generate Job Description" button after providing basic details

Review & Save: Preview the AI-generated description and save the posting to the admin dashboard

Admin Dashboard

Job Management: View all created job postings, details, and conversation history

Navigation: Use the sidebar to switch between job creation and the admin dashboard

Technical Architecture
Components

Streamlit Application (streamlit_app.py) – Main web interface and logic

Conversation Engine (src/conversation_engine.py) – AI-powered conversation handling

Job Creation Agent – Natural language processing for job data collection

Job Description Generator – AI-powered professional description generation

AI Integration

Hugging Face API: Mistral-7B-Instruct-v0.3 model for NLP

Conversation Management: Context-aware dialogue handling

Content Generation: Professional job description creation

Data Extraction: Intelligent parsing of user inputs

Configuration

Environment Variables: HUGGINGFACE_API_KEY required for AI functionality

Customization Options:

Field order: Modify conversation flow in conversation_engine.py

Validation rules: Adjust field validation patterns

AI prompts: Fine-tune conversation prompts

Troubleshooting

File Not Found Error: Ensure you run from the project root, not src

API Key Error: Verify the Hugging Face API key and access to the Mistral model

Module Import Error: Run from the project root using streamlit run streamlit_app.py

Connection Issues: Check internet connection and firewall for outbound HTTPS requests

Development
Project Structure
job_creation_platform/
├── src/
│   └── conversation_engine.py   # AI conversation handling
├── streamlit_app.py             # Main Streamlit application
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
└── STREAMLIT_README.md          # Streamlit-specific instructions

Extending the Application

Add new fields by modifying conversation_engine.py

Customize validation rules

Integrate new AI models

Add additional admin dashboard features

Security Considerations

API Key Protection: Never commit keys to version control

Input Validation: All user inputs are validated and sanitized

Error Handling: Prevents information leakage
