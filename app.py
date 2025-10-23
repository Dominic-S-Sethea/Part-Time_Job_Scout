# TARGET_FILE: app.py
import streamlit as st
import os
import sys

# Add the project root directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
sys.path.insert(0, src_dir)

from profile_loader import load_resume, UserProfile
from job_fetcher import parse_job_from_text, JobPosting, fetch_jobs_from_feeds, extract_hours_from_text
from matcher import compute_fit_score
from llm_prompter import generate_cover_note, check_ollama_available
from tracker import log_application
import pandas as pd


def is_likely_part_time(text: str) -> bool:
    """
    Check if a job description is likely part-time based on keywords.
    
    Args:
        text (str): Job description text
        
    Returns:
        bool: True if likely part-time, False otherwise
    """
    text_lower = text.lower()
    part_time_keywords = {
        "part-time", "part time", "contract", "freelance", "20 hours", 
        "hours/week", "hours per week", "research assistant", "intern",
        "兼职", "临时", "短期", "flexible", "remote", "remote work"
    }
    return any(kw in text_lower for kw in part_time_keywords)


def main():
    st.set_page_config(page_title="Part-Time Job Scout Assistant", layout="wide")
    st.title("🔍 Part-Time Job Scout Assistant")
    st.markdown("Local, privacy-respecting tool for evaluating part-time AI/ML roles")
    
    # Check Ollama availability
    ollama_available = check_ollama_available()
    if not ollama_available:
        st.warning("⚠️ Ollama is not detected on your system. Cover letter generation will use a template instead.")
        st.info("To enable AI-powered cover letter generation:")
        st.markdown("- Install Ollama from [ollama.com](https://ollama.com)")
        st.markdown("- Run `ollama pull llama3.2:1b` in your terminal")
        st.markdown("- Make sure Ollama is running (`ollama serve`)")
    
    # Load user profile
    if "user_profile" not in st.session_state:
        try:
            st.session_state.user_profile = load_resume("data/resume.json")
            st.success("Resume loaded successfully!")
        except FileNotFoundError:
            st.error("Resume file not found. Please ensure data/resume.json exists.")
            return
        except Exception as e:
            st.error(f"Error loading resume: {str(e)}")
            return
    
    user_profile = st.session_state.user_profile
    
    # Initialize session state for jobs
    if "fetched_jobs" not in st.session_state:
        st.session_state.fetched_jobs = []
    
    if "manual_job" not in st.session_state:
        st.session_state.manual_job = None
    
    if "all_jobs" not in st.session_state:
        st.session_state.all_jobs = []
    
    # Main layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🔍 Paste a Job Description")
        job_text = st.text_area("Copy & paste the full job posting here", height=200)
        job_url = st.text_input("Job URL (optional)", placeholder="https://example.com/job-posting")
        
        if st.button("Analyze Fit"):
            if not job_text.strip():
                st.warning("Please paste a job description.")
            else:
                # Parse job posting with URL
                job_posting = parse_job_from_text(job_text)
                # Update the URL if provided
                if job_url:
                    job_posting = JobPosting(
                        title=job_posting.title,
                        company=job_posting.company,
                        description=job_posting.description,
                        url=job_url,
                        is_part_time=job_posting.is_part_time,
                        hours_per_week=job_posting.hours_per_week
                    )
                
                if not is_likely_part_time(job_text):
                    st.warning("⚠️ This doesn't look like a part-time role. Continue anyway?")
                    if st.button("Yes, analyze anyway"):
                        st.session_state.manual_job = job_posting
                        st.session_state.all_jobs = [job_posting] + st.session_state.fetched_jobs
                        st.success("Job analyzed and added to dashboard!")
                else:
                    st.session_state.manual_job = job_posting
                    st.session_state.all_jobs = [job_posting] + st.session_state.fetched_jobs
                    st.success("Job analyzed and added to dashboard!")
        
        # Fetch jobs from feeds (optional)
        st.subheader("Or Fetch from Public Feeds")
        if st.button("Fetch Latest Part-Time Jobs"):
            with st.spinner("Fetching part-time jobs from public feeds..."):
                try:
                    fetched_jobs = fetch_jobs_from_feeds()
                    st.session_state.fetched_jobs = fetched_jobs
                    # Combine with any manual job
                    all_jobs = []
                    if st.session_state.manual_job:
                        all_jobs.append(st.session_state.manual_job)
                    all_jobs.extend(fetched_jobs)
                    st.session_state.all_jobs = all_jobs
                    st.success(f"Fetched {len(fetched_jobs)} part-time jobs!")
                except Exception as e:
                    st.error(f"Error fetching jobs: {str(e)}")
    
    with col2:
        st.header("Your Profile")
        st.write(f"**Name:** {user_profile.name}")
        st.write(f"**Title:** {user_profile.title}")
        st.write(f"**Available Hours/Week:** {user_profile.availability_hours_per_week}")
        st.write("**Skills:**")
        for skill in user_profile.skills:
            st.write(f"- {skill}")
        
        # Max hours filter
        max_hours = st.slider("Max Hours/Week", min_value=5, max_value=40, value=user_profile.availability_hours_per_week, step=5)
        st.session_state.max_hours = max_hours
    
    # Display all jobs in ranked order
    st.header("Job Dashboard")
    
    # Use all jobs from session state
    all_jobs = st.session_state.all_jobs
    
    if not all_jobs:
        st.info("No jobs to display. Paste a job description above or click 'Fetch Latest Part-Time Jobs'.")
    else:
        # Calculate fit scores for all jobs
        job_scores = []
        for job in all_jobs:
            try:
                match_result = compute_fit_score(user_profile, job)
                job_scores.append((job, match_result))
            except Exception as e:
                st.error(f"Error calculating fit score for job '{job.title}': {str(e)}")
        
        # Sort by fit score (highest first)
        job_scores.sort(key=lambda x: x[1]["fit_score"], reverse=True)
        
        # Apply hours filter
        filtered_job_scores = []
        for job, match_result in job_scores:
            if job.hours_per_week is None or job.hours_per_week <= st.session_state.max_hours:
                filtered_job_scores.append((job, match_result))
        
        if not filtered_job_scores:
            st.info(f"No jobs match your max hours filter ({st.session_state.max_hours} hrs/week). Try increasing the slider value.")
        else:
            # Display jobs
            for job, match_result in filtered_job_scores:
                fit_score = match_result["fit_score"]
                
                # Create colored badge for fit score
                if fit_score >= 80:
                    fit_color = "🟢"
                elif fit_score >= 60:
                    fit_color = "🟡"
                else:
                    fit_color = "🔴"
                
                # Display hours if available
                hours_info = f" 🕒 {job.hours_per_week} hrs/week" if job.hours_per_week else ""
                
                with st.expander(f"{job.company} - {job.title} ({fit_color} {fit_score:.1f}% Match{hours_info})"):
                    st.write(f"**Fit Score:** {fit_color} {fit_score:.1f}%")
                    
                    if job.hours_per_week:
                        st.write(f"**Hours/Week:** {job.hours_per_week}")
                    
                    if match_result["missing_skills"]:
                        st.write("**Skills to Develop:**")
                        for skill in match_result["missing_skills"][:5]:  # Show top 5
                            st.write(f"- {skill}")
                    else:
                        st.write("**Skills:** All your skills match!")
                    
                    # Show job description preview
                    desc_preview = job.description[:200] + "..." if len(job.description) > 200 else job.description
                    st.write(f"**Description Preview:** {desc_preview}")
                    
                    # Buttons for actions
                    col_btn1, col_btn2, col_btn3 = st.columns(3)
                    
                    with col_btn1:
                        if job.url:
                            st.markdown(f"[View Original]({job.url})")
                        else:
                            st.button("View Original", disabled=True)
                    
                    with col_btn2:
                        if st.button(f"Generate Draft", key=f"gen_{job.title}_{job.company}"):
                            cover_note = generate_cover_note(job.title, job.company, user_profile.skills)
                            st.session_state[f"cover_{job.title}_{job.company}"] = cover_note
                            st.success("Draft generated!")
                    
                    with col_btn3:
                        if st.button(f"Log Application", key=f"log_{job.title}_{job.company}"):
                            log_application(job.company, job.title)
                            st.success("Application logged!")
                    
                    # Show generated cover note if available
                    cover_key = f"cover_{job.title}_{job.company}"
                    if cover_key in st.session_state:
                        st.text_area("Generated Cover Note:", value=st.session_state[cover_key], height=150)
    
    # Show recent applications
    st.header("Recent Applications")
    try:
        if os.path.exists("data/applications.csv"):
            df = pd.read_csv("data/applications.csv")
            if not df.empty:
                df = df.sort_values(by="date", ascending=False).head(10)  # Show last 10
                st.dataframe(df)
            else:
                st.info("No applications logged yet.")
        else:
            st.info("No applications logged yet.")
    except Exception as e:
                st.error(f"Error loading applications: {str(e)}")


if __name__ == "__main__":
    main()