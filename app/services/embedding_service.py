
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-2")
DIMENSIONS = int(os.getenv("EMBEDDING_DIMENSIONS", "1536"))

if not API_KEY:
    raise ValueError("GEMINI_API_KEY missing in .env")

client = genai.Client(api_key=API_KEY)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    contents = [
        types.Content(
            parts=[types.Part.from_text(text=text)]
        )
        for text in texts
    ]

    response = client.models.embed_content(
        model=MODEL,
        contents=contents,
        config=types.EmbedContentConfig(
            output_dimensionality=DIMENSIONS
        )
    )

    embeddings = [
        item.values for item in response.embeddings
    ]

    if len(embeddings) != len(texts):
        raise ValueError("Embedding count does not match input count")

    if any(len(vector) != DIMENSIONS for vector in embeddings):
        raise ValueError("Unexpected embedding dimensions")

    return embeddings
