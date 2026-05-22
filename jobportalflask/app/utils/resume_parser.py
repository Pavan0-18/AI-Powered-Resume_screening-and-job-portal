import pdfplumber
import re

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
except Exception:
    nlp = None

def extract_text_from_pdf(file_path):
    with pdfplumber.open(file_path) as pdf:
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def extract_skills(text):
    text_lower = (text or "").lower()
    if not text_lower.strip():
        return []

    if nlp:
        doc = nlp(text_lower)
        return sorted({token.lemma_ for token in doc if token.is_alpha and not token.is_stop})

    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", text_lower)
    return sorted(set(tokens))

def extract_summary_and_title(text):
    lines = [line.strip() for line in (text or "").split('\n') if line.strip()]
    summary = " ".join(lines[:5]) if lines else ""

    predicted_title = lines[0] if lines else ""
    return summary, predicted_title
