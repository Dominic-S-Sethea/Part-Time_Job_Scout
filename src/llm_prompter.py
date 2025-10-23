# TARGET_FILE: src/llm_prompter.py
import subprocess
from typing import List


def check_ollama_available() -> bool:
    """
    Check if Ollama is available in the system.
    
    Returns:
        bool: True if Ollama is available, False otherwise
    """
    try:
        # Try to run ollama command
        result = subprocess.run(
            ['ollama', '--version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


def generate_cover_note(job_title: str, company: str, skills: List[str]) -> str:
    """
    Generate a cover note using a local LLM via Ollama.
    If Ollama is not available, returns a template message.
    
    Args:
        job_title (str): The title of the job
        company (str): The name of the company
        skills (List[str]): List of relevant skills to highlight
        
    Returns:
        str: Generated cover note or error/template message
    """
    # Check if Ollama is available
    if not check_ollama_available():
        return (
            "Ollama is not available. Please install Ollama and ensure it's in your PATH.\n\n"
            f"Template for {job_title} at {company}:\n\n"
            f"I am writing to express my interest in the {job_title} position at {company}. "
            f"With my skills in {', '.join(skills[:3])}, I believe I would be a strong candidate. "
            f"I look forward to discussing how I can contribute to your team."
        )
    
    # Check if the required model is available
    try:
        result = subprocess.run(
            ['ollama', 'list'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        if 'llama3.2:1b' not in result.stdout:
            return (
                "Required model 'llama3.2:1b' not found. Please run: ollama pull llama3.2:1b\n\n"
                f"Template for {job_title} at {company}:\n\n"
                f"I am writing to express my interest in the {job_title} position at {company}. "
                f"With my skills in {', '.join(skills[:3])}, I believe I would be a strong candidate. "
                f"I look forward to discussing how I can contribute to your team."
            )
    except subprocess.CalledProcessError:
        return "Error checking Ollama models."
    
    # Generate the prompt
    prompt = f"Write a 3-sentence professional cover note for a part-time role as '{job_title}' at {company}, highlighting these skills: {', '.join(skills)}. Keep it concise and tailored to the role."
    
    try:
        # Use subprocess to call Ollama
        result = subprocess.run(
            ['ollama', 'run', 'llama3.2:1b'],
            input=prompt,
            text=True,
            capture_output=True,
            check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"Error generating cover note: {str(e)}"
    except FileNotFoundError:
        return "Error: Ollama not found. Please ensure Ollama is installed and running."