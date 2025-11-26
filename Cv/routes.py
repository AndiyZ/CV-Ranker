from flask import Blueprint, render_template, request, jsonify
import pickle

bp = Blueprint('main', __name__)

# 1. نقطة النهاية للصفحة الرئيسية
@bp.route('/')
def home():
    return render_template('index.html')

# 2. نقطة استقبال CV للتقييم
@bp.route('/api/rank', methods=['POST'])
def rank_cv():
    # بنستقبل ملف نصي (CV)
    text = request.form.get('cv_text')
    # ن载 الموديل
    with open('../models/cv_ranker_model.pkl', 'rb') as f:
        full_model = pickle.load(f)
    vectorizer = full_model['vectorizer']
    model = full_model['classifier']

    X = vectorizer.transform([text])
    score = model.predict_proba(X)[0][1]  # افتراضياً بنحسب احتمالية الفئة الإيجابية
    return jsonify({'score': float(score)})

# 3. … بعدين ممكن نقاط تانية زي رفع ملف PDF ومعالجته
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    message = data.get('message', '')

    # رد وهمي مؤقت
    reply = "أنا بوت بسيط، قلت: " + message

    return jsonify({'reply': reply})
