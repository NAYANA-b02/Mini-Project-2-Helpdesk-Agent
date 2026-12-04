
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"


def load_report(filename):
    path = REPORTS_DIR / filename
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def display_dashboard():
    evaluation = load_report("evaluation_results.json")
    performance = load_report("performance_results.json")

    print("\n" + "=" * 55)
    print("          HELPDESK AGENT PERFORMANCE DASHBOARD")
    print("=" * 55)

    print("\nEVALUATION METRICS")
    print("-" * 55)
    print("Total test cases :", evaluation["total_cases"])
    print("Passed           :", evaluation["passed"])
    print("Failed           :", evaluation["failed"])
    print("Success rate     :", f'{evaluation["success_rate"]:.2f}%')

    print("\nPERFORMANCE METRICS")
    print("-" * 55)
    print("API calls        :", performance["total_api_calls"])
    print("Input tokens     :", performance["total_input_tokens"])
    print("Output tokens    :", performance["total_output_tokens"])
    print("Total tokens     :", performance["total_tokens"])
    print(
        "Average latency  :",
        f'{performance["average_latency_seconds"]:.4f}',
        "seconds"
    )
    print(
        "P95 latency      :",
        f'{performance["p95_latency_seconds"]:.4f}',
        "seconds"
    )
    print(
        "Estimated cost   :",
        f'${performance["total_estimated_cost_usd"]:.8f}'
    )

    print("\nINDIVIDUAL API CALLS")
    print("-" * 55)

    for item in performance["results"]:
        print(
            f'{item["id"]}: '
            f'{item["latency_seconds"]:.4f} seconds | '
            f'{item["total_tokens"]} tokens | '
            f'${item["estimated_cost_usd"]:.8f}'
        )

    print("\n" + "=" * 55)


if __name__ == "__main__":
    display_dashboard()
