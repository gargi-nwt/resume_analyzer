import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from .ai_services import ResumeAIService
import json

class TrendAnalyzer:
    def __init__(self):
        self.ai_service = ResumeAIService()
        
        # Simulated market data (in production, this would come from APIs like LinkedIn, Indeed, etc.)
        self.market_trends = {
            '2024': {
                'python': {'demand': 0.95, 'growth': 0.12, 'salary_avg': 95000},
                'javascript': {'demand': 0.92, 'growth': 0.08, 'salary_avg': 88000},
                'machine learning': {'demand': 0.88, 'growth': 0.25, 'salary_avg': 120000},
                'aws': {'demand': 0.85, 'growth': 0.15, 'salary_avg': 110000},
                'react': {'demand': 0.90, 'growth': 0.10, 'salary_avg': 92000},
                'kubernetes': {'demand': 0.78, 'growth': 0.30, 'salary_avg': 130000},
                'docker': {'demand': 0.82, 'growth': 0.18, 'salary_avg': 105000},
                'artificial intelligence': {'demand': 0.80, 'growth': 0.35, 'salary_avg': 125000},
                'cybersecurity': {'demand': 0.75, 'growth': 0.20, 'salary_avg': 115000},
                'blockchain': {'demand': 0.65, 'growth': 0.15, 'salary_avg': 140000}
            },
            '2023': {
                'python': {'demand': 0.90, 'growth': 0.10, 'salary_avg': 90000},
                'javascript': {'demand': 0.88, 'growth': 0.05, 'salary_avg': 85000},
                'machine learning': {'demand': 0.80, 'growth': 0.20, 'salary_avg': 110000},
                'aws': {'demand': 0.80, 'growth': 0.12, 'salary_avg': 105000},
                'react': {'demand': 0.85, 'growth': 0.08, 'salary_avg': 88000},
                'kubernetes': {'demand': 0.70, 'growth': 0.25, 'salary_avg': 120000},
                'docker': {'demand': 0.75, 'growth': 0.15, 'salary_avg': 100000},
                'artificial intelligence': {'demand': 0.70, 'growth': 0.30, 'salary_avg': 115000},
                'cybersecurity': {'demand': 0.70, 'growth': 0.18, 'salary_avg': 110000},
                'blockchain': {'demand': 0.60, 'growth': 0.12, 'salary_avg': 135000}
            }
        }
        
        # Industry trends
        self.industry_trends = {
            'tech': {
                'growth_rate': 0.15,
                'hot_skills': ['python', 'machine learning', 'aws', 'kubernetes'],
                'declining_skills': ['php', 'jquery', 'flash'],
                'emerging_skills': ['quantum computing', 'edge computing', 'web3']
            },
            'finance': {
                'growth_rate': 0.08,
                'hot_skills': ['python', 'sql', 'risk management', 'blockchain'],
                'declining_skills': ['excel', 'access'],
                'emerging_skills': ['fintech', 'cryptocurrency', 'robo-advisory']
            },
            'healthcare': {
                'growth_rate': 0.12,
                'hot_skills': ['python', 'machine learning', 'data analysis', 'telemedicine'],
                'declining_skills': ['paper records'],
                'emerging_skills': ['ai diagnostics', 'wearable tech', 'precision medicine']
            }
        }

    def analyze_resume_trends(self, resume_text: str, industry: str = 'tech') -> Dict:
        """Analyze trends for a specific resume"""
        skills = self.ai_service.extract_skills_advanced(resume_text)
        all_skills = [skill for skill_list in skills.values() for skill in skill_list]
        
        # Current market position
        market_position = self._calculate_market_position(all_skills)
        
        # Trend analysis
        trend_analysis = self._analyze_skill_trends(all_skills)
        
        # Industry comparison
        industry_analysis = self._analyze_industry_trends(all_skills, industry)
        
        # Future outlook
        future_outlook = self._predict_future_outlook(all_skills, industry)
        
        # Recommendations
        recommendations = self._generate_trend_recommendations(all_skills, industry)
        
        return {
            'market_position': market_position,
            'trend_analysis': trend_analysis,
            'industry_analysis': industry_analysis,
            'future_outlook': future_outlook,
            'recommendations': recommendations,
            'skill_trends': self._get_skill_trend_details(all_skills)
        }

    def _calculate_market_position(self, skills: List[str]) -> Dict:
        """Calculate current market position based on skills"""
        if not skills:
            return {'score': 0, 'level': 'Beginner', 'description': 'No skills detected'}
        
        # Calculate average market demand
        demand_scores = [self.market_trends['2024'].get(skill, {}).get('demand', 0.5) for skill in skills]
        avg_demand = np.mean(demand_scores)
        
        # Calculate average salary potential
        salary_scores = [self.market_trends['2024'].get(skill, {}).get('salary_avg', 60000) for skill in skills]
        avg_salary = np.mean(salary_scores)
        
        # Determine level
        if avg_demand >= 0.8:
            level = 'High Demand'
        elif avg_demand >= 0.6:
            level = 'Moderate Demand'
        else:
            level = 'Low Demand'
        
        return {
            'score': round(avg_demand * 100, 2),
            'level': level,
            'avg_salary_potential': round(avg_salary, 2),
            'description': f'Your skills are in {level.lower()} with average salary potential of ${avg_salary:,.0f}'
        }

    def _analyze_skill_trends(self, skills: List[str]) -> Dict:
        """Analyze trends for individual skills"""
        trending_up = []
        trending_down = []
        stable = []
        
        for skill in skills:
            if skill in self.market_trends['2024'] and skill in self.market_trends['2023']:
                current_growth = self.market_trends['2024'][skill]['growth']
                previous_growth = self.market_trends['2023'][skill]['growth']
                
                if current_growth > previous_growth + 0.05:
                    trending_up.append(skill)
                elif current_growth < previous_growth - 0.05:
                    trending_down.append(skill)
                else:
                    stable.append(skill)
        
        return {
            'trending_up': trending_up,
            'trending_down': trending_down,
            'stable': stable,
            'summary': f'{len(trending_up)} skills trending up, {len(trending_down)} trending down'
        }

    def _analyze_industry_trends(self, skills: List[str], industry: str) -> Dict:
        """Analyze how skills align with industry trends"""
        if industry not in self.industry_trends:
            industry = 'tech'  # Default to tech
        
        industry_data = self.industry_trends[industry]
        
        # Count skills in different categories
        hot_skills_count = sum(1 for skill in skills if skill in industry_data['hot_skills'])
        declining_skills_count = sum(1 for skill in skills if skill in industry_data['declining_skills'])
        emerging_skills_count = sum(1 for skill in skills if skill in industry_data['emerging_skills'])
        
        # Calculate alignment score
        total_skills = len(skills)
        alignment_score = 0
        if total_skills > 0:
            alignment_score = (
                (hot_skills_count * 3 + emerging_skills_count * 2) / (total_skills * 3)
            ) * 100
        
        return {
            'industry': industry,
            'growth_rate': industry_data['growth_rate'],
            'hot_skills_count': hot_skills_count,
            'declining_skills_count': declining_skills_count,
            'emerging_skills_count': emerging_skills_count,
            'alignment_score': round(alignment_score, 2),
            'alignment_level': self._get_alignment_level(alignment_score)
        }

    def _predict_future_outlook(self, skills: List[str], industry: str) -> Dict:
        """Predict future outlook based on current trends"""
        # Calculate future demand based on growth rates
        future_demands = []
        for skill in skills:
            if skill in self.market_trends['2024']:
                current_demand = self.market_trends['2024'][skill]['demand']
                growth_rate = self.market_trends['2024'][skill]['growth']
                future_demand = min(1.0, current_demand * (1 + growth_rate))
                future_demands.append(future_demand)
        
        avg_future_demand = np.mean(future_demands) if future_demands else 0.5
        
        # Predict salary growth
        salary_growths = []
        for skill in skills:
            if skill in self.market_trends['2024']:
                current_salary = self.market_trends['2024'][skill]['salary_avg']
                growth_rate = self.market_trends['2024'][skill]['growth']
                salary_growth = current_salary * (1 + growth_rate * 0.5)  # Conservative estimate
                salary_growths.append(salary_growth)
        
        avg_future_salary = np.mean(salary_growths) if salary_growths else 60000
        
        return {
            'predicted_demand_score': round(avg_future_demand * 100, 2),
            'predicted_salary_growth': round(avg_future_salary, 2),
            'outlook': self._get_outlook_description(avg_future_demand),
            'confidence': 'Medium'  # Could be enhanced with more data
        }

    def _generate_trend_recommendations(self, skills: List[str], industry: str) -> List[Dict]:
        """Generate recommendations based on trend analysis"""
        recommendations = []
        
        # Check for declining skills
        industry_data = self.industry_trends.get(industry, self.industry_trends['tech'])
        declining_skills = [skill for skill in skills if skill in industry_data['declining_skills']]
        
        if declining_skills:
            recommendations.append({
                'type': 'warning',
                'priority': 'high',
                'title': 'Declining Skills Detected',
                'description': f'Consider updating these declining skills: {", ".join(declining_skills)}',
                'action': 'Research modern alternatives and update your skill set'
            })
        
        # Suggest emerging skills
        emerging_skills = [skill for skill in industry_data['emerging_skills'] if skill not in skills]
        if emerging_skills:
            recommendations.append({
                'type': 'opportunity',
                'priority': 'medium',
                'title': 'Emerging Skills Opportunity',
                'description': f'Consider learning these emerging skills: {", ".join(emerging_skills[:3])}',
                'action': 'Research and consider learning these future-focused technologies'
            })
        
        # Suggest high-growth skills
        high_growth_skills = []
        for skill, data in self.market_trends['2024'].items():
            if data['growth'] > 0.20 and skill not in skills:
                high_growth_skills.append(skill)
        
        if high_growth_skills:
            recommendations.append({
                'type': 'growth',
                'priority': 'high',
                'title': 'High-Growth Skills',
                'description': f'These skills show high growth potential: {", ".join(high_growth_skills[:3])}',
                'action': 'Consider learning these high-growth technologies for better career prospects'
            })
        
        return recommendations

    def _get_skill_trend_details(self, skills: List[str]) -> List[Dict]:
        """Get detailed trend information for each skill"""
        skill_details = []
        
        for skill in skills:
            if skill in self.market_trends['2024']:
                data_2024 = self.market_trends['2024'][skill]
                data_2023 = self.market_trends['2023'].get(skill, data_2024)
                
                trend_direction = 'stable'
                if data_2024['growth'] > data_2023['growth'] + 0.05:
                    trend_direction = 'up'
                elif data_2024['growth'] < data_2023['growth'] - 0.05:
                    trend_direction = 'down'
                
                skill_details.append({
                    'skill': skill,
                    'demand': data_2024['demand'],
                    'growth_rate': data_2024['growth'],
                    'salary_avg': data_2024['salary_avg'],
                    'trend_direction': trend_direction,
                    'market_score': round(data_2024['demand'] * 100, 2)
                })
        
        return sorted(skill_details, key=lambda x: x['market_score'], reverse=True)

    def _get_alignment_level(self, score: float) -> str:
        """Get alignment level description"""
        if score >= 80:
            return 'Excellent'
        elif score >= 60:
            return 'Good'
        elif score >= 40:
            return 'Fair'
        else:
            return 'Poor'

    def _get_outlook_description(self, demand_score: float) -> str:
        """Get outlook description based on demand score"""
        if demand_score >= 0.8:
            return 'Very Positive - Strong market demand expected'
        elif demand_score >= 0.6:
            return 'Positive - Good market prospects'
        elif demand_score >= 0.4:
            return 'Neutral - Moderate market outlook'
        else:
            return 'Challenging - Consider skill updates'

    def get_market_insights(self, industry: str = 'tech') -> Dict:
        """Get general market insights for an industry"""
        if industry not in self.industry_trends:
            industry = 'tech'
        
        industry_data = self.industry_trends[industry]
        
        # Get top skills by demand
        top_skills = sorted(
            self.market_trends['2024'].items(),
            key=lambda x: x[1]['demand'],
            reverse=True
        )[:10]
        
        # Get fastest growing skills
        fastest_growing = sorted(
            self.market_trends['2024'].items(),
            key=lambda x: x[1]['growth'],
            reverse=True
        )[:5]
        
        return {
            'industry': industry,
            'growth_rate': industry_data['growth_rate'],
            'top_demand_skills': [{'skill': skill, 'demand': data['demand'], 'salary': data['salary_avg']} 
                                 for skill, data in top_skills],
            'fastest_growing_skills': [{'skill': skill, 'growth': data['growth'], 'salary': data['salary_avg']} 
                                      for skill, data in fastest_growing],
            'hot_skills': industry_data['hot_skills'],
            'emerging_skills': industry_data['emerging_skills'],
            'declining_skills': industry_data['declining_skills']
        }

