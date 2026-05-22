from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    is_employer = db.Column(db.Boolean, default=False)
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    skills_required = db.Column(db.Text)
    location = db.Column(db.String(100))
    experience_required = db.Column(db.String(100))
    education_required = db.Column(db.String(100))
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'))


class Applicant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    resume_text = db.Column(db.Text)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'))
    location = db.Column(db.String(100))
    experience = db.Column(db.String(100))
    education = db.Column(db.String(100))
from datetime import datetime
from flask_login import UserMixin

class JobApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    applicant_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    status = db.Column(db.String(50), default='Applied')  # Applied, Shortlisted, Rejected
    applied_on = db.Column(db.DateTime, default=datetime.utcnow)

    applicant = db.relationship('User', backref='applications')
    job = db.relationship('Job', backref='applications')
class SavedJob(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'))
from datetime import datetime

class ResumeHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    resume_text = db.Column(db.Text)
    filename = db.Column(db.String(255))

    user = db.relationship('User', backref='resume_history')