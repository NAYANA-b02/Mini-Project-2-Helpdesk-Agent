import time
from groq import Groq


INPUT_PRICE_PER_MILLION = 0.17
OUTPUT_PRICE_PER_MILLION = 0.36


def measure_llm_call(client: Groq, model: str, messages: list) -> dict:
    """Measure latency, token usage, and estimated API cost."""

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_completion_tokens=200
    )

    latency = time.perf_counter() - start_time

    usage = response.usage
    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens

    estimated_cost = (
        input_tokens * INPUT_PRICE_PER_MILLION
        + output_tokens * OUTPUT_PRICE_PER_MILLION
    ) / 1_000_000

    return {
        "answer": response.choices[0].message.content,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "latency_seconds": round(latency, 4),
        "estimated_cost_usd": round(estimated_cost, 8)
    }
