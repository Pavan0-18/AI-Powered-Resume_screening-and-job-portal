# app/utils/counsellor.py

def generate_counselling_advice(skills):
    advice = []
    if 'python' in skills and 'ml' not in skills:
        advice.append("You know Python! Consider learning Machine Learning.")
    if 'sql' not in skills:
        advice.append("SQL is essential for data jobs. Learn SQL.")
    if 'communication' not in skills:
        advice.append("Good communication skills are crucial. Improve those.")
    if not skills:
        advice.append("We couldn't detect any skills. Consider reviewing your resume.")
    return advice
def suggest_jobs(user_skills):
    # Simplified mock — replace with AI logic or DB later
    jobs = {
        'python': ['Python Developer', 'Backend Engineer'],
        'sql': ['Data Analyst', 'BI Developer'],
        'ml': ['ML Engineer', 'AI Research Assistant'],
        'communication': ['Project Manager', 'Customer Success']
    }
    suggestions = set()
    for skill in user_skills:
        if skill in jobs:
            suggestions.update(jobs[skill])
    return list(suggestions)
