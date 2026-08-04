# backend/eval/rag_runner.py

import requests
import os

from rag.retriever import get_context

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/chat"
)

MODEL = "llama3:instruct"


def generate_response_for_eval(question: str, embedding_model: str, persist_directory: str):

    context, sources = get_context(
        question=question,
        embedding_model=embedding_model,
        persist_directory=persist_directory
    )

    prompt = f"""
You are a tax assistant.

Answer using the provided context.

If the answer cannot be found in the context,
say so clearly.

Context:
{context}

Question:
{question}
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0
            }
        },
        timeout=120
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]

    return {
        "response": answer,
        "sources": sources
    }