import os
import json
from pathlib import Path
from functools import lru_cache
from dotenv import load_dotenv
from groq import Groq
from langfuse import observe, get_client

try:
    from src.metrics import measure_llm_call
except ModuleNotFoundError:
    from metrics import measure_llm_call

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

@lru_cache(maxsize=1)
def get_groq_client():
    """Initialize the Groq client only when an API call is needed."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from .env")

    return Groq(api_key=api_key)

MODEL = "openai/gpt-oss-20b"

KNOWLEDGE_FILE = BASE_DIR / "data" / "helpdesk_knowledge.json"

knowledge = json.loads(
    KNOWLEDGE_FILE.read_text(encoding="utf-8-sig")
)


@observe(as_type="retriever")
def retrieve_context(question: str) -> str:
    """Retrieve relevant helpdesk knowledge using meaningful keywords."""
    import re

    stopwords = {
        "a", "an", "the", "is", "are", "was", "were",
        "what", "how", "can", "does", "do", "i", "we",
        "you", "my", "our", "your", "and", "or", "to",
        "of", "in", "on", "for", "using", "which",
        "this", "that", "it", "company"
    }

    question_words = set(
        re.findall(r"\b[a-z0-9]+\b", question.lower())
    ) - stopwords

    matches = []

    for item in knowledge:
        searchable_text = (
            item["topic"] + " " + item["content"]
        ).lower()

        knowledge_words = set(
            re.findall(r"\b[a-z0-9]+\b", searchable_text)
        )

        if question_words.intersection(knowledge_words):
            matches.append(item)

    return "\n".join(
        f"{item['topic']}: {item['content']}"
        for item in matches
    )


@observe(as_type="chain")
def ask_helpdesk(question: str) -> dict:
    """Answer a helpdesk question and measure API usage."""
    context = retrieve_context(question)

    if not context:
        return {
            "answer": "This information is not available in the helpdesk knowledge base.",
            "source": "Not found",
            "confidence": "Low",
            "metrics": None
        }

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful employee helpdesk assistant. "
                "Answer using only the supplied knowledge base context. "
                "If the context does not contain the answer, say that "
                "the information is not available in the knowledge base. "
                "Do not invent policies or procedures."
            )
        },
        {
            "role": "user",
            "content": (
                f"Knowledge base context:\n{context}\n\n"
                f"Employee question: {question}"
            )
        }
    ]

    metrics = measure_llm_call(
    client=get_groq_client(),
    model=MODEL,
    messages=messages
)

    return {
        "answer": metrics["answer"],
        "source": context,
        "confidence": "High",
        "metrics": metrics
    }


if __name__ == "__main__":
    question = input("Enter your helpdesk question: ")
    result = ask_helpdesk(question)

    print("\n========== HELPDESK AGENT ==========")
    print("Question:", question)
    print("Answer:", result["answer"])
    print("Source:", result["source"])
    print("Confidence:", result["confidence"])

    if result["metrics"]:
        print("\n========== PERFORMANCE METRICS ==========")
        print("Model:", result["metrics"]["model"])
        print("Input tokens:", result["metrics"]["input_tokens"])
        print("Output tokens:", result["metrics"]["output_tokens"])
        print("Total tokens:", result["metrics"]["total_tokens"])
        print("Latency:", result["metrics"]["latency_seconds"], "seconds")
        print("Estimated cost: $", result["metrics"]["estimated_cost_usd"])

    get_client().flush()
