# TARGET_FILE: src/matcher.py
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict
from src.profile_loader import UserProfile
from src.job_fetcher import JobPosting


class Matcher:
    """Handles skill matching and fit scoring between user profile and job postings."""
    
    def __init__(self):
        """Initialize the matcher with a preloaded sentence transformer model."""
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def compute_fit_score(self, user: UserProfile, job: JobPosting) -> Dict[str, any]:
        """
        Compute a fit score between the user profile and a job posting.
        
        Args:
            user (UserProfile): The user's profile
            job (JobPosting): The job posting
            
        Returns:
            dict: Contains 'fit_score' (float) and 'missing_skills' (list)
        """
        # Prepare user profile text for embedding
        user_profile_text = f"{user.title} {' '.join(user.skills)} {' '.join([exp.role + ' ' + exp.project + ' ' + ' '.join(exp.highlights) for exp in user.experience])}"
        
        # Calculate keyword match
        user_skills_lower = [skill.lower() for skill in user.skills]
        job_description_lower = job.description.lower()
        
        matched_skills = []
        missing_skills = []
        
        for skill in user.skills:
            if skill.lower() in job_description_lower:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)
        
        keyword_score = len(matched_skills) / len(user.skills) if user.skills else 0
        
        # Calculate embedding similarity
        embeddings = self.model.encode([user_profile_text, job.description])
        embedding_similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        
        # Combine scores: 70% embedding, 30% keywords
        base_fit_score = (embedding_similarity * 0.7 + keyword_score * 0.3) * 100
        
        # Portfolio signal boost: Check if job matches user's portfolio projects
        portfolio_boost = 0
        # Extract user projects and highlights
        user_projects = [exp.project.lower() for exp in user.experience]
        user_highlights = [highlight.lower() for exp in user.experience for highlight in exp.highlights]
        all_user_content = user_projects + user_highlights
        
        # Check if user has Aetherizon project or paper trading bot
        has_relevant_project = any(
            "aetherizon" in content or "paper trading" in content or "trading bot" in content
            for content in all_user_content
        )
        
        # Check if job description contains finance/AI keywords
        finance_ai_keywords = [
            "trading", "finance", "crypto", "risk management", 
            "paper trading", "financial data", "local llm", 
            "ollama", "ai agent", "quantitative", "algorithmic trading",
            "fintech", "market data", "backtesting", "portfolio management"
        ]
        
        has_relevant_keywords = any(keyword in job_description_lower for keyword in finance_ai_keywords)
        
        # Apply boost if both conditions are met
        if has_relevant_project and has_relevant_keywords:
            portfolio_boost = 10  # +10% boost
        
        # Final score with boost (capped at 100)
        final_fit_score = min(100, base_fit_score + portfolio_boost)
        
        # Round to 2 decimal places
        final_fit_score = round(final_fit_score, 2)
        
        return {
            "fit_score": final_fit_score,
            "missing_skills": missing_skills
        }


# Global instance for reuse
matcher_instance = Matcher()


def compute_fit_score(user: UserProfile, job: JobPosting) -> Dict[str, any]:
    """
    Compute a fit score between the user profile and a job posting.
    
    Args:
        user (UserProfile): The user's profile
        job (JobPosting): The job posting
        
    Returns:
        dict: Contains 'fit_score' (float) and 'missing_skills' (list)
    """
    return matcher_instance.compute_fit_score(user, job)