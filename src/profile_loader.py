from pydantic import BaseModel
from typing import List, Dict, Any
import json


class Experience(BaseModel):
    """Model for a single experience entry in the resume."""
    role: str
    project: str
    highlights: List[str]


class UserProfile(BaseModel):
    """Model for the complete user profile loaded from resume.json."""
    name: str
    title: str
    skills: List[str]
    experience: List[Experience]
    availability_hours_per_week: int
    preferred_roles: List[str]


def load_resume(path: str) -> UserProfile:
    """
    Load and validate user profile from a JSON file.
    
    Args:
        path (str): Path to the resume JSON file
        
    Returns:
        UserProfile: Validated user profile object
    """
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return UserProfile(**data)