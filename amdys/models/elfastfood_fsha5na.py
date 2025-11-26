import spacy
import numpy as np
import fitz
import docx
from sklearn.feature_extraction.text import TfidfVectorizer


class fastfood:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
    

    def extract_text_from_pdf(self, pdf_path):
        text = ""
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
        return text

    def extract_text_from_file(self, filepath):
        ext = filepath.rsplit('.', 1)[-1].lower()
        if ext == 'pdf':
            text = ""
            with fitz.open(filepath) as doc:
                for page in doc:
                    text += page.get_text()
            return text
        elif ext == 'docx':
            doc = docx.Document(filepath)
            return "\n".join([para.text for para in doc.paragraphs])
        elif ext == 'txt':
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        else:
            return ""

    def extract_skills(self, cv_text, job_description):
        required_skills = ['Python', 'SQL', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
                        'Data Visualization', 'Power BI', 'Tableau', 'Data Cleaning', 'Statistics']
        cv_skills = [skill for skill in required_skills if skill.lower() in cv_text.lower()]
        missing_skills = [skill for skill in required_skills if skill.lower() not in cv_text.lower()]
        return cv_skills, missing_skills, required_skills

    def compute_tfidf_score(self, cv_text, job_description):
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform([cv_text, job_description])
        tfidf_score = np.dot(tfidf_matrix[0].toarray(), tfidf_matrix[1].toarray().T)
        return tfidf_score[0][0]

    def calculate_skill_match_rate(self, cv_skills, required_skills):
        matched_skills = set(cv_skills) & set(required_skills)
        return len(matched_skills) / len(required_skills) if required_skills else 0

    def get_feedback(self, final_score):
        if final_score >= 0.8:
            return "🟢 Your resume matches the job well!"
        elif final_score >= 0.5:
            return "🟡 Your resume has a moderate match with the job."
        else:
            return "🔴 Your resume doesn't match the job well. It needs significant improvement."

    def generate_qna(self, cv_skills, missing_skills):
        how_to_improve = "Try adding or emphasizing these skills: " + ", ".join(missing_skills)
        strongest_skills = ", ".join(cv_skills) if cv_skills else "No strong skills found."
        weak_areas = ", ".join(missing_skills) if missing_skills else "No major weak areas detected."
        return {
            "how_to_improve": how_to_improve,
            "strongest_skills": strongest_skills,
            "weak_areas": weak_areas
        }

    def rank_resume(self, cv_text, job_description):
        cv_skills, missing_skills, required_skills = self.extract_skills(cv_text, job_description)
        tfidf_score = self.compute_tfidf_score(cv_text, job_description)
        skill_match_rate = self.calculate_skill_match_rate(cv_skills, required_skills)
        final_score = (tfidf_score + skill_match_rate) / 2
        final_score = max(0.0, min(1.0, final_score))
        feedback = self.get_feedback(final_score)
        qna = self.generate_qna(cv_skills, missing_skills)
        return {
            "tfidf_score": tfidf_score,
            "skill_match_rate": skill_match_rate,
            "matched_skills": cv_skills,
            "missing_skills": missing_skills,
            "final_score": final_score,
            "feedback": feedback,
            "qna": qna  
        }


