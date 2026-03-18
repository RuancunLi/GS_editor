from flask import Blueprint, request, jsonify, send_from_directory
import os
import shutil
from werkzeug.utils import secure_filename

file_handler = Blueprint('file_handler', __name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'lyric'}

def ensure_upload_dir():
    # If a file is accidentally present at the uploads path, move it aside.
    if os.path.isfile(UPLOAD_FOLDER):
        backup_path = f"{UPLOAD_FOLDER}.bak"
        if os.path.exists(backup_path):
            os.remove(backup_path)
        os.rename(UPLOAD_FOLDER, backup_path)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file):
    if not file or file.filename == '':
        raise ValueError('No selected file')
    if not allowed_file(file.filename):
        raise ValueError('File type not allowed')
    ensure_upload_dir()
    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)
    return file_path

def clean_up():
    if os.path.isdir(UPLOAD_FOLDER):
        shutil.rmtree(UPLOAD_FOLDER)
    ensure_upload_dir()

@file_handler.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and allowed_file(file.filename):
        ensure_upload_dir()
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        return jsonify({'message': 'File uploaded successfully', 'filename': filename}), 200
    return jsonify({'error': 'File type not allowed'}), 400

@file_handler.route('/uploads/<filename>', methods=['GET'])
def get_uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@file_handler.route('/cleanup', methods=['POST'])
def cleanup_files():
    try:
        clean_up()
        return jsonify({'message': 'Temporary files cleaned up'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500