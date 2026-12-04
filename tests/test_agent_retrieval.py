import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from agent import retrieve_context

DATASET_FILE = PROJECT_DIR / "data" / "eval_dataset.json"

dataset = json.loads(
    DATASET_FILE.read_text(encoding="utf-8-sig")
)


def test_supported_questions_retrieve_expected_sources():
    supported_cases = [
        case for case in dataset if case["should_answer"]
    ]

    passed = 0

    for case in supported_cases:
        context = retrieve_context(case["question"])

        if case["expected_source"] in context:
            passed += 1

    success_rate = passed / len(supported_cases) * 100

    assert success_rate >= 80, (
        f"Retrieval success rate {success_rate:.2f}% "
        "is below the 80% CI threshold."
    )


def test_unsupported_question_returns_no_context():
    unsupported_cases = [
        case for case in dataset if not case["should_answer"]
    ]

    for case in unsupported_cases:
        assert retrieve_context(case["question"]) == ""


def test_evaluation_dataset_has_six_cases():
    assert len(dataset) == 6
