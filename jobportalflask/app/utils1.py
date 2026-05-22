import os
from werkzeug.utils import secure_filename
from flask import current_app

def save_resume(file, user_id):
    # Ensure filename is safe
    filename = secure_filename(file.filename)
    
    # Create a directory path like /static/resumes/{user_id}/
    upload_folder = os.path.join(current_app.root_path, 'uploads', 'resumes', str(user_id))
    os.makedirs(upload_folder, exist_ok=True)
    
    # Define the full path to save
    file_path = os.path.join(upload_folder, filename)
    
    # Save file
    file.save(file_path)
    
    return file_path
