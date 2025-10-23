# TARGET_FILE: run_app.py
import streamlit.web.bootstrap
import sys
import os

def run_streamlit_app():
    # Set environment variable to disable file watcher
    os.environ['STREAMLIT_SERVER_FILE_WATCHER_TYPE'] = 'none'
    
    # Path to your app
    app_path = os.path.join(os.getcwd(), 'app.py')
    
    # Run the app
    sys.argv = ['streamlit', 'run', app_path]
    from streamlit.web import cli
    cli.main()

if __name__ == "__main__":
    run_streamlit_app()