
from django.db import models
import json

class Resume(models.Model):
    file = models.FileField(upload_to='resumes/')
    job_description = models.TextField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # AI Analysis fields
    extracted_text = models.TextField(blank=True, null=True)
    industry = models.CharField(max_length=50, default='tech')
    
    def __str__(self):
        return self.file.name

class ResumeAnalysis(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name='analysis')
    
    # Scoring data
    total_score = models.FloatField(default=0.0)
    semantic_score = models.FloatField(default=0.0)
    skills_score = models.FloatField(default=0.0)
    experience_score = models.FloatField(default=0.0)
    education_score = models.FloatField(default=0.0)
    quality_score = models.FloatField(default=0.0)
    grade = models.CharField(max_length=5, default='D')
    
    # Skills data (stored as JSON)
    skills_data = models.JSONField(default=dict)
    
    # Quality metrics
    readability_score = models.FloatField(default=0.0)
    word_count = models.IntegerField(default=0)
    professional_score = models.FloatField(default=0.0)
    
    # Analysis metadata
    analyzed_at = models.DateTimeField(auto_now_add=True)
    analysis_version = models.CharField(max_length=10, default='1.0')
    
    def __str__(self):
        return f"Analysis for {self.resume.file.name} - Score: {self.total_score}"

class ResumeRecommendations(models.Model):
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]
    
    TYPE_CHOICES = [
        ('skills', 'Skills'),
        ('length', 'Length'),
        ('missing_skills', 'Missing Skills'),
        ('market_demand', 'Market Demand'),
        ('quality', 'Quality'),
        ('trend', 'Trend'),
    ]
    
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='recommendations')
    recommendation_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    action = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.resume.file.name}"

class TrendAnalysis(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE, related_name='trend_analysis')
    
    # Market position
    market_position_score = models.FloatField(default=0.0)
    market_position_level = models.CharField(max_length=50, default='Beginner')
    avg_salary_potential = models.FloatField(default=0.0)
    
    # Industry analysis
    industry = models.CharField(max_length=50, default='tech')
    industry_alignment_score = models.FloatField(default=0.0)
    industry_alignment_level = models.CharField(max_length=50, default='Poor')
    
    # Future outlook
    predicted_demand_score = models.FloatField(default=0.0)
    predicted_salary_growth = models.FloatField(default=0.0)
    outlook_description = models.TextField(blank=True)
    
    # Trend data (stored as JSON)
    skill_trends = models.JSONField(default=list)
    trending_up_skills = models.JSONField(default=list)
    trending_down_skills = models.JSONField(default=list)
    
    analyzed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Trend Analysis for {self.resume.file.name} - {self.market_position_level}"
  