# TARGET_FILE: README.md
# Part-Time Job Scout Assistant

A local, privacy-respecting assistant to help you discover and evaluate part-time AI/ML or software roles. Built entirely for offline use with no data collection.

## Purpose
This tool helps you quickly assess how well job postings match your skills, generates cover notes, and tracks your applications—all stored locally on your machine. Designed for solo developers who value privacy and want to efficiently find part-time opportunities.

## Features
- **Safe Job Discovery**: Fetches part-time roles from public, bot-friendly sources (Wellfound RSS, GitHub Jobs JSON)
- **Portfolio-Aware Matching**: Boosts fit scores for roles that align with your shipped projects (e.g., Aetherizon Finance)
- **Local AI Processing**: Generates cover notes using local LLMs via Ollama (no cloud APIs)
- **Smart Filtering**: Detects and displays hours/week, filters by availability
- **Ranked Dashboard**: Shows jobs ranked by fit score with missing skills highlighted
- **Privacy-First**: All data stays on your machine; no external data collection
- **Manual Application**: Shows ranked opportunities for your manual review and application (no auto-apply)

## Prerequisites
- Python 3.10+
- Ollama installed and running
- Llama3.2:1b model: `ollama pull llama3.2:1b`

## How to Install Ollama on Windows
1. Go to: [https://ollama.com/download/OllamaSetup.exe](https://ollama.com/download/OllamaSetup.exe)
2. Download and run `OllamaSetup.exe`
3. Follow the installer (it will install Ollama and add it to your system PATH)
4. **Restart your terminal** (PowerShell/Anaconda Prompt) after installation
5. Verify installation: `ollama --version`
6. Pull the required model: `ollama pull llama3.2:1b`

## How to Run
1. Clone or download this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Ensure Ollama is running (`ollama serve` in another terminal if needed)
4. Run the app: `streamlit run app.py --server.fileWatcherType none`

## Usage
1. Click **"Fetch Latest Part-Time Jobs"** to pull from public feeds
2. Use the manual paste area for other sources
3. View jobs ranked by fit score in the dashboard
4. Use the slider to filter by maximum hours/week
5. For each job:
   - View the original posting
   - Generate a local cover note draft
   - Log the application to your CSV
6. All applications are stored in `data/applications.csv`

## Privacy
- All data is stored locally in the `data/` folder
- No external APIs or cloud services are used for core functionality
- No personal information is transmitted over the internet
- Only public, bot-friendly RSS/JSON feeds are accessed (no scraping)

## Architecture
- **Streamlit UI**: Clean, responsive dashboard
- **Pydantic Models**: Structured data validation
- **Sentence Transformers**: Semantic matching with `all-MiniLM-L6-v2`
- **Local LLM**: Cover note generation via Ollama
- **Pandas**: Application tracking

## Ethical Design
- No scraping of LinkedIn, Indeed, or Glassdoor
- No auto-application or form filling
- No cloud data storage
- All processing happens locally

![Job Scout Dashboard](screenshot.png)

## Portfolio Note
This project demonstrates applied AI, ethical system design, and practical problem-solving. It was built to solve a real personal need—finding part-time AI/ML roles—while maintaining privacy and control over the job search process.