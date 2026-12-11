
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get Gemini API Key
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Please check your .env file."
    )

# Create Gemini client
client = genai.Client(api_key=API_KEY)

# Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"


def generate_response(prompt):
    """Generate a response using Gemini AI."""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text
