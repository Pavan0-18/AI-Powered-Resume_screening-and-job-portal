import re

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except Exception:
    TfidfVectorizer = None
    cosine_similarity = None

def match_resume_to_job(resume_text, job_description):
    if TfidfVectorizer and cosine_similarity:
        vectorizer = TfidfVectorizer()
        vectors = vectorizer.fit_transform([resume_text, job_description])
        score = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        return round(score * 100, 2)

    # Fallback: simple Jaccard similarity over word sets
    resume_tokens = set(re.findall(r"[a-zA-Z0-9]+", resume_text.lower()))
    job_tokens = set(re.findall(r"[a-zA-Z0-9]+", job_description.lower()))
    if not resume_tokens or not job_tokens:
        return 0.0
    score = len(resume_tokens & job_tokens) / len(resume_tokens | job_tokens)
    return round(score * 100, 2)
