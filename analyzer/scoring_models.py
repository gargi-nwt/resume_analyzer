import numpy as np
from typing import Dict, List, Tuple
from .ai_services import ResumeAIService
import re
from datetime import datetime, timedelta

class AdvancedResumeScorer:
    def __init__(self):
        self.ai_service = ResumeAIService()
        
        # Scoring weights for different components
        self.scoring_weights = {
            'semantic_match': 0.30,
            'skills_match': 0.25,
            'experience_relevance': 0.20,
            'education_match': 0.10,
            'quality_metrics': 0.15
        }
        
        # Industry-specific scoring criteria
        self.industry_criteria = {
            'tech': {
                'required_sections': ['experience', 'skills', 'projects', 'education'],
                'bonus_keywords': ['agile', 'scrum', 'git', 'ci/cd', 'testing'],
                'experience_weight': 0.35
            },
            'finance': {
                'required_sections': ['experience', 'education', 'certifications'],
                'bonus_keywords': ['analytics', 'risk management', 'compliance', 'cfa', 'cpa'],
                'experience_weight': 0.40
            },
            'healthcare': {
                'required_sections': ['experience', 'education', 'certifications', 'licenses'],
                'bonus_keywords': ['patient care', 'medical', 'clinical', 'healthcare'],
                'experience_weight': 0.45
            }
        }

    def calculate_comprehensive_score(self, resume_text: str, jd_text: str = None, industry: str = 'tech') -> Dict:
        """Calculate comprehensive resume score using multiple AI models"""
        
        # Get all analysis components
        semantic_score = self._calculate_semantic_score(resume_text, jd_text)
        skills_score = self._calculate_skills_score(resume_text, jd_text)
        experience_score = self._calculate_experience_score(resume_text, jd_text)
        education_score = self._calculate_education_score(resume_text, jd_text)
        quality_score = self._calculate_quality_score(resume_text)
        
        # Calculate weighted total score
        total_score = (
            semantic_score * self.scoring_weights['semantic_match'] +
            skills_score * self.scoring_weights['skills_match'] +
            experience_score * self.scoring_weights['experience_relevance'] +
            education_score * self.scoring_weights['education_match'] +
            quality_score * self.scoring_weights['quality_metrics']
        )
        
        # Apply industry-specific adjustments
        industry_adjustment = self._apply_industry_adjustment(resume_text, industry)
        final_score = min(100, total_score + industry_adjustment)
        
        return {
            'total_score': round(final_score, 2),
            'semantic_score': round(semantic_score, 2),
            'skills_score': round(skills_score, 2),
            'experience_score': round(experience_score, 2),
            'education_score': round(education_score, 2),
            'quality_score': round(quality_score, 2),
            'industry_adjustment': round(industry_adjustment, 2),
            'grade': self._get_grade(final_score),
            'detailed_breakdown': self._get_detailed_breakdown(resume_text, jd_text)
        }

    def _calculate_semantic_score(self, resume_text: str, jd_text: str = None) -> float:
        """Calculate semantic similarity score"""
        if not jd_text:
            return 50.0  # Default score when no JD provided
        
        similarity = self.ai_service.calculate_semantic_similarity(resume_text, jd_text)
        return similarity

    def _calculate_skills_score(self, resume_text: str, jd_text: str = None) -> float:
        """Calculate skills matching score"""
        resume_skills = self.ai_service.extract_skills_advanced(resume_text)
        resume_all_skills = [skill for skill_list in resume_skills.values() for skill in skill_list]
        
        if not jd_text:
            # Score based on skill diversity and market demand
            market_alignment = self.ai_service._calculate_market_alignment(resume_all_skills)
            skill_diversity = min(100, len(resume_all_skills) * 5)  # 5 points per skill
            return (market_alignment * 50) + (skill_diversity * 0.5)
        
        # Calculate skills match with JD
        jd_skills = self.ai_service.extract_skills_advanced(jd_text)
        jd_all_skills = [skill for skill_list in jd_skills.values() for skill in skill_list]
        
        if not jd_all_skills:
            return 50.0
        
        matched_skills = [skill for skill in resume_all_skills if skill in jd_all_skills]
        match_percentage = (len(matched_skills) / len(jd_all_skills)) * 100
        
        # Bonus for having additional relevant skills
        bonus_skills = len(resume_all_skills) - len(matched_skills)
        bonus_score = min(20, bonus_skills * 2)  # Max 20 bonus points
        
        return min(100, match_percentage + bonus_score)

    def _calculate_experience_score(self, resume_text: str, jd_text: str = None) -> float:
        """Calculate experience relevance score"""
        experience_patterns = [
            r'\d+\+?\s*years?\s+of\s+experience',
            r'\d+\+?\s*years?\s+in\s+\w+',
            r'experience\s+with\s+\w+',
            r'worked\s+as\s+\w+',
            r'position\s+as\s+\w+'
        ]
        
        experience_matches = 0
        for pattern in experience_patterns:
            matches = re.findall(pattern, resume_text.lower())
            experience_matches += len(matches)
        
        # Base score from experience mentions
        base_score = min(60, experience_matches * 10)
        
        # Bonus for specific experience indicators
        bonus_indicators = ['led', 'managed', 'developed', 'implemented', 'achieved']
        bonus_count = sum(1 for indicator in bonus_indicators if indicator in resume_text.lower())
        bonus_score = min(40, bonus_count * 8)
        
        return min(100, base_score + bonus_score)

    def _calculate_education_score(self, resume_text: str, jd_text: str = None) -> float:
        """Calculate education relevance score"""
        education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'degree', 'diploma',
            'certification', 'certified', 'university', 'college', 'institute'
        ]
        
        education_mentions = sum(1 for keyword in education_keywords 
                               if keyword in resume_text.lower())
        
        # Base score from education mentions
        base_score = min(70, education_mentions * 15)
        
        # Bonus for advanced degrees
        advanced_degrees = ['master', 'phd', 'doctorate', 'mba']
        advanced_count = sum(1 for degree in advanced_degrees 
                           if degree in resume_text.lower())
        bonus_score = min(30, advanced_count * 15)
        
        return min(100, base_score + bonus_score)

    def _calculate_quality_score(self, resume_text: str) -> float:
        """Calculate overall quality score"""
        quality_metrics = self.ai_service.analyze_resume_quality(resume_text)
        
        # Readability score (0-100 scale)
        readability_score = min(100, max(0, quality_metrics['readability_score']))
        
        # Professional tone score
        professional_score = quality_metrics['professional_score']
        
        # Length appropriateness (optimal range: 300-600 words)
        word_count = quality_metrics['word_count']
        if 300 <= word_count <= 600:
            length_score = 100
        elif word_count < 300:
            length_score = (word_count / 300) * 100
        else:
            length_score = max(60, 100 - ((word_count - 600) / 10))
        
        # Keyword density score (optimal: 2-5%)
        keyword_density = quality_metrics['keyword_density'] * 100
        if 2 <= keyword_density <= 5:
            density_score = 100
        else:
            density_score = max(50, 100 - abs(keyword_density - 3.5) * 10)
        
        # Weighted average
        quality_score = (
            readability_score * 0.3 +
            professional_score * 0.3 +
            length_score * 0.2 +
            density_score * 0.2
        )
        
        return min(100, quality_score)

    def _apply_industry_adjustment(self, resume_text: str, industry: str) -> float:
        """Apply industry-specific scoring adjustments"""
        if industry not in self.industry_criteria:
            return 0.0
        
        criteria = self.industry_criteria[industry]
        adjustment = 0.0
        
        # Check for required sections
        text_lower = resume_text.lower()
        required_sections = criteria['required_sections']
        section_bonus = sum(5 for section in required_sections if section in text_lower)
        
        # Check for bonus keywords
        bonus_keywords = criteria['bonus_keywords']
        keyword_bonus = sum(2 for keyword in bonus_keywords if keyword in text_lower)
        
        adjustment = section_bonus + keyword_bonus
        return min(20, adjustment)  # Max 20 point adjustment

    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A+'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B+'
        elif score >= 60:
            return 'B'
        elif score >= 50:
            return 'C+'
        elif score >= 40:
            return 'C'
        else:
            return 'D'

    def _get_detailed_breakdown(self, resume_text: str, jd_text: str = None) -> Dict:
        """Get detailed breakdown of scoring components"""
        skills = self.ai_service.extract_skills_advanced(resume_text)
        quality_metrics = self.ai_service.analyze_resume_quality(resume_text)
        
        breakdown = {
            'skills_analysis': {
                'total_skills': sum(len(skill_list) for skill_list in skills.values()),
                'skill_categories': len(skills),
                'skills_by_category': skills
            },
            'quality_metrics': quality_metrics,
            'strengths': self._identify_strengths(resume_text, skills),
            'weaknesses': self._identify_weaknesses(resume_text, skills, jd_text)
        }
        
        if jd_text:
            breakdown['jd_analysis'] = self._analyze_jd_match(resume_text, jd_text)
        
        return breakdown

    def _identify_strengths(self, resume_text: str, skills: Dict) -> List[str]:
        """Identify resume strengths"""
        strengths = []
        
        # Skills strength
        if len(skills) >= 3:
            strengths.append("Strong technical skills across multiple categories")
        
        # Experience strength
        if 'led' in resume_text.lower() or 'managed' in resume_text.lower():
            strengths.append("Leadership experience demonstrated")
        
        # Education strength
        if any(degree in resume_text.lower() for degree in ['master', 'phd', 'mba']):
            strengths.append("Advanced educational background")
        
        # Project strength
        if 'project' in resume_text.lower():
            strengths.append("Project experience highlighted")
        
        return strengths

    def _identify_weaknesses(self, resume_text: str, skills: Dict, jd_text: str = None) -> List[str]:
        """Identify resume weaknesses"""
        weaknesses = []
        
        # Skills weakness
        if len(skills) < 2:
            weaknesses.append("Limited technical skills mentioned")
        
        # Length weakness
        word_count = len(resume_text.split())
        if word_count < 200:
            weaknesses.append("Resume appears too brief")
        elif word_count > 800:
            weaknesses.append("Resume may be too lengthy")
        
        # Missing sections
        text_lower = resume_text.lower()
        if 'experience' not in text_lower:
            weaknesses.append("Work experience section missing or unclear")
        
        if 'education' not in text_lower:
            weaknesses.append("Education section missing or unclear")
        
        return weaknesses

    def _analyze_jd_match(self, resume_text: str, jd_text: str) -> Dict:
        """Analyze job description match"""
        resume_skills = self.ai_service.extract_skills_advanced(resume_text)
        jd_skills = self.ai_service.extract_skills_advanced(jd_text)
        
        resume_all_skills = [skill for skill_list in resume_skills.values() for skill in skill_list]
        jd_all_skills = [skill for skill_list in jd_skills.values() for skill in skill_list]
        
        matched_skills = [skill for skill in resume_all_skills if skill in jd_all_skills]
        missing_skills = [skill for skill in jd_all_skills if skill not in resume_all_skills]
        
        return {
            'matched_skills': matched_skills,
            'missing_skills': missing_skills[:10],  # Limit to top 10
            'match_percentage': round((len(matched_skills) / len(jd_all_skills)) * 100, 2) if jd_all_skills else 0
        }

