import os
import logging
import json
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    from transformers import pipeline
except Exception as e:
    pipeline = None
    logger.warning(f"Transformers not available, AI chatbot disabled: {e}")

# Use a more appropriate model for conversation when available
if pipeline:
    try:
        # Try to use a model better suited for conversation
        chatbot = pipeline("text-generation", model="microsoft/DialoGPT-medium")
    except Exception as e:
        logger.warning(f"Failed to load DialoGPT-medium, falling back to distilgpt2: {e}")
        chatbot = pipeline("text-generation", model="distilgpt2")
else:
    chatbot = None

def get_chatbot_response(user_input):
    """
    Generate a career counseling response using AI.
    
    Args:
        user_input (str): User's question or message
        
    Returns:
        str: AI-generated response
    """
    if not user_input or not user_input.strip():
        return "Please provide a question or message so I can help you with your career."

    if chatbot is None:
        return "AI chatbot is unavailable in this environment. Please try again later."
    
    try:
        # Enhanced prompt for career counseling
        career_prompt = f"""
You are an AI career counselor. Provide helpful, professional advice for the following question.
Focus on practical career guidance, job search tips, skill development, or industry insights.

User Question: {user_input}

Career Counselor Response:"""
        
        response = chatbot(
            career_prompt, 
            max_length=150, 
            do_sample=True, 
            temperature=0.7,
            pad_token_id=50256
        )[0]["generated_text"]
        
        # Extract only the response part
        if "Career Counselor Response:" in response:
            response = response.split("Career Counselor Response:")[-1].strip()
        
        # Clean up the response
        response = response.replace("User Question:", "").strip()
        
        # Ensure response is not too long
        if len(response) > 200:
            response = response[:200] + "..."
            
        return response if response else "I'm here to help with your career questions. Could you please rephrase your question?"
        
    except Exception as e:
        logger.error(f"Error generating chatbot response: {e}")
        return "I'm having trouble processing your request right now. Please try again in a moment."

def analyze_resume_for_career_advice(resume_text):
    """
    Analyze resume text and provide career advice using optimized processing.
    
    Args:
        resume_text (str): The resume text to analyze
        
    Returns:
        dict: Analysis results with career advice
    """
    if not resume_text or not resume_text.strip():
        return {"error": "No resume text provided for analysis."}

    if chatbot is None:
        # Fall back to fast analysis when AI models are unavailable
        return fast_resume_analysis(resume_text)
    
    start_time = time.time()
    
    try:
        # Optimize: Use a much shorter, focused prompt for faster processing
        # Limit resume text to 500 chars for faster processing
        resume_summary = resume_text[:500].replace('\n', ' ').strip()
        
        # Simplified prompt for faster generation
        analysis_prompt = f"""Resume: {resume_summary}
Job title:"""
        
        # Use faster generation parameters
        response = chatbot(
            analysis_prompt,
            max_length=50,  # Much shorter response
            do_sample=False,  # Deterministic for speed
            temperature=0.1,  # Lower temperature for consistency
            pad_token_id=50256
        )[0]["generated_text"]
        
        # Extract job title
        job_title = response.split("Job title:")[-1].strip() if "Job title:" in response else "Software Developer"
        
        # Use existing utility functions for faster skill extraction
        from app.utils.resume_parser import extract_skills, extract_summary_and_title
        
        # Extract skills using existing optimized functions (this is fast)
        extracted_skills = extract_skills(resume_text)
        summary, _ = extract_summary_and_title(resume_text)
        
        # Generate quick career advice based on skills
        skill_gaps = []
        if not any('cloud' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Cloud Computing")
        if not any('python' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Python Programming")
        if not any('database' in skill.lower() or 'sql' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Database Management")
            
        # Calculate match score based on skill count
        match_score = min(85, len(extracted_skills) * 10)
        
        # Generate quick career advice
        career_advice = f"Based on your {len(extracted_skills)} skills, focus on {', '.join(skill_gaps[:2]) if skill_gaps else 'advanced technologies'} for career growth."
        
        # Quick certification recommendations
        certifications = []
        if skill_gaps:
            if "Cloud Computing" in skill_gaps:
                certifications.append("AWS Certified Cloud Practitioner")
            if "Python Programming" in skill_gaps:
                certifications.append("Python Programming Certification")
            if "Database Management" in skill_gaps:
                certifications.append("SQL Database Certification")
        
        analysis_time = time.time() - start_time
        logger.info(f"AI resume analysis completed in {analysis_time:.2f} seconds")
        
        return {
            "job_title": job_title,
            "extracted_skills": extracted_skills[:10],  # Limit to top 10 skills
            "skill_gaps": skill_gaps,
            "match_score": match_score,
            "career_advice": career_advice,
            "certification_recommendations": certifications,
            "analysis_time": f"{analysis_time:.2f}s"
        }
            
    except Exception as e:
        logger.error(f"Error analyzing resume: {e}")
        # Return a fast fallback response
        return {
            "job_title": "Software Developer",
            "extracted_skills": ["Programming", "Problem Solving"],
            "skill_gaps": ["Cloud Computing", "DevOps"],
            "match_score": 65,
            "career_advice": "Consider strengthening your cloud and DevOps skills for broader job opportunities.",
            "certification_recommendations": ["AWS Certified Cloud Practitioner", "Docker Certified Associate"]
        }

def fast_resume_analysis(resume_text):
    """
    Ultra-fast resume analysis without AI for immediate response.
    
    Args:
        resume_text (str): The resume text to analyze
        
    Returns:
        dict: Quick analysis results
    """
    if not resume_text or not resume_text.strip():
        return {"error": "No resume text provided for analysis."}
    
    start_time = time.time()
    
    try:
        # Use existing utility functions for fast skill extraction
        from app.utils.resume_parser import extract_skills, extract_summary_and_title
        
        # Extract skills (this is very fast)
        extracted_skills = extract_skills(resume_text)
        summary, title = extract_summary_and_title(resume_text)
        
        # Quick skill gap analysis
        skill_gaps = []
        if not any('cloud' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Cloud Computing")
        if not any('python' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Python Programming")
        if not any('database' in skill.lower() or 'sql' in skill.lower() for skill in extracted_skills):
            skill_gaps.append("Database Management")
            
        # Calculate match score
        match_score = min(85, len(extracted_skills) * 10)
        
        # Generate quick advice
        career_advice = f"Based on your {len(extracted_skills)} skills, focus on {', '.join(skill_gaps[:2]) if skill_gaps else 'advanced technologies'} for career growth."
        
        # Quick certifications
        certifications = []
        if skill_gaps:
            if "Cloud Computing" in skill_gaps:
                certifications.append("AWS Certified Cloud Practitioner")
            if "Python Programming" in skill_gaps:
                certifications.append("Python Programming Certification")
            if "Database Management" in skill_gaps:
                certifications.append("SQL Database Certification")
        
        analysis_time = time.time() - start_time
        logger.info(f"Fast resume analysis completed in {analysis_time:.2f} seconds")
        
        return {
            "job_title": title or "Software Developer",
            "extracted_skills": extracted_skills[:10],
            "skill_gaps": skill_gaps,
            "match_score": match_score,
            "career_advice": career_advice,
            "certification_recommendations": certifications,
            "analysis_time": f"{analysis_time:.2f}s"
        }
        
    except Exception as e:
        logger.error(f"Error in fast resume analysis: {e}")
        return {
            "job_title": "Software Developer",
            "extracted_skills": ["Programming", "Problem Solving"],
            "skill_gaps": ["Cloud Computing", "DevOps"],
            "match_score": 65,
            "career_advice": "Consider strengthening your cloud and DevOps skills for broader job opportunities.",
            "certification_recommendations": ["AWS Certified Cloud Practitioner", "Docker Certified Associate"]
        }
