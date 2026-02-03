from flask import Flask, render_template, request, redirect, url_for, flash
import os
from backend.file_handler import save_file, clean_up
from backend.galfit_processor import process_lyric_file

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key

@app.route('/')
def index():
    return render_template('model_review.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'lyric_file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    file = request.files['lyric_file']
    
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    
    if file and file.filename.endswith('.lyric'):
        file_path = save_file(file)
        model_image, parameters = process_lyric_file(file_path)
        return render_template('model_review.html', model_image=model_image, parameters=parameters)
    
    flash('Invalid file format. Please upload a .lyric file.')
    return redirect(request.url)

@app.route('/clean_up')
def clean_up_files():
    clean_up()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)