from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app.main import app


def normalise(text: str) -> str:
    return re.sub(r"[^a-z0-9%.,]+", " ", text.lower())


def source_matches(actual_sources: list[dict[str, Any]], expected: dict[str, Any] | None) -> bool:
    if expected is None:
        return actual_sources == []

    return any(
        source["page"] == expected["page"]
        and source["type"] == expected["type"]
        and ("label" not in expected or source["label"] == expected["label"])
        for source in actual_sources
    )


def evaluate_case(client: TestClient, case: dict[str, Any]) -> dict[str, Any]:
    response = client.post("/ask", json={"question": case["question"]})
    if response.status_code != 200:
        return {
            **case,
            "passed": False,
            "answer_ok": False,
            "source_ok": False,
            "matched_terms": [],
            "answer": f"HTTP {response.status_code}: {response.text}",
            "sources": [],
        }

    payload = response.json()
    answer = normalise(payload["answer"])
    matched_terms = [
        term
        for term in case["expected_terms"]
        if normalise(term) in answer
    ]
    answer_ok = len(matched_terms) == len(case["expected_terms"])
    source_ok = source_matches(payload["sources"], case["source"])

    return {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_answer": case["expected_answer"],
        "passed": answer_ok and source_ok,
        "answer_ok": answer_ok,
        "source_ok": source_ok,
        "matched_terms": matched_terms,
        "expected_terms": case["expected_terms"],
        "answer": payload["answer"],
        "sources": payload["sources"],
    }


def summarise(results: list[dict[str, Any]]) -> dict[str, Any]:
    totals = {
        "total": len(results),
        "passed": sum(result["passed"] for result in results),
        "failed": sum(not result["passed"] for result in results),
    }
    categories = {}

    for category in sorted({result["category"] for result in results}):
        cases = [result for result in results if result["category"] == category]
        categories[category] = {
            "total": len(cases),
            "passed": sum(result["passed"] for result in cases),
        }

    return {"totals": totals, "by_category": categories, "results": results}


def main() -> int:
    cases = json.loads(
        (ROOT / "tests/evaluation_cases.json").read_text(encoding="utf-8")
    )

    with TestClient(app) as client:
        results = [evaluate_case(client, case) for case in cases]

    report = summarise(results)
    output = ROOT / "tests/evaluation_results.json"
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {"totals": report["totals"], "by_category": report["by_category"]},
            indent=2,
        )
    )

    for result in results:
        if not result["passed"]:
            print(
                f"FAIL {result['id']}: answer_ok={result['answer_ok']} "
                f"source_ok={result['source_ok']} "
                f"matched={result['matched_terms']}"
            )

    return 0 if report["totals"]["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
