from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Job, Applicant
from app.utils.matching import match_resume_to_job
from app import db

employer_bp = Blueprint('employer', __name__, url_prefix='/employer')

@employer_bp.route('/dashboard')
@login_required
def employer_dashboard():
    jobs = Job.query.filter_by(employer_id=current_user.id).all()
    return render_template('employer/dashboard.html', jobs=jobs)

@employer_bp.route('/post_job', methods=['GET', 'POST'])
@login_required
def post_job():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        skills_required = request.form['skills']
        location = request.form['location']
        experience_required = request.form['experience']
        education_required = request.form['education']

        job = Job(
            title=title,
            description=description,
            skills_required=skills_required,
            location=location,
            experience_required=experience_required,
            education_required=education_required,
            employer_id=current_user.id
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('post_job.html')


@employer_bp.route('/job/<int:job_id>/applicants')
@login_required
def view_applicants(job_id):
    job = Job.query.get_or_404(job_id)
    applicants = Applicant.query.filter_by(job_id=job_id).all()

    for applicant in applicants:
        applicant.match_score = match_resume_to_job(applicant.resume_text, job.description)

    sorted_applicants = sorted(applicants, key=lambda a: a.match_score, reverse=True)
    return render_template('employer/applicants.html', job=job, applicants=sorted_applicants)
