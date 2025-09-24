import re
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
import socket
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
import textstat
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import warnings
warnings.filterwarnings('ignore')

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

# Newer NLTK versions may require punkt_tab; attempt download but ignore failures
try:
    nltk.download('punkt_tab', quiet=True)
except Exception:
    pass

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

class ResumeAIService:
    def __init__(self):
        """Initialize AI services for resume analysis"""
        # Lazy-load transformers model only if internet is available; otherwise fall back to TF‑IDF
        self._transformers_available = self._has_internet_connectivity()
        self.sentence_model = None  # Lazy init
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        
        # Industry-specific skill categories
        self.skill_categories = {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'kotlin', 'swift'],
            'web_dev': ['html', 'css', 'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask'],
            'data_science': ['machine learning', 'deep learning', 'tensorflow', 'pytorch', 'pandas', 'numpy', 'scikit-learn'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
            'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch'],
            'mobile': ['android', 'ios', 'react native', 'flutter', 'xamarin'],
            'devops': ['ci/cd', 'jenkins', 'gitlab', 'github actions', 'ansible', 'chef'],
            'ai_ml': ['artificial intelligence', 'machine learning', 'neural networks', 'nlp', 'computer vision']
        }
        
        # Market demand data (simulated - in production, this would come from APIs)
        self.market_demand = {
            'python': 0.95, 'javascript': 0.92, 'java': 0.88, 'react': 0.90,
            'aws': 0.85, 'docker': 0.82, 'kubernetes': 0.78, 'machine learning': 0.80,
            'sql': 0.75, 'git': 0.70, 'linux': 0.68, 'agile': 0.65
        }

    def _has_internet_connectivity(self) -> bool:
        """Fast check to avoid long model downloads when offline."""
        try:
            socket.gethostbyname('huggingface.co')
            return True
        except Exception:
            return False

    def _get_sentence_model(self):
        """Lazily load the sentence transformer model if possible, else return None."""
        if not self._transformers_available:
            return None
        if self.sentence_model is not None:
            return self.sentence_model
        try:
            from sentence_transformers import SentenceTransformer
            # Using a small, efficient model
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            return self.sentence_model
        except Exception:
            # Stay in fallback mode if loading fails
            self.sentence_model = None
            return None

    def extract_skills_advanced(self, text: str) -> Dict[str, List[str]]:
        """Extract skills using advanced NLP techniques"""
        text_lower = text.lower()
        found_skills = {}
        
        for category, skills in self.skill_categories.items():
            category_skills = []
            for skill in skills:
                # Use fuzzy matching for better skill detection
                if self._fuzzy_match_skill(text_lower, skill):
                    category_skills.append(skill)
            if category_skills:
                found_skills[category] = category_skills
        
        return found_skills

    def _fuzzy_match_skill(self, text: str, skill: str) -> bool:
        """Fuzzy matching for skill detection"""
        # Exact match
        if skill in text:
            return True
        
        # Handle variations
        variations = {
            'javascript': ['js', 'ecmascript'],
            'machine learning': ['ml', 'machinelearning'],
            'artificial intelligence': ['ai', 'artificialintelligence'],
            'node.js': ['nodejs', 'node'],
            'react': ['reactjs', 'react.js'],
            'c++': ['cpp', 'c plus plus'],
            'c#': ['csharp', 'c sharp']
        }
        
        if skill in variations:
            for variation in variations[skill]:
                if variation in text:
                    return True
        
        return False

    def calculate_semantic_similarity(self, resume_text: str, jd_text: str) -> float:
        """Calculate semantic similarity between resume and job description"""
        # Try embedding-based similarity first if model is available
        model = self._get_sentence_model()
        if model is not None:
            try:
                resume_embedding = model.encode([resume_text])
                jd_embedding = model.encode([jd_text])
                similarity = cosine_similarity(resume_embedding, jd_embedding)[0][0]
                return round(float(similarity) * 100, 2)
            except Exception:
                pass

        # Fallback: TF‑IDF cosine similarity
        try:
            vectorizer = TfidfVectorizer(max_features=5000)
            vectors = vectorizer.fit_transform([resume_text, jd_text])
            sim = cosine_similarity(vectors[0], vectors[1])[0][0]
            return round(float(sim) * 100, 2)
        except Exception:
            return 0.0

    def analyze_resume_quality(self, text: str) -> Dict[str, float]:
        """Analyze resume quality metrics"""
        # Readability score
        readability = textstat.flesch_reading_ease(text)
        
        # Length analysis
        word_count = len(text.split())
        char_count = len(text)
        
        # Keyword density
        keywords = self._extract_keywords(text)
        keyword_density = len(keywords) / word_count if word_count > 0 else 0
        
        # Professional tone analysis
        professional_score = self._analyze_professional_tone(text)
        
        return {
            'readability_score': readability,
            'word_count': word_count,
            'char_count': char_count,
            'keyword_density': round(keyword_density, 3),
            'professional_score': professional_score
        }

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        try:
            tokens = word_tokenize(text.lower())
        except LookupError:
            # Fallback simple tokenization if punkt resources unavailable
            tokens = re.findall(r"[A-Za-z]+", text.lower())
        tokens = [self.lemmatizer.lemmatize(token) for token in tokens if token.isalpha()]
        tokens = [token for token in tokens if token not in self.stop_words]
        return tokens

    def _analyze_professional_tone(self, text: str) -> float:
        """Analyze professional tone of the resume"""
        professional_words = [
            'achieved', 'developed', 'implemented', 'managed', 'led', 'created',
            'designed', 'optimized', 'improved', 'delivered', 'collaborated',
            'strategic', 'innovative', 'efficient', 'scalable', 'robust'
        ]
        
        text_lower = text.lower()
        professional_count = sum(1 for word in professional_words if word in text_lower)
        total_words = len(text.split())
        
        return round((professional_count / total_words) * 100, 2) if total_words > 0 else 0

    def generate_smart_recommendations(self, resume_text: str, jd_text: str = None) -> List[Dict]:
        """Generate smart recommendations for resume improvement"""
        recommendations = []
        
        # Analyze current resume
        quality_metrics = self.analyze_resume_quality(resume_text)
        skills = self.extract_skills_advanced(resume_text)
        
        # Length recommendations
        if quality_metrics['word_count'] < 200:
            recommendations.append({
                'type': 'length',
                'priority': 'high',
                'title': 'Resume Too Short',
                'description': 'Your resume is quite short. Consider adding more details about your experience, projects, and achievements.',
                'action': 'Add more detailed descriptions of your work experience and projects'
            })
        elif quality_metrics['word_count'] > 800:
            recommendations.append({
                'type': 'length',
                'priority': 'medium',
                'title': 'Resume Too Long',
                'description': 'Your resume might be too long. Consider condensing some sections.',
                'action': 'Remove redundant information and focus on most relevant experience'
            })
        
        # Skills recommendations
        if len(skills) < 3:
            recommendations.append({
                'type': 'skills',
                'priority': 'high',
                'title': 'Limited Skills Listed',
                'description': 'Consider adding more technical skills and tools you have experience with.',
                'action': 'Add more technical skills, programming languages, and tools'
            })
        
        # Market demand recommendations
        market_recommendations = self._get_market_recommendations(skills)
        recommendations.extend(market_recommendations)
        
        # Job-specific recommendations
        if jd_text:
            jd_recommendations = self._get_jd_specific_recommendations(resume_text, jd_text)
            recommendations.extend(jd_recommendations)
        
        return recommendations

    def _get_market_recommendations(self, skills: Dict[str, List[str]]) -> List[Dict]:
        """Get recommendations based on market demand"""
        recommendations = []
        all_skills = [skill for skill_list in skills.values() for skill in skill_list]
        
        # Find high-demand skills not in resume
        high_demand_skills = [skill for skill, demand in self.market_demand.items() 
                             if demand > 0.8 and skill not in all_skills]
        
        if high_demand_skills:
            recommendations.append({
                'type': 'market_demand',
                'priority': 'medium',
                'title': 'High-Demand Skills Missing',
                'description': f'Consider learning these high-demand skills: {", ".join(high_demand_skills[:3])}',
                'action': 'Research and consider learning these trending technologies'
            })
        
        return recommendations

    def _get_jd_specific_recommendations(self, resume_text: str, jd_text: str) -> List[Dict]:
        """Get job-specific recommendations"""
        recommendations = []
        
        # Extract skills from job description
        jd_skills = self.extract_skills_advanced(jd_text)
        resume_skills = self.extract_skills_advanced(resume_text)
        
        # Find missing skills
        jd_all_skills = [skill for skill_list in jd_skills.values() for skill in skill_list]
        resume_all_skills = [skill for skill_list in resume_skills.values() for skill in skill_list]
        
        missing_skills = [skill for skill in jd_all_skills if skill not in resume_all_skills]
        
        if missing_skills:
            recommendations.append({
                'type': 'missing_skills',
                'priority': 'high',
                'title': 'Missing Required Skills',
                'description': f'Job requires these skills: {", ".join(missing_skills[:5])}',
                'action': 'Highlight relevant experience or consider gaining these skills'
            })
        
        return recommendations

    def analyze_trends(self, resume_text: str) -> Dict[str, any]:
        """Analyze trends and market insights"""
        skills = self.extract_skills_advanced(resume_text)
        all_skills = [skill for skill_list in skills.values() for skill in skill_list]
        
        # Calculate market value score
        market_value = sum(self.market_demand.get(skill, 0.5) for skill in all_skills)
        market_value = round(market_value / len(all_skills) if all_skills else 0, 2)
        
        # Identify trending categories
        trending_categories = []
        for category, category_skills in skills.items():
            category_demand = sum(self.market_demand.get(skill, 0.5) for skill in category_skills)
            if category_demand > 0.7:
                trending_categories.append(category)
        
        # Growth opportunities
        growth_opportunities = self._identify_growth_opportunities(all_skills)
        
        return {
            'market_value_score': market_value,
            'trending_categories': trending_categories,
            'growth_opportunities': growth_opportunities,
            'skill_diversity': len(skills),
            'market_alignment': self._calculate_market_alignment(all_skills)
        }

    def _identify_growth_opportunities(self, skills: List[str]) -> List[str]:
        """Identify growth opportunities based on skills"""
        # High-growth skills not currently in resume
        high_growth_skills = [
            'artificial intelligence', 'machine learning', 'cloud computing',
            'cybersecurity', 'blockchain', 'iot', 'edge computing',
            'microservices', 'serverless', 'kubernetes'
        ]
        
        opportunities = [skill for skill in high_growth_skills if skill not in skills]
        return opportunities[:5]  # Return top 5 opportunities

    def _calculate_market_alignment(self, skills: List[str]) -> float:
        """Calculate how well skills align with market demand"""
        if not skills:
            return 0.0
        
        alignment_scores = [self.market_demand.get(skill, 0.5) for skill in skills]
        return round(sum(alignment_scores) / len(alignment_scores), 2)

