from flask import Flask, request, jsonify
import os
import galfits.images as IM
import galfits.galaxy as gala
from galfits import gsutils
import numpy as np
import matplotlib.pyplot as plt
from astropy.stats import sigma_clipped_stats

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def process_lyric_file(file_path):
    Myfitter, targ, fs = gsutils.read_config_file(file_path, os.path.dirname(file_path))
    pltwave, Sedcomp, Sedlabel, z0 = Myfitter.cal_model_image()
    return Myfitter

def generate_model_image(Myfitter):
    nimage = Myfitter.GSdata.Nimages
    images = []
    for i in range(nimage):
        im = Myfitter.GSdata.get_image(Myfitter.GSdata.image_index[i])
        sky_mean, sky_median, sky_std = sigma_clipped_stats(im.cut_image, sigma=3.0, maxiters=5)
        immin = 5 * sky_std
        immax = np.nanmax(im.cut_image)
        frac = 0.4
        norm_image = gsutils.normimg(im.cut_image, immin, immax, sky=sky_median, frac=frac)
        images.append(norm_image)
    return images

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'})
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'})
    if file and file.filename.endswith('.lyric'):
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        Myfitter = process_lyric_file(file_path)
        model_images = generate_model_image(Myfitter)
        return jsonify({'status': 'success', 'images': model_images})
    return jsonify({'error': 'Invalid file type'})

@app.route('/modify_parameters', methods=['POST'])
def modify_parameters():
    # Logic to modify parameters based on user input
    # This will involve updating Myfitter.pardict and recalculating the model image
    pass

if __name__ == '__main__':
    app.run(debug=True)