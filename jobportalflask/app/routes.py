import os
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, send_from_directory, abort, current_app
from flask_login import login_required, current_user
from app.utils.resume_parser import extract_text_from_pdf
from app.utils.counsellor import generate_counselling_advice, suggest_jobs
from app.models import Job, SavedJob, ResumeHistory, JobApplication
from app import db
from app.chatbot_engine import analyze_resume_for_career_advice, fast_resume_analysis, get_chatbot_response
from sqlalchemy import or_
main = Blueprint('main', __name__)
from app.utils1 import save_resume

@main.route('/all_applicants')
@login_required
def all_applicants():
    if not current_user.is_employer:
        flash('Access denied.')
        return redirect(url_for('main.dashboard'))
    jobs = Job.query.filter_by(employer_id=current_user.id).all()
    all_applicants = []
    for job in jobs:
        for app in job.applications:
            all_applicants.append({'job': job, 'application': app})
    return render_template('all_applicants.html', all_applicants=all_applicants)

@main.route('/')
def home():
    return render_template('home.html')

@main.route('/home')
def home_alias():
    return render_template('home.html')

@main.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_employer:
        return render_template('dashboard.html')
    else:
        resume_history = ResumeHistory.query.filter_by(user_id=current_user.id).order_by(ResumeHistory.uploaded_at.desc()).all()
        return render_template('dashboard.html', resume_history=resume_history)

@main.route('/upload_resume', methods=['POST'])
@login_required
def upload_resume():
    file = request.files['resume']
    if not file or file.filename == '':
        flash('No selected file', 'danger')
        return redirect(url_for('main.dashboard'))

    try:
        # Step 1: Save file (fast)
        file_path = save_resume(file, current_user.id)
        
        # Step 2: Extract text (fast)
        resume_text = extract_text_from_pdf(file_path)

        # Store resume upload history
        history_entry = ResumeHistory(
            user_id=current_user.id,
            resume_text=resume_text,
            filename=file.filename
        )
        db.session.add(history_entry)
        db.session.commit()
        
        # Step 3: Choose analysis method based on preference
        use_ai_analysis = request.form.get('use_ai', 'false').lower() == 'true'
        
        if use_ai_analysis:
            # Use AI analysis (slower but more detailed)
            ai_data = analyze_resume_for_career_advice(resume_text)
            print("AI Analysis Response:", ai_data)
        else:
            # Use fast analysis (immediate response)
            ai_data = fast_resume_analysis(resume_text)
            print("Fast Analysis Response:", ai_data)

        if 'error' in ai_data:
            flash('AI service failed. Using fast analysis instead.', 'warning')
            ai_data = fast_resume_analysis(resume_text)
            if 'error' in ai_data:
                flash('Resume analysis failed. Please try again.', 'danger')
                return redirect(url_for('main.dashboard'))

        # Use the utility functions for extra advice and job suggestions
        personal_advice = generate_counselling_advice(ai_data['extracted_skills'])
        suggested_jobs = suggest_jobs(ai_data['extracted_skills'])

        return render_template(
            'analysis_results.html',
            resume_text=resume_text,
            extracted_skills=ai_data['extracted_skills'],
            skill_gaps=ai_data['skill_gaps'],
            match_score=int(ai_data['match_score']),
            job_title=ai_data['job_title'],
            analysis_time=ai_data.get('analysis_time', ''),
            ai_advice=f"""
                <ul>
                    <li><strong>Career Advice:</strong> {ai_data['career_advice']}</li>
                    <li><strong>Certifications:</strong> {', '.join(ai_data['certification_recommendations'])}</li>
                </ul>
            """,
            personal_advice=personal_advice,
            suggested_jobs=suggested_jobs
        )
        
    except Exception as e:
        flash(f'Error processing resume: {str(e)}', 'danger')
        return redirect(url_for('main.dashboard'))


@main.route('/apply/<int:job_id>', methods=['POST'])
@login_required
def apply_job(job_id):
    job = Job.query.get_or_404(job_id)
    existing = JobApplication.query.filter_by(applicant_id=current_user.id, job_id=job_id).first()
    if existing:
        flash('You already applied for this job.')
    else:
        application = JobApplication(applicant_id=current_user.id, job_id=job_id)
        db.session.add(application)
        db.session.commit()
        flash('Application submitted successfully.')
    return redirect(url_for('main.dashboard'))

@main.route('/my_applications')
@login_required
def my_applications():
    applications = JobApplication.query.filter_by(applicant_id=current_user.id).all()
    return render_template('my_applications.html', applications=applications)

@main.route('/job_applicants/<int:job_id>')
@login_required
def view_applicants(job_id):
    job = Job.query.get_or_404(job_id)
    if job.employer_id != current_user.id:
        flash("Access denied.")
        return redirect(url_for('main.dashboard'))
    applicants = job.applications
    return render_template('employer/applicants.html', job=job, applicants=applicants)

@main.route('/update_status/<int:app_id>', methods=['POST'])
@login_required
def update_status(app_id):
    app = JobApplication.query.get_or_404(app_id)
    status = request.form.get('status')
    app.status = status
    db.session.commit()
    flash('Status updated.')
    return redirect(url_for('main.view_applicants', job_id=app.job_id))
@main.route('/save_job/<int:job_id>')
@login_required
def save_job(job_id):
    existing = SavedJob.query.filter_by(user_id=current_user.id, job_id=job_id).first()
    if not existing:
        db.session.add(SavedJob(user_id=current_user.id, job_id=job_id))
        db.session.commit()
    flash("Job saved.")
    return redirect(url_for('main.dashboard'))

@main.route('/saved_jobs')
@login_required
def saved_jobs():
    jobs = SavedJob.query.filter_by(user_id=current_user.id).all()
    return render_template('saved_jobs.html', jobs=jobs)
main_bp = main
@main.route('/resume_history')
@login_required
def resume_history():
    history = ResumeHistory.query.filter_by(user_id=current_user.id).order_by(ResumeHistory.uploaded_at.desc()).all()
    return render_template('resume_history.html', history=history)
# routes.py (in main_bp)
@main_bp.route('/jobs')
@login_required
def list_jobs():
    q = request.args.get('q', '').strip()
    location = request.args.get('location', '').strip()
    skill = request.args.get('skill', '').strip()

    query = Job.query
    if q:
        query = query.filter(or_(Job.title.ilike(f"%{q}%"), Job.description.ilike(f"%{q}%")))
    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))
    if skill:
        query = query.filter(Job.skills_required.ilike(f"%{skill}%"))

    jobs = query.order_by(Job.id.desc()).all()
    return render_template('jobs.html', jobs=jobs)

@main.route('/chatbot', methods=['GET', 'POST'])
@login_required
def chatbot_view():
    """Handle both GET (display chat interface) and POST (process form submission)"""
    response = None
    if request.method == 'POST':
        user_input = request.form.get('message', '')
        response = get_chatbot_response(user_input)
    return render_template('chatbot.html', response=response)

@main.route('/chatbot/api', methods=['POST'])
@login_required
def chatbot_api():
    """API endpoint for AJAX requests from the chat interface"""
    data = request.get_json()
    user_input = data.get("message", "")
    
    if not user_input:
        return jsonify({"response": "Please type a message."})
    
    response = get_chatbot_response(user_input)
    return jsonify({"response": response})

@main.route('/profile')
@login_required
def profile():
    user = current_user
    if user.is_employer:
        jobs = Job.query.filter_by(employer_id=user.id).all()
        return render_template('profile.html', user=user, jobs=jobs)
    else:
        resumes = ResumeHistory.query.filter_by(user_id=user.id).order_by(ResumeHistory.uploaded_at.desc()).all()
        applications = JobApplication.query.filter_by(applicant_id=user.id).all()
        return render_template('profile.html', user=user, resumes=resumes, applications=applications)

@main.route('/resume/<int:resume_id>')
@login_required
def download_resume(resume_id):
    resume = ResumeHistory.query.get_or_404(resume_id)
    if resume.user_id != current_user.id:
        abort(403)

    directory = os.path.join(current_app.root_path, 'uploads', 'resumes', str(current_user.id))
    return send_from_directory(directory, resume.filename, as_attachment=True)

