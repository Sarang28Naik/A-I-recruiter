"""
Mock conversation engine for testing the enhanced UI
"""

import logging
import time
import re
from typing import Dict, Optional, List, Any, Tuple

logger = logging.getLogger(__name__)

class JobCreationAgent:
    """Mock job creation agent for testing purposes."""
    
    def __init__(self):
        self.field_prompts = {
            "title": {
                "prompt": "What is the job title for this position?",
                "example": "Senior Software Engineer, Marketing Manager, Data Analyst"
            },
            "department": {
                "prompt": "Which department will this position be in?",
                "example": "Engineering, Marketing, Sales, HR, Finance"
            },
            "level": {
                "prompt": "What is the seniority level for this role?",
                "example": "Entry Level, Mid Level, Senior Level, Executive"
            },
            "location": {
                "prompt": "Where will this position be located?",
                "example": "New York, NY, Remote, San Francisco, CA"
            },
            "job_type": {
                "prompt": "What type of employment is this?",
                "example": "Full-time, Part-time, Contract, Internship"
            },
            "salary_range": {
                "prompt": "What is the salary range for this position?",
                "example": "$80,000 - $120,000, $50-70k, Competitive"
            },
            "description": {
                "prompt": "Please provide a brief job description:",
                "example": "We are looking for a skilled professional to join our team..."
            },
            "requirements": {
                "prompt": "What are the key requirements for this role?",
                "example": "Bachelor's degree, 3+ years experience, Python skills"
            },
            "responsibilities": {
                "prompt": "What will be the main responsibilities?",
                "example": "Develop software, Lead projects, Collaborate with teams"
            },
            "benefits": {
                "prompt": "What benefits does this position offer?",
                "example": "Health insurance, 401k, Flexible hours, Remote work"
            }
        }
        # Removed valid_locations list as it's no longer needed

    def is_valid_input(self, user_input: str, field: str) -> Tuple[bool, str]:
        """Validate user input based on the field type."""
        user_input = user_input.strip()
        if not user_input:
            return False, "Input cannot be empty."
        
        # Allow numbers and special characters only for salary_range
        if field == "salary_range":
            # Accept inputs like "$50,000 - $70,000", "$50-70k", "Competitive", or similar
            if re.match(r'^\s*[\d\s$,-]*[kK]?\s*$', user_input) or user_input.lower() in ["competitive", "negotiable"]:
                return True, ""
            return False, "Please provide a valid salary range (e.g., $80,000 - $120,000, $50-70k, Competitive)."
        
        # For all other fields, reject inputs that are purely numbers or special characters
        if re.match(r'^\s*[\d\s\W]*$', user_input):
            return False, f"Please provide a valid {field.replace('_', ' ')} (e.g., {self.field_prompts[field]['example']}). Use meaningful text instead of only numbers or special characters."
        
        # No specific validation for location; accept any meaningful text
        return True, ""

    def process_message(self, user_message: str, current_state: Dict, next_field: str, conversation_history: List) -> Tuple[bool, str, Dict]:
        """Process user message with improved validation."""
        try:
            # Simulate processing delay
            time.sleep(0.5)
            
            if not next_field:
                return True, "Great! We have collected all the information needed for your job posting. You can now generate a job description or create the posting.", {}
            
            # Validate user input
            is_valid, error_message = self.is_valid_input(user_message, next_field)
            if not is_valid:
                return False, error_message, {}
            
            # Extract the user's input for the current field
            extracted_data = {next_field: user_message.strip()}
            
            # Get the next field to ask about
            field_order = ["title", "department", "level", "location", "job_type", "salary_range", "description", "requirements", "responsibilities", "benefits"]
            current_index = field_order.index(next_field) if next_field in field_order else -1
            
            if current_index < len(field_order) - 1:
                next_field_to_ask = field_order[current_index + 1]
                prompt_info = self.field_prompts.get(next_field_to_ask, {})
                response = f"Perfect! I've recorded '{user_message}' for {next_field.replace('_', ' ')}. Now, {prompt_info.get('prompt', 'What would you like to add next?')} (e.g., {prompt_info.get('example', 'Please provide details')})"
            else:
                response = "Excellent! We have collected all the information needed for your job posting. You can now generate a job description or create the posting."
                
            return True, response, extracted_data
            
        except Exception as e:
            logger.error(f"Error in process_message: {str(e)}")
            return False, f"I had trouble processing that. Could you please try again?", {}

class JobDescriptionGenerator:
    """Mock job description generator for testing purposes."""
    
    def __init__(self):
        pass
    
    def generate_description(self, job_data: Dict) -> Tuple[bool, str]:
        """Mock job description generation."""
        try:
            # Simulate processing delay
            time.sleep(1)
            
            title = job_data.get('title', 'Position')
            department = job_data.get('department', 'Department')
            level = job_data.get('level', 'Level')
            location = job_data.get('location', 'Location')
            job_type = job_data.get('job_type', 'Full-time')
            
            description = f"""
# {title}

**Department:** {department}  
**Level:** {level}  
**Location:** {location}  
**Type:** {job_type}

## About the Role

We are seeking a talented {title} to join our {department} team. This {level.lower()} position offers an exciting opportunity to contribute to our growing organization.

## Key Responsibilities

- Lead and execute strategic initiatives within the {department} department
- Collaborate with cross-functional teams to achieve business objectives
- Drive innovation and continuous improvement in processes and systems
- Mentor and guide team members to achieve their professional goals

## Requirements

- Bachelor's degree in relevant field or equivalent experience
- Proven track record in {department.lower()} or related field
- Strong analytical and problem-solving skills
- Excellent communication and leadership abilities
- Experience with industry-standard tools and technologies

## What We Offer

- Competitive salary and comprehensive benefits package
- Flexible work arrangements and remote work options
- Professional development opportunities and career growth
- Collaborative and inclusive work environment
- Health, dental, and vision insurance
- 401(k) retirement plan with company matching

Join our team and make a meaningful impact while advancing your career in a supportive and dynamic environment.
"""
            
            return True, description.strip()
            
        except Exception as e:
            logger.error(f"Error in mock generate_description: {str(e)}")
            return False, f"Failed to generate job description: {str(e)}"