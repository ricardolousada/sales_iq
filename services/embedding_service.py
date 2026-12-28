
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)


def generate_embedding(text: str) -> list[float]:
    """
    Generate an embedding vector for a text input.
    """

    if not text or not text.strip():
        raise ValueError("Cannot generate an embedding for empty text.")

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )

    return response.data[0].embedding


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for multiple text chunks in one API request.
    """

    if not texts:
        raise ValueError("Cannot generate embeddings for an empty list.")

    if any(not text.strip() for text in texts):
        raise ValueError("The input contains empty text.")

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )

    # Sort by index to preserve the original chunk order
    sorted_embeddings = sorted(
        response.data,
        key=lambda item: item.index
    )

    return [item.embedding for item in sorted_embeddings]
