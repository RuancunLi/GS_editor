from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
import uuid
from flask import send_file

# Prevent macOS GUI backend crashes in request threads.
os.environ.setdefault('MPLBACKEND', 'Agg')

from backend.file_handler import clean_up
from backend.galfit_processor import (
    load_fitter_from_lyric,
    build_editor_payload,
    apply_parameter_updates,
)

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key
_SESSION_CACHE: dict[str, dict] = {}


def _is_allowed_path(path: str) -> bool:
    abs_path = os.path.abspath(path)
    allowed_roots = ['/Users/liruancun/', '/home/liruancun/']
    return any(abs_path.startswith(root) for root in allowed_roots)

@app.route('/')
def index():
    return render_template('model_review.html')


@app.route('/favicon.ico')
def favicon():
    return ('', 204)

@app.route('/upload', methods=['POST'])
def upload_file():
    payload = request.get_json(silent=True) or {}
    lyric_path = str(payload.get('lyric_path', '')).strip()

    if not lyric_path:
        return jsonify({'success': False, 'message': 'Missing lyric_path.'}), 400

    if not os.path.isabs(lyric_path):
        return jsonify({'success': False, 'message': 'Please provide an absolute .lyric path.'}), 400

    if not lyric_path.endswith('.lyric'):
        return jsonify({'success': False, 'message': 'Invalid file format. Please provide a .lyric path.'}), 400

    if not _is_allowed_path(lyric_path):
        return jsonify({'success': False, 'message': 'Access denied: path must be in allowed directories.'}), 403

    if not os.path.isfile(lyric_path):
        return jsonify({'success': False, 'message': f'File not found: {lyric_path}'}), 400

    try:
        Myfitter, targ, workplace = load_fitter_from_lyric(lyric_path)
        payload = build_editor_payload(Myfitter, workplace, targ)

        session_id = str(uuid.uuid4())
        _SESSION_CACHE[session_id] = {
            'Myfitter': Myfitter,
            'targ': targ,
            'workplace': workplace,
            'lyric_path': lyric_path,
            'image_path': payload['image_path'],
            'sed_image_path': payload['sed_image_path'],
            'has_sed_image': payload['has_sed_image'],
        }

        return jsonify({
            'success': True,
            'session_id': session_id,
            'preview_url': f"/preview_image/{session_id}",
            'parameters_tree': payload['parameters_tree'],
            'nimage': payload['nimage'],
            'has_sed_image': payload['has_sed_image'],
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/update_parameters', methods=['POST'])
def update_parameters():
    payload = request.get_json(silent=True) or {}
    session_id = str(payload.get('session_id', '')).strip()
    updates = payload.get('updates', {})

    if not session_id:
        return jsonify({'success': False, 'message': 'Missing session_id.'}), 400
    if session_id not in _SESSION_CACHE:
        return jsonify({'success': False, 'message': 'Session not found or expired.'}), 404
    if not isinstance(updates, dict):
        return jsonify({'success': False, 'message': 'updates must be a key-value object.'}), 400

    try:
        ctx = _SESSION_CACHE[session_id]
        apply_parameter_updates(ctx['Myfitter'], updates)
        refreshed = build_editor_payload(ctx['Myfitter'], ctx['workplace'], ctx['targ'])
        ctx['image_path'] = refreshed['image_path']
        ctx['sed_image_path'] = refreshed['sed_image_path']
        ctx['has_sed_image'] = refreshed['has_sed_image']

        return jsonify({
            'success': True,
            'session_id': session_id,
            'preview_url': f"/preview_image/{session_id}",
            'parameters_tree': refreshed['parameters_tree'],
            'nimage': refreshed['nimage'],
            'has_sed_image': refreshed['has_sed_image'],
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/preview_image/<session_id>', methods=['GET'])
def preview_image(session_id):
    ctx = _SESSION_CACHE.get(session_id)
    if ctx is None:
        return jsonify({'success': False, 'message': 'Session not found or expired.'}), 404

    kind = str(request.args.get('kind', 'fit')).strip().lower()
    if kind == 'sed':
        image_path = str(ctx.get('sed_image_path', ''))
    else:
        image_path = str(ctx.get('image_path', ''))
    if not image_path:
        return jsonify({'success': False, 'message': 'No preview image available.'}), 404

    image_path = os.path.abspath(image_path)
    if not _is_allowed_path(image_path):
        return jsonify({'success': False, 'message': 'Access denied.'}), 403
    if not os.path.isfile(image_path):
        return jsonify({'success': False, 'message': f'Preview file not found: {image_path}'}), 404
    return send_file(image_path, mimetype='image/png')

@app.route('/clean_up')
def clean_up_files():
    clean_up()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)