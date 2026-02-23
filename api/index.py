import os
import sys

# Add the backend directory to the sys.path so we can import from 'app'
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import create_app

# Create the flask app for Vercel
app = create_app("production")
