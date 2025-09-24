from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ResumeForm
from .models import Resume, ResumeAnalysis, ResumeRecommendations, TrendAnalysis
from .ai_services import ResumeAIService
from .scoring_models import AdvancedResumeScorer
from .trend_analysis import TrendAnalyzer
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
            try:
                resume = form.save()
                file_path = resume.file.path
                ext = os.path.splitext(file_path)[1].lower()

                # Extract text from file
                if ext == '.pdf':
                    text = extract_text_from_pdf(file_path)
                elif ext == '.docx':
                    text = extract_text_from_docx(file_path)
                else:
                    messages.error(request, "Unsupported file format. Please upload PDF or DOCX files.")
                    return render(request, 'analyzer/upload.html', {'form': form})

                # Save extracted text to resume
                resume.extracted_text = text
                resume.save()

                # Initialize AI services
                ai_service = ResumeAIService()
                scorer = AdvancedResumeScorer()
                trend_analyzer = TrendAnalyzer()

                # Get job description
                jd_text = form.cleaned_data.get('job_description', '')

                # Perform AI analysis
                analysis_result = perform_ai_analysis(resume, text, jd_text, ai_service, scorer, trend_analyzer)

                return render(request, 'analyzer/result.html', analysis_result)
                
            except Exception as e:
                messages.error(request, f"Error processing resume: {str(e)}")
                return render(request, 'analyzer/upload.html', {'form': form})
    else:
        form = ResumeForm()

    return render(request, 'analyzer/upload.html', {'form': form})


def perform_ai_analysis(resume, text, jd_text, ai_service, scorer, trend_analyzer):
    """Perform comprehensive AI analysis on the resume"""
    
    # Advanced scoring
    scoring_result = scorer.calculate_comprehensive_score(text, jd_text, resume.industry)
    
    # Smart recommendations
    recommendations = ai_service.generate_smart_recommendations(text, jd_text)
    
    # Trend analysis
    trend_result = trend_analyzer.analyze_resume_trends(text, resume.industry)
    
    # Advanced skills extraction
    advanced_skills = ai_service.extract_skills_advanced(text)
    
    # Quality metrics
    quality_metrics = ai_service.analyze_resume_quality(text)
    
    # Save analysis to database
    save_analysis_to_db(resume, scoring_result, recommendations, trend_result, advanced_skills, quality_metrics)
    
    # Legacy compatibility (for existing templates)
    legacy_skills = set()
    for skill_list in advanced_skills.values():
        legacy_skills.update(skill_list)
    
    legacy_match_result = None
    if jd_text:
        legacy_match_result = match_resume_with_jd(text, jd_text)
    
    legacy_ats_score = score_resume(text, jd_text)
    
    return {
        'text': text,
        'resume_skills': legacy_skills,
        'match_result': legacy_match_result,
        'ats_score': legacy_ats_score,
        
        # New AI features
        'advanced_scoring': scoring_result,
        'smart_recommendations': recommendations,
        'trend_analysis': trend_result,
        'advanced_skills': advanced_skills,
        'quality_metrics': quality_metrics,
        'resume': resume
    }


def save_analysis_to_db(resume, scoring_result, recommendations, trend_result, advanced_skills, quality_metrics):
    """Save AI analysis results to database"""
    
    # Save ResumeAnalysis
    analysis, created = ResumeAnalysis.objects.get_or_create(
        resume=resume,
        defaults={
            'total_score': scoring_result['total_score'],
            'semantic_score': scoring_result['semantic_score'],
            'skills_score': scoring_result['skills_score'],
            'experience_score': scoring_result['experience_score'],
            'education_score': scoring_result['education_score'],
            'quality_score': scoring_result['quality_score'],
            'grade': scoring_result['grade'],
            'skills_data': advanced_skills,
            'readability_score': quality_metrics['readability_score'],
            'word_count': quality_metrics['word_count'],
            'professional_score': quality_metrics['professional_score']
        }
    )
    
    if not created:
        # Update existing analysis
        analysis.total_score = scoring_result['total_score']
        analysis.semantic_score = scoring_result['semantic_score']
        analysis.skills_score = scoring_result['skills_score']
        analysis.experience_score = scoring_result['experience_score']
        analysis.education_score = scoring_result['education_score']
        analysis.quality_score = scoring_result['quality_score']
        analysis.grade = scoring_result['grade']
        analysis.skills_data = advanced_skills
        analysis.readability_score = quality_metrics['readability_score']
        analysis.word_count = quality_metrics['word_count']
        analysis.professional_score = quality_metrics['professional_score']
        analysis.save()
    
    # Save recommendations
    ResumeRecommendations.objects.filter(resume=resume).delete()  # Clear old recommendations
    for rec in recommendations:
        ResumeRecommendations.objects.create(
            resume=resume,
            recommendation_type=rec['type'],
            priority=rec['priority'],
            title=rec['title'],
            description=rec['description'],
            action=rec['action']
        )
    
    # Save trend analysis
    trend_analysis, created = TrendAnalysis.objects.get_or_create(
        resume=resume,
        defaults={
            'market_position_score': trend_result['market_position']['score'],
            'market_position_level': trend_result['market_position']['level'],
            'avg_salary_potential': trend_result['market_position']['avg_salary_potential'],
            'industry': resume.industry,
            'industry_alignment_score': trend_result['industry_analysis']['alignment_score'],
            'industry_alignment_level': trend_result['industry_analysis']['alignment_level'],
            'predicted_demand_score': trend_result['future_outlook']['predicted_demand_score'],
            'predicted_salary_growth': trend_result['future_outlook']['predicted_salary_growth'],
            'outlook_description': trend_result['future_outlook']['outlook'],
            'skill_trends': trend_result['skill_trends'],
            'trending_up_skills': trend_result['trend_analysis']['trending_up'],
            'trending_down_skills': trend_result['trend_analysis']['trending_down']
        }
    )
    
    if not created:
        # Update existing trend analysis
        trend_analysis.market_position_score = trend_result['market_position']['score']
        trend_analysis.market_position_level = trend_result['market_position']['level']
        trend_analysis.avg_salary_potential = trend_result['market_position']['avg_salary_potential']
        trend_analysis.industry_alignment_score = trend_result['industry_analysis']['alignment_score']
        trend_analysis.industry_alignment_level = trend_result['industry_analysis']['alignment_level']
        trend_analysis.predicted_demand_score = trend_result['future_outlook']['predicted_demand_score']
        trend_analysis.predicted_salary_growth = trend_result['future_outlook']['predicted_salary_growth']
        trend_analysis.outlook_description = trend_result['future_outlook']['outlook']
        trend_analysis.skill_trends = trend_result['skill_trends']
        trend_analysis.trending_up_skills = trend_result['trend_analysis']['trending_up']
        trend_analysis.trending_down_skills = trend_result['trend_analysis']['trending_down']
        trend_analysis.save()


def analysis_dashboard(request):
    """Dashboard showing analysis history and trends"""
    resumes = Resume.objects.all().order_by('-uploaded_at')
    
    # Get analysis data for dashboard
    dashboard_data = {
        'total_resumes': resumes.count(),
        'avg_score': 0,
        'top_skills': [],
        'industry_distribution': {}
    }
    
    if resumes.exists():
        # Calculate average score
        analyses = ResumeAnalysis.objects.filter(resume__in=resumes)
        if analyses.exists():
            dashboard_data['avg_score'] = round(
                sum(analysis.total_score for analysis in analyses) / analyses.count(), 2
            )
        
        # Get top skills across all resumes
        all_skills = {}
        for analysis in analyses:
            skills_data = analysis.skills_data or {}
            for category, skills in skills_data.items():
                for skill in skills:
                    all_skills[skill] = all_skills.get(skill, 0) + 1
        
        dashboard_data['top_skills'] = sorted(all_skills.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Industry distribution
        industry_counts = {}
        for resume in resumes:
            industry_counts[resume.industry] = industry_counts.get(resume.industry, 0) + 1
        dashboard_data['industry_distribution'] = industry_counts
    
    return render(request, 'analyzer/dashboard.html', {
        'resumes': resumes[:10],  # Show last 10 resumes
        'dashboard_data': dashboard_data
    })


def resume_detail(request, resume_id):
    """Detailed view of a specific resume analysis"""
    try:
        resume = Resume.objects.get(id=resume_id)
        analysis = resume.analysis
        recommendations = resume.recommendations.all()
        trend_analysis = resume.trend_analysis
        
        return render(request, 'analyzer/resume_detail.html', {
            'resume': resume,
            'analysis': analysis,
            'recommendations': recommendations,
            'trend_analysis': trend_analysis
        })
    except Resume.DoesNotExist:
        messages.error(request, "Resume not found.")
        return redirect('dashboard')
