# app/utils/counsellor.py

import re
from app.models import Job

def _tokenize_skills(text):
    if not text:
        return []
    raw = re.split(r"[,;/|]+", text.lower())
    return [item.strip() for item in raw if item.strip()]

def _collect_job_skills():
    skills = []
    for job in Job.query.all():
        skills.extend(_tokenize_skills(job.skills_required))
    return sorted(set(skills))

def generate_counselling_advice(skills):
    advice = []
    if not skills:
        return ["We couldn't detect clear skills. Consider adding a skills section and measurable achievements."]

    job_skills = _collect_job_skills()
    if job_skills:
        missing = [skill for skill in job_skills if skill not in {s.lower() for s in skills}]
        if missing:
            advice.append("Consider learning a few in-demand skills from current postings to boost match scores.")
    advice.append("Tailor your resume to each role by mirroring the job description's keywords and outcomes.")
    return advice

def suggest_jobs(user_skills):
    user_set = {skill.lower() for skill in user_skills or []}
    if not user_set:
        return []

    suggestions = []
    for job in Job.query.all():
        job_skills = set(_tokenize_skills(job.skills_required))
        if job_skills and user_set.intersection(job_skills):
            suggestions.append(job.title)
    return sorted(set(suggestions))
