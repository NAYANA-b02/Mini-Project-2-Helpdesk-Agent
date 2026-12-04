import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from agent import ask_helpdesk

DATASET_FILE = PROJECT_DIR / "data" / "eval_dataset.json"
REPORT_FILE = PROJECT_DIR / "reports" / "evaluation_results.json"

dataset = json.loads(
    DATASET_FILE.read_text(encoding="utf-8-sig")
)

results = []

print("\n========== HELPDESK AGENT EVALUATION ==========\n")

for case in dataset:
    print(f"Running {case['id']}: {case['question']}")

    response = ask_helpdesk(case["question"])

    answer = response["answer"]
    source = response["source"]

    answer_lower = answer.lower()

    keyword_checks = [
        keyword.lower() in answer_lower
        for keyword in case["expected_keywords"]
    ]

    keywords_passed = all(keyword_checks)

    if case["should_answer"]:
        source_passed = case["expected_source"] in source
        answer_passed = (
            source_passed
            and keywords_passed
            and "not available in the helpdesk knowledge base"
            not in answer_lower
        )
    else:
        source_passed = source == "Not found"
        answer_passed = (
            source_passed
            and "not available in the helpdesk knowledge base"
            in answer_lower
        )

    result = {
        "id": case["id"],
        "question": case["question"],
        "expected_source": case["expected_source"],
        "actual_source": source,
        "keyword_check": keywords_passed,
        "source_check": source_passed,
        "passed": answer_passed,
        "answer": answer
    }

    results.append(result)

    print("Expected source:", case["expected_source"])
    print("Source check:", "PASS" if source_passed else "FAIL")
    print("Keyword check:", "PASS" if keywords_passed else "FAIL")
    print("Result:", "PASS" if answer_passed else "FAIL")
    print("-" * 55)

total = len(results)
passed = sum(result["passed"] for result in results)
success_rate = (passed / total) * 100 if total else 0

report = {
    "total_cases": total,
    "passed": passed,
    "failed": total - passed,
    "success_rate": round(success_rate, 2),
    "results": results
}

REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("\n========== EVALUATION SUMMARY ==========")
print("Total cases:", total)
print("Passed:", passed)
print("Failed:", total - passed)
print(f"Success rate: {success_rate:.2f}%")
print("Report saved:", REPORT_FILE)
