import os
from dotenv import load_dotenv

load_dotenv()

PYTHON_API_PORT = int(os.getenv("PYTHON_API_PORT", "8000"))
LLM_API_KEY = os.getenv("LLM_API_KEY")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:5000")
