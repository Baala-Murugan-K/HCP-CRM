import os
from langchain_groq import ChatGroq

# Model per task spec. llama-3.3-70b-versatile can be swapped in via env var if needed.
GROQ_MODEL = os.getenv("GROQ_MODEL", "gemma2-9b-it")


def get_llm():
    return ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.3,
    )
