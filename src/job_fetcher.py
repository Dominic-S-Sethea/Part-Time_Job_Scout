# TARGET_FILE: src/job_fetcher.py
from pydantic import BaseModel
from typing import Optional, List
import re
import xml.etree.ElementTree as ET
from urllib.request import urlopen
from urllib.error import URLError
import json


class JobPosting(BaseModel):
    """Model for a job posting."""
    title: str
    company: str
    description: str
    url: Optional[str] = None
    is_part_time: bool = False
    hours_per_week: Optional[int] = None


def extract_hours_from_text(text: str) -> Optional[int]:
    """
    Extract the maximum hours per week from text using regex patterns.
    
    Args:
        text (str): Text to search for hours
        
    Returns:
        Optional[int]: Maximum hours found, or None if not found
    """
    text_lower = text.lower()
    max_hours = None
    
    # Pattern 1: Numbers followed by hours/week variations
    # e.g., "20 hours/week", "15 hrs per week", "10-15 hours"
    pattern1 = r'(\d+)\s*[-–]?\s*(\d+)?\s*(?:hours?|hrs?)[\s/]*(?:per|/)?\s*(?:week|wk|w)'
    matches1 = re.findall(pattern1, text_lower)
    
    for match in matches1:
        if match[1]:  # Range like "10-15"
            range_max = int(match[1])
            max_hours = max(max_hours, range_max) if max_hours is not None else range_max
        else:  # Single number like "20 hours"
            single_val = int(match[0])
            max_hours = max(max_hours, single_val) if max_hours is not None else single_val
    
    # Pattern 2: Numbers with "up to" or "<" 
    # e.g., "up to 20 hours", "<20 hrs"
    pattern2 = r'(?:up to|less than|<|under)\s*(\d+)\s*(?:hours?|hrs?)[\s/]*(?:per|/)?\s*(?:week|wk|w)'
    matches2 = re.findall(pattern2, text_lower)
    
    for match in matches2:
        val = int(match)
        max_hours = max(max_hours, val) if max_hours is not None else val
    
    # Pattern 3: Numbers with abbreviations like "20h/wk"
    pattern3 = r'(\d+)h\s*[/\-]?\s*(?:w|wk|week)'
    matches3 = re.findall(pattern3, text_lower)
    
    for match in matches3:
        val = int(match)
        max_hours = max(max_hours, val) if max_hours is not None else val
    
    return max_hours


def parse_job_from_text(text: str) -> JobPosting:
    """
    Parse a job posting from a text input.
    
    Args:
        text (str): Raw job posting text
        
    Returns:
        JobPosting: Parsed job posting object
    """
    # Simple parsing - in a real implementation, this could be more sophisticated
    lines = text.strip().split('\n')
    
    # Extract title (first line or line with role keywords)
    title = lines[0] if lines else "Untitled Position"
    
    # Extract company (second line or line with company keywords)
    company = "Unknown Company"
    if len(lines) > 1:
        company = lines[1]
    
    # Check if it's part-time based on keywords in the text
    text_lower = text.lower()
    is_part_time = (
        "part-time" in text_lower or 
        "part time" in text_lower or 
        "contract" in text_lower or 
        re.search(r"\b\d{1,2}\s*hrs?\b", text_lower) or  # matches "20 hrs", "15 hr", etc.
        re.search(r"\b\d{1,2}\s*hours?\b", text_lower) or
        "freelance" in text_lower
    )
    
    # Extract hours per week
    hours_per_week = extract_hours_from_text(text)
    
    return JobPosting(
        title=title,
        company=company,
        description=text,
        is_part_time=is_part_time,
        hours_per_week=hours_per_week
    )


def _parse_wellfound_rss_job(entry) -> JobPosting:
    """
    Parse a single job entry from Wellfound RSS feed.
    
    Args:
        entry: XML element representing a job entry
        
    Returns:
        JobPosting: Parsed job posting object
    """
    title = entry.find('title').text if entry.find('title') is not None else "Untitled Position"
    
    # Extract company from description or title
    description = entry.find('description').text if entry.find('description') is not None else ""
    company = "Unknown Company"
    
    # Try to extract company from description
    if description:
        # Look for company name in the description (common patterns)
        company_match = re.search(r'<b>Company:</b>\s*([^<]+)', description)
        if company_match:
            company = company_match.group(1).strip()
        else:
            # Try to find company in the title (format: "Role at Company")
            at_match = re.search(r' at (.+)$', title)
            if at_match:
                company = at_match.group(1).strip()
    
    # Extract URL
    url = entry.find('link').text if entry.find('link') is not None else None
    
    # Check if it's part-time based on keywords in title and description
    text_lower = f"{title} {description}".lower()
    is_part_time = (
        "part-time" in text_lower or 
        "part time" in text_lower or 
        "contract" in text_lower or 
        re.search(r"\b\d{1,2}\s*hrs?\b", text_lower) or  # matches "20 hrs", "15 hr", etc.
        re.search(r"\b\d{1,2}\s*hours?\b", text_lower) or
        "freelance" in text_lower or
        "flexible" in text_lower
    )
    
    # Extract hours per week
    hours_per_week = extract_hours_from_text(f"{title} {description}")
    
    return JobPosting(
        title=title,
        company=company,
        description=description,
        url=url,
        is_part_time=is_part_time,
        hours_per_week=hours_per_week
    )


def _parse_github_jobs_json_job(job_data) -> JobPosting:
    """
    Parse a single job entry from GitHub Jobs JSON API.
    
    Args:
        job_data: Dictionary representing a job entry from GitHub API
        
    Returns:
        JobPosting: Parsed job posting object
    """
    title = job_data.get('title', 'Untitled Position')
    company = job_data.get('company', 'Unknown Company')
    description = job_data.get('description', '')
    url = job_data.get('url', None)
    
    # Check if it's part-time based on keywords in title and description
    text_lower = f"{title} {description}".lower()
    is_part_time = (
        "part-time" in text_lower or 
        "part time" in text_lower or 
        "contract" in text_lower or 
        re.search(r"\b\d{1,2}\s*hrs?\b", text_lower) or  # matches "20 hrs", "15 hr", etc.
        re.search(r"\b\d{1,2}\s*hours?\b", text_lower) or
        "freelance" in text_lower or
        "remote" in text_lower or  # Often associated with flexible/part-time roles
        "flexible" in text_lower
    )
    
    # Extract hours per week
    hours_per_week = extract_hours_from_text(f"{title} {description}")
    
    return JobPosting(
        title=title,
        company=company,
        description=description,
        url=url,
        is_part_time=is_part_time,
        hours_per_week=hours_per_week
    )


def fetch_jobs_from_feeds() -> List[JobPosting]:
    """
    Fetch job postings from public RSS/JSON feeds.
    
    Returns:
        List[JobPosting]: List of parsed job postings from all feeds
    """
    all_jobs = []
    
    # Fetch from Wellfound RSS feed
    try:
        wellfound_url = "https://wellfound.com/jobs/feed"
        response = urlopen(wellfound_url)
        rss_content = response.read().decode('utf-8')
        
        # Parse RSS content
        root = ET.fromstring(rss_content)
        items = root.findall('.//item')
        
        for item in items:
            job = _parse_wellfound_rss_job(item)
            # Only include part-time jobs
            if job.is_part_time:
                all_jobs.append(job)
    except URLError:
        # If Wellfound feed is unreachable, continue with other sources
        pass
    except ET.ParseError:
        # If RSS parsing fails, continue with other sources
        pass
    
    # Fetch from GitHub Jobs JSON API
    try:
        github_url = "https://jobs.github.com/positions.json"
        response = urlopen(github_url)
        jobs_json = response.read().decode('utf-8')
        jobs_data = json.loads(jobs_json)
        
        for job_data in jobs_data:
            job = _parse_github_jobs_json_job(job_data)
            # Only include part-time jobs
            if job.is_part_time:
                all_jobs.append(job)
    except URLError:
        # If GitHub Jobs API is unreachable, continue with other results
        pass
    except json.JSONDecodeError:
        # If JSON parsing fails, continue with other results
        pass
    
    return all_jobs