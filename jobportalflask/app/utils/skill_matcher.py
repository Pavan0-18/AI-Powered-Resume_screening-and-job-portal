def skill_gap_analysis(resume_skills, job_skills):
    resume_set = set(resume_skills)
    job_set = set(job_skills)
    matched = resume_set & job_set
    missing = job_set - resume_set
    return {
        "matched": list(matched),
        "missing": list(missing),
        "match_percent": round(len(matched) / len(job_set) * 100, 2)
    }
def compute_match_score(user_skills, job_skills):
    if not job_skills:
        return 0
    matched = set(user_skills).intersection(set(job_skills))
    return round((len(matched) / len(job_skills)) * 100, 2)
def match_skills(resume_skills, job_skills):
    matched = set(resume_skills) & set(job_skills)
    missing = set(job_skills) - set(resume_skills)
    score = len(matched) / len(job_skills) * 100 if job_skills else 0
    return {
        'matched_skills': list(matched),
        'missing_skills': list(missing),
        'match_score': round(score, 2)
    }
