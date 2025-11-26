import os
import secrets
import joblib
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models.elfastfood_motna import FastyFoody
from static.forms import RegisterForm, LoginForm
from static import db
from static.models import User



# Flask app initialization
app = Flask(
    __name__,
    static_folder='static',
    static_url_path='/static',
    template_folder='static/html'
)


# Configuration
app.config['SECRET_KEY'] = secrets.token_hex(16)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['WTF_CSRF_ENABLED'] = False
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'cv_ranker.db')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login_page'

# Constants
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'txt'}
HTML_DIR = os.path.join('static', 'html')
FF = FastyFoody()

# Job descriptions
Data_Analyst = """
We are hiring a Business Intelligence Analyst who can work with large datasets using SQL, Python, and BI tools like Power BI or Tableau.
The ideal candidate should have experience in data cleaning, data visualization, and creating actionable reports.
Understanding of data warehousing and statistical analysis is required.
"""

Data_Scientist = """
We are looking for an entry-level Data Analyst who is proficient in Python and SQL, and has a solid understanding of data cleaning and data visualization.
Familiarity with tools like Power BI or Tableau is a plus.
The candidate should also have knowledge of statistics and be able to generate insights from raw data.
"""

Machine_Learning_Engineer = """
We are seeking a Machine Learning Engineer with strong experience in Python, Machine Learning, and Deep Learning.
Hands-on experience with TensorFlow and PyTorch is essential.
Familiarity with data preprocessing, model evaluation, and deployment is required.
Experience with SQL and data visualization tools is a plus.
"""

JOB_DESCRIPTIONS = {
    "Data Analyst": Data_Analyst,
    "Data Scientist": Data_Scientist,
    "Machine Learning Engineer": Machine_Learning_Engineer
}

# Create upload folder
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# User loader callback
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    form = LoginForm(request.form)

    if request.method == 'POST':
        print('✅ POST Request Received!')
        print(request.form)

        if form.validate():
            print('✅ Form validated successfully')
            user = User.query.filter_by(email_address=form.email_address.data).first()
            print('🔍 User:', user)

            if not user:
                print('❌ Email not found')
                return render_template('login.html', form=form)

            if not user.check_password(form.password.data):
                print('❌ Incorrect password')
                return render_template('login.html', form=form)

            login_user(user)
            print(f'✅ Login successful for user: {user.username}')
            return redirect(url_for('index'))
        else:
            print('❌ Form validation failed')
            print(form.errors)

    return render_template('login.html', form=form)


@app.route('/upload', methods=['POST'])
def upload_resume():
    # handle the file upload
    file = request.files['resume']
    # do something with the file, e.g., save it
    file.save(f"./uploads/{file.filename}")
    return redirect(url_for('index'))  # or any other page

@app.route('/send_message', methods=['POST'])
def send_message():
    
    msg = request.form.get('message')
    
    flash('Your message was sent!', 'success')
    return redirect(url_for('index'))


@app.route('/signup', methods=['GET','POST'])
def register_page():
    
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    form = RegisterForm(request.form)
    
    if request.method=='POST' and form.validate():
        
        existing = User.query.filter_by(email_address=form.email_address.data).first()
        if existing:
            flash('الإيميل ده مسجّل بالفعل! جرب ايميل تاني أو ادخل على صفحة الدخول.', 'danger')
            return render_template('static/html', 'signup.html')

        
        new_user = User(
            username      = form.username.data,
            email_address = form.email_address.data,
            password_hash = generate_password_hash(form.password1.data)
        )
        db.session.add(new_user)
        db.session.commit()

        
        flash('تم إنشاء حسابك بنجاح! ياريت تسجل دخول دلوقتي.', 'success')
        return redirect(url_for('login_page'))

    
    return render_template('static/html', 'signup.html')

@app.route('/logout')
# @login_required
def logout():
    logout_user()
    flash('You have been logged out.', category='info')
    return redirect(url_for('index'))

@app.route('/chatbot')
# @login_required
def chatbot_page():
    return render_template('chatbot.html')

# API Endpoints----------------------------------
@app.route('/api/rank', methods=['POST'])
# @login_required
def api_rank():
    
    job = request.form.get('job')
    if not job:
        return jsonify({'error': 'Job not selected'}), 400

    
    job_description = JOB_DESCRIPTIONS.get(job)
    if not job_description:
        return jsonify({'error': 'Invalid job selection'}), 400

    if 'cvs' not in request.files:
        return jsonify({'error': 'No files part'}), 400
    files = request.files.getlist('cvs')
    if not files:
        return jsonify({'error': 'No files selected'}), 400

    results = []
    saved_paths = []

    try:
        for file in files:

            if not (file and allowed_file(file.filename)):
                return jsonify({'error': f'Invalid file type: {file.filename}'}), 400

            # tempo Storing data  and put it in the list
            filename = secure_filename(file.filename)
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
            saved_paths.append(path)

            
            text = FF.extract_text_from_file(path)

            
            rank_data = FF.rank_resume(text, job_description)
            rank_data['filename'] = filename
            results.append(rank_data)

        
        return jsonify({'results': results})

    finally:
        # Clean up: remove the saved files
        for p in saved_paths:
            if os.path.exists(p):
                os.remove(p)

@app.route('/api/chat', methods=['POST'])
# @login_required
def api_chat():
    try:
        data = request.get_json() or {}
        message = data.get('message')  
        job = data.get('job')          

        if not message or not job:
            return jsonify({'error': 'Missing required fields'}), 400

        
        job_descriptions = {
            "Data Analyst": """
                We are hiring a Business Intelligence Analyst who can work with large datasets using SQL, Python, and BI tools like Power BI or Tableau.
                The ideal candidate should have experience in data cleaning, data visualization, and creating actionable reports.
                Understanding of data warehousing and statistical analysis is required.
            """,
            "Data Scientist": """
                We are looking for an entry-level Data Analyst who is proficient in Python and SQL, and has a solid understanding of data cleaning and data visualization.
                Familiarity with tools like Power BI or Tableau is a plus.
                The candidate should also have knowledge of statistics and be able to generate insights from raw data.
            """,
            "Machine Learning Engineer": """
                We are seeking a Machine Learning Engineer with strong experience in Python, Machine Learning, and Deep Learning.
                Hands-on experience with TensorFlow and PyTorch is essential.
                Familiarity with data preprocessing, model evaluation, and deployment is required.
                Experience with SQL and data visualization tools is a plus.
            """
        }

        job_desc = job_descriptions.get(job)
        if not job_desc:
            return jsonify({'error': 'Job description not found'}), 400

        
        result = FastyFoody.rank_resume(message, job_desc)

        return jsonify({
            'score': result['score'],
            'matched_skills': result['matched_skills'],
            'missing_skills': result['missing_skills'],
            'feedback': result['feedback'],
            'qna': result['qna']
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def contact():
    # Handle the form submission here
    name = request.form.get('name')
    message = request.form.get('message')
    # Do something with the data (store, email, etc.)
    return redirect(url_for('index'))  # or render_template(...)

# Error handlers
@app.errorhandler(404)
def not_found_error(error):
    return send_from_directory('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return send_from_directory('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=False)