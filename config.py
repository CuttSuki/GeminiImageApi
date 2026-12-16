import os
from pathlib import Path

from dotenv import load_dotenv


DEFAULT_PROMPT = "Describe this image in a concise, 2 - 3 sentences. If you cannot identify it, say it explicitly."
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
ENV_FILE = Path(__file__).with_name(".env")


def load_gemini_model() -> str:
    load_dotenv(ENV_FILE)
    return os.getenv("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL
