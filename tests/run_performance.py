
import json
import sys
import statistics
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.agent import ask_helpdesk


QUESTIONS = [
    "How can an employee submit a support ticket?",
    "What does ticket priority indicate?",
    "What does In Progress status mean?",
    "Which ticket categories are available?",
    "Can employees track a ticket using its ID?"
]


def main():
    results = []

    print("\n========== PERFORMANCE EVALUATION ==========")

    for index, question in enumerate(QUESTIONS, start=1):
        print(f"\nRunning PERF{index:03d}: {question}")

        result = ask_helpdesk(question)
        metrics = result["metrics"]

        if metrics is None:
            print("No API call was made.")
            continue

        record = {
            "id": f"PERF{index:03d}",
            "question": question,
            "input_tokens": metrics["input_tokens"],
            "output_tokens": metrics["output_tokens"],
            "total_tokens": metrics["total_tokens"],
            "latency_seconds": metrics["latency_seconds"],
            "estimated_cost_usd": metrics["estimated_cost_usd"]
        }

        results.append(record)

        print("Input tokens:", record["input_tokens"])
        print("Output tokens:", record["output_tokens"])
        print("Latency:", record["latency_seconds"], "seconds")
        print("Estimated cost: $", record["estimated_cost_usd"])

    if results:
        latencies = [r["latency_seconds"] for r in results]

        report = {
            "total_api_calls": len(results),
            "total_input_tokens": sum(r["input_tokens"] for r in results),
            "total_output_tokens": sum(r["output_tokens"] for r in results),
            "total_tokens": sum(r["total_tokens"] for r in results),
            "average_latency_seconds": round(
                statistics.mean(latencies), 4
            ),
            "p95_latency_seconds": round(
                statistics.quantiles(
                    latencies, n=100, method="inclusive"
                )[94], 4
            ) if len(latencies) > 1 else round(latencies[0], 4),
            "total_estimated_cost_usd": round(
                sum(r["estimated_cost_usd"] for r in results), 8
            ),
            "results": results
        }

        output_file = BASE_DIR / "reports" / "performance_results.json"
        output_file.parent.mkdir(exist_ok=True)

        output_file.write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        print("\n========== PERFORMANCE SUMMARY ==========")
        print("API calls:", report["total_api_calls"])
        print("Total tokens:", report["total_tokens"])
        print("Average latency:", report["average_latency_seconds"], "seconds")
        print("P95 latency:", report["p95_latency_seconds"], "seconds")
        print("Total estimated cost: $", report["total_estimated_cost_usd"])
        print("Report saved:", output_file)


if __name__ == "__main__":
    main()
