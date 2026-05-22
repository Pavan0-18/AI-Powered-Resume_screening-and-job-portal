def calculate_match_score(resume_skills, job_description):
    job_keywords = set(job_description.lower().split())
    common_skills = set(resume_skills).intersection(job_keywords)
    score = len(common_skills) / len(job_keywords) * 100
    return round(score, 2), list(common_skills)
