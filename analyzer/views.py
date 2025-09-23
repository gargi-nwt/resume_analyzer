from django.shortcuts import render
from .forms import ResumeForm
import os
from PyPDF2 import PdfReader
from docx import Document
from .utils import extract_keywords, match_resume_with_jd, score_resume


def extract_text_from_pdf(file_path):
    text = ''
    with open(file_path, 'rb') as file:
        reader = PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() or ''
    return text


def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])


def upload_resume(request):
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save()
            file_path = resume.file.path
            ext = os.path.splitext(file_path)[1].lower()

           
            if ext == '.pdf':
                text = extract_text_from_pdf(file_path)
            elif ext == '.docx':
                text = extract_text_from_docx(file_path)
            else:
                text = "Unsupported file format."

          
            resume_skills = extract_keywords(text)

         
            jd_text = form.cleaned_data.get('job_description')

         
            match_result = None
            if jd_text:
                match_result = match_resume_with_jd(text, jd_text)

            ats_score = score_resume(text, jd_text)

            return render(request, 'analyzer/result.html', {
                'text': text,
                'resume_skills': resume_skills,
                'match_result': match_result,
                'ats_score': ats_score
            })
    else:
        form = ResumeForm()

    return render(request, 'analyzer/upload.html', {'form': form})
