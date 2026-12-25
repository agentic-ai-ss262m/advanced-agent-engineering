import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def create_embedding(text):
    response = client.embeddings.create(model=os.getenv("EMBED_MODEL"), input=text)
    return response.data[0].embedding


def embed_chunks(chunks):
    embedded_chunks = []

    for chunk in chunks:
        embedded_chunk = create_embedding(chunk["text"])

        embedded_chunks.append(
            {
                "text": chunk["text"],
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"],
                "embedding": embedded_chunk,
            }
        )
    return embedded_chunks
