import spacy
import fitz

nlp = spacy.load("en_core_web_md")

class FastyFoody:
    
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

    @staticmethod
    def extract_text_from_file(filepath):
        """Extract all text from a PDF file at `filepath`."""
        text = ""
        with fitz.open(filepath) as doc:
            for page in doc:
                text += page.get_text()
        return text

    @staticmethod
    def extract_required_skills_from_text(text, skills_list):
        """Return skills from `skills_list` that appear literally in `text`."""
        text_lower = text.lower()
        return [skill for skill in skills_list if skill.lower() in text_lower]

    @staticmethod
    def extract_skills_with_spacy(cv_text, required_skills):
        """Use spaCy vectors to extract and match skills."""
        doc = nlp(cv_text)
        tokens = [t.text.lower() for t in doc if not t.is_stop and not t.is_punct]

        cv_skills = []
        for skill in required_skills:
            words = skill.lower().split()
            if all(w in tokens for w in words):
                cv_skills.append(skill)

        missing_skills = [s for s in required_skills if s not in cv_skills]
        return cv_skills, missing_skills

    @staticmethod
    def calculate_skill_match_rate_spacy(cv_skills, required_skills, threshold=0.75):
        """Calculate fraction of required_skills that match CV skills above similarity threshold."""
        if not required_skills:
            return 0.0

        matched = 0
        for req in required_skills:
            req_doc = nlp(req)
            best_sim = 0.0
            for cv in cv_skills:
                sim = req_doc.similarity(nlp(cv))
                if sim > best_sim:
                    best_sim = sim
            if best_sim >= threshold:
                matched += 1

        return matched / len(required_skills)

    @staticmethod
    def get_feedback(score):
        """Simple feedback based on score."""
        if score >= 0.8:
            return "🟢 Your resume matches the job well!"
        elif score >= 0.5:
            return "🟡 Your resume has a moderate match with the job."
        else:
            return "🔴 Your resume doesn’t match the job well. It needs significant improvement."

    @staticmethod
    def generate_qna(cv_skills, missing_skills):
        """Generate tips and summaries for the user."""
        return {
            "how_to_improve": "Try adding or emphasizing these skills: " + ", ".join(missing_skills),
            "strongest_skills": ", ".join(cv_skills) if cv_skills else "No strong skills found.",
            "weak_areas": ", ".join(missing_skills) if missing_skills else "No major weak areas detected."
        }

    @staticmethod
    def rank_resume(cv_text, job_description):
        common_skills = [
        'Python', 'SQL', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
        'Data Visualization', 'Power BI', 'Tableau', 'Data Cleaning', 'Statistics',
        'Data Warehousing', 'Reporting', 'Business Intelligence', 'Model Evaluation', 'Deployment'
    ]

        required_skills = FastyFoody.extract_required_skills_from_text(job_description, common_skills)

        cv_skills, missing_skills = FastyFoody.extract_skills_with_spacy(cv_text, required_skills)

        score = FastyFoody.calculate_skill_match_rate_spacy(cv_skills, required_skills)

        feedback = FastyFoody.get_feedback(score)
        qna = FastyFoody.generate_qna(cv_skills, missing_skills)

        return {
            "score": round(score, 2),
            "matched_skills": cv_skills,
            "missing_skills": missing_skills,
            "feedback": feedback,
            "qna": qna
        }
    