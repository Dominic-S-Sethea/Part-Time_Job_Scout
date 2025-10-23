# TARGET_FILE: inject_from_clipboard.py
import pyperclip
import os
import re
from pathlib import Path

def extract_code_and_filename(clipboard_content):
    """
    Extract code and target filename from clipboard content.
    Handles multiple formats:
    1. ```python [code] # TARGET_FILE: [filename]
    2. [code] # TARGET_FILE: [filename]
    
    Args:
        clipboard_content (str): Content from clipboard
        
    Returns:
        tuple: (filename, code) or (None, None) if not found
    """
    # Look for the TARGET_FILE directive
    target_file_pattern = r'# TARGET_FILE:\s*(.+)'
    match = re.search(target_file_pattern, clipboard_content)
    
    if not match:
        return None, None
    
    filename = match.group(1).strip()
    
    # First, try to extract code between ```python and # TARGET_FILE
    code_pattern = r'```python\s*\n(.*?)(?=\n# TARGET_FILE:|\Z)'
    code_match = re.search(code_pattern, clipboard_content, re.DOTALL)
    
    if code_match:
        code = code_match.group(1)
        # Remove any trailing whitespace
        code = code.rstrip()
    else:
        # If no code block found, try to extract everything before # TARGET_FILE
        parts = re.split(r'\n# TARGET_FILE:', clipboard_content, maxsplit=1)
        if len(parts) > 0:
            code = parts[0].strip()
            # If it starts with ```python, remove it
            if code.startswith('```python'):
                code = code[10:].strip()  # Remove '```python'
            # Remove closing ``` if it exists
            if code.endswith('```'):
                code = code[:-3].rstrip()
        else:
            code = ""
    
    return filename, code

def inject_code(filename, code):
    """
    Write the extracted code to the specified file.
    
    Args:
        filename (str): Target filename
        code (str): Code content to write
    """
    # Create directory if it doesn't exist
    directory = os.path.dirname(filename)
    if directory:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Write the code to the file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(code)
    
    print(f"✅ Code successfully injected into: {filename}")

def main():
    # Get content from clipboard
    clipboard_content = pyperclip.paste()
    
    if not clipboard_content:
        print("❌ Clipboard is empty. Please copy code with # TARGET_FILE directive first.")
        return
    
    # Extract filename and code
    filename, code = extract_code_and_filename(clipboard_content)
    
    if not filename:
        print("❌ Could not find # TARGET_FILE directive in clipboard content.")
        print("Make sure your clipboard contains '# TARGET_FILE: <filename>' after the code.")
        print("Format should be: ```python [code] # TARGET_FILE: [filename]")
        return
    
    if not code:
        print("❌ No code found before the # TARGET_FILE directive.")
        return
    
    # Inject the code
    inject_code(filename, code)

if __name__ == "__main__":
    main()