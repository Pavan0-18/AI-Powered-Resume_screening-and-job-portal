import pdfplumber
import re

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None
SKILLS_DB = {"python", "sql", "java", "c++", "machine learning", "excel", "html", "css", "flask", "django"}

def extract_text_from_pdf(file_path):
    with pdfplumber.open(file_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def extract_skills(text):
    text_lower = text.lower()

    if nlp:
        doc = nlp(text_lower)
        return list({token.text for token in doc if token.text in SKILLS_DB})

    # Fallback: simple substring match for known skills
    return [skill for skill in SKILLS_DB if skill in text_lower]

def extract_summary_and_title(text):
    # Simple heuristics or ML model later
    lines = text.split('\n')
    summary = " ".join(lines[:5]) if len(lines) > 5 else " ".join(lines)
    
    # Fake prediction logic (replace with ML later)
    title_keywords = ['developer', 'engineer', 'analyst', 'manager']
    predicted_title = "Software Developer"  # Default
    for line in lines:
        for title in title_keywords:
            if title.lower() in line.lower():
                predicted_title = title.title()
                break
    return summary, predicted_title
