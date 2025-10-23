# TARGET_FILE: src/tracker.py
import pandas as pd
from datetime import datetime
import os
from typing import Optional


def log_application(company: str, role: str, status: str = "Applied") -> None:
    """
    Log an application to the applications CSV file.
    
    Args:
        company (str): Name of the company
        role (str): Job role title
        status (str): Application status (default: "Applied")
    """
    csv_path = "data/applications.csv"
    
    # Create the data directory if it doesn't exist
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    
    # Create a new entry
    new_entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "company": company,
        "role": role,
        "status": status
    }
    
    # Check if CSV exists
    if os.path.exists(csv_path):
        # Load existing data
        df = pd.read_csv(csv_path)
        # Append new entry
        df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
    else:
        # Create new DataFrame with the entry
        df = pd.DataFrame([new_entry])
    
    # Save back to CSV
    df.to_csv(csv_path, index=False)