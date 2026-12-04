
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"


def load_json(filename):
    with open(REPORTS_DIR / filename, "r", encoding="utf-8") as file:
        return json.load(file)


def generate_summary():
    evaluation = load_json("evaluation_results.json")
    performance = load_json("performance_results.json")

    summary = {
        "project": "Helpdesk Agent",
        "evaluation": {
            "total_cases": evaluation["total_cases"],
            "passed": evaluation["passed"],
            "failed": evaluation["failed"],
            "success_rate": evaluation["success_rate"]
        },
        "performance": {
            "api_calls": performance["total_api_calls"],
            "input_tokens": performance["total_input_tokens"],
            "output_tokens": performance["total_output_tokens"],
            "total_tokens": performance["total_tokens"],
            "average_latency_seconds": performance["average_latency_seconds"],
            "p95_latency_seconds": performance["p95_latency_seconds"],
            "total_estimated_cost_usd": performance["total_estimated_cost_usd"]
        }
    }

    output_file = REPORTS_DIR / "project_summary.json"

    output_file.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    print("Project summary generated successfully.")
    print("Saved to:", output_file)
    print(json.dumps(summary, indent=4))


if __name__ == "__main__":
    generate_summary()
