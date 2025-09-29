from doyenv import load_dotenv
import os

load_dotenv()

api_key = os.environ.get("OPEN_API_KEY")

if not api_key:
    raise ValueError("API key not found. Please set the OPEN_API_KEY environment variable.")    