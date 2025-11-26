# run.py
import os
import joblib
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
HTML_DIR = os.path.join('static', 'html')

app = Flask(
    __name__,
    static_folder='static',
    static_url_path='/static'
)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# اتاكد الفايل موجود 
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load your pre-trained CV ranking pipeline
with open('models/model.pkl', 'rb') as f:
    cv_pipeline = joblib.load('models/model.pkl')

def allowed_file(filename):
    ext = filename.rsplit('.', 1)[-1].lower()
    return '.' in filename and ext in ALLOWED_EXTENSIONS

# ---- Static HTML routes ----

@app.route('/')
def home():
    return send_from_directory(HTML_DIR, 'index.html')

@app.route('/signup')
def signup_page():
    return send_from_directory(HTML_DIR, 'signup.html')

@app.route('/login')
def login_page():
    return send_from_directory(HTML_DIR, 'login.html')

@app.route('/chatbot')
def chatbot_page():
    return send_from_directory(HTML_DIR, 'chatbot.html')

# ---- API Endpoints ----

@app.route('/api/rank', methods=['POST'])
def api_rank():
    # Read selected job
    job = request.form.get('job')
    if not job:
        return jsonify({'error': 'Job not selected'}), 400

    if 'cvs' not in request.files:
        return jsonify({'error': 'No files part'}), 400

    files = request.files.getlist('cvs')
    texts = []
    filenames = []

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            filenames.append(filename)
            # Extract text (extend for PDF/DOCX as needed)
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                texts.append(f.read())

    # Prepend job to each CV text
    inputs = [f"{job} {txt}" for txt in texts]

    # Get scores from your pipeline
    scores = cv_pipeline.predict_proba(inputs)[:, 1]
    ranked = sorted(
        [{'filename': fn, 'score': float(sc)} for fn, sc in zip(filenames, scores)],
        key=lambda x: x['score'],
        reverse=True
    )

    return jsonify({'ranked': ranked})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json() or {}
    message = data.get('message', '')
    job = data.get('job', '')

    # Combine job + message for your model
    model_input = f"{job} {message}".strip()
    # Example: use the same pipeline to predict or reply
    # Here we just echo back
    reply = f"Model received for job '{job}': {message}"

    return jsonify({'reply': reply})

if __name__ == '__main__':
    app.run(debug=True)
