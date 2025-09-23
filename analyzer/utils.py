import re

COMMON_SKILLS = {
    "python", "django", "flask", "java", "c++", "c", "javascript",
    "react", "angular", "node.js", "express.js",
    "html", "css", "bootstrap",
    "sql", "mysql", "postgresql", "mongodb", "redis",
    "aws", "azure", "docker", "kubernetes",
    "spring boot", "spring cloud", "microservices",
    "machine learning", "data analysis", "devops",
    "git", "github", "intellij", "vs code",
    "prometheus", "grafana", "opentelemetry", "jaeger"
}

def clean_text(text: str) -> str:
    
    text = text.lower()
    text = re.sub(r'[\n\r\t]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    text = text.replace("springboot", "spring boot")
    text = text.replace("expressjs", "express.js")
    text = text.replace("nodejs", "node.js")
    text = text.replace("vscode", "vs code")
    return text

def extract_keywords(text):
   
    text = clean_text(text)
    found_skills = set()
    for skill in COMMON_SKILLS:
        if skill in text:
            found_skills.add(skill)
    return found_skills

def match_resume_with_jd(resume_text, jd_text):
   
    resume_skills = extract_keywords(resume_text)
    jd_skills = extract_keywords(jd_text)

    matched = resume_skills & jd_skills
    missing = jd_skills - resume_skills
    match_percent = round((len(matched) / len(jd_skills)) * 100, 2) if jd_skills else 0

    return {
        "matched_skills": list(matched),
        "missing_skills": list(missing),
        "match_percent": match_percent
    }

def score_resume(resume_text, jd_text=None):
    
    resume_skills = extract_keywords(resume_text)

   
    jd_score = 0
    match_result = None
    if jd_text:
        match_result = match_resume_with_jd(resume_text, jd_text)
        jd_score = match_result["match_percent"] * 0.5  # scale to 50

    skill_count = len(resume_skills)
    skill_score = min(skill_count, 15) / 15 * 30


    completeness_sections = ["education", "experience", "projects", "certifications", "skills", "summary"]
    text_lower = resume_text.lower()
    completeness_score = sum(1 for section in completeness_sections if section in text_lower)
    completeness_score = (completeness_score / len(completeness_sections)) * 20

    total_score = round(jd_score + skill_score + completeness_score, 2)

    return {
        "total_score": total_score,
        "jd_score": round(jd_score, 2),
        "skill_score": round(skill_score, 2),
        "completeness_score": round(completeness_score, 2),
        "match_result": match_result
    }
