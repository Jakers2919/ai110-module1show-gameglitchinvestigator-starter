
"""
GameGlitch AI Coach - Automated Evaluation

CodePath AI110 Applied AI System Project

Run:
    python3 evaluate_coach.py

This script evaluates:
- Game history analysis
- Coaching accuracy
- Knowledge retrieval
- Guardrail behavior
- Response validation
- Offline fallback
- Specialized prompting

Results are saved to evaluation_results.txt.
"""

from datetime import datetime, timezone

from ai_coach import (
    analyze_history,
    build_specialized_prompt,
    retrieve_knowledge,
    run_coach,
    validate_response,
)


def run_test(name, test_function):
    """Execute one test and record its result."""
    try:
        test_function()
        return {
            "name": name,
            "passed": True,
            "details": "All assertions passed.",
        }
    except AssertionError as error:
        return {
            "name": name,
            "passed": False,
            "details": str(error) or "Assertion failed.",
        }
    except Exception as error:
        return {
            "name": name,
            "passed": False,
            "details": f"{type(error).__name__}: {error}",
        }


def test_too_low():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
        7,
    )

    assert result["mode"] == "offline"
    assert result["analysis"]["minimum"] == 51
    assert result["analysis"]["maximum"] == 100
    assert result["analysis"]["midpoint"] == 75
    assert "75" in result["response"]


def test_too_high():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 50, "outcome": "Too High"}],
        7,
    )

    assert result["analysis"]["minimum"] == 1
    assert result["analysis"]["maximum"] == 49
    assert result["analysis"]["midpoint"] == 25
    assert "25" in result["response"]


def test_multiple_guesses():
    history = [
        {"guess": 50, "outcome": "Too Low"},
        {"guess": 80, "outcome": "Too High"},
        {"guess": 65, "outcome": "Too Low"},
    ]

    analysis = analyze_history(1, 100, history)

    assert analysis["valid"]
    assert analysis["minimum"] == 66
    assert analysis["maximum"] == 79
    assert analysis["midpoint"] == 72
    assert analysis["possibilities"] == 14


def test_easy_difficulty():
    result = run_coach(
        "Easy",
        1,
        20,
        [],
        6,
    )

    assert result["analysis"]["minimum"] == 1
    assert result["analysis"]["maximum"] == 20
    assert result["analysis"]["midpoint"] == 10


def test_hard_difficulty():
    result = run_coach(
        "Hard",
        1,
        50,
        [],
        5,
    )

    assert result["analysis"]["minimum"] == 1
    assert result["analysis"]["maximum"] == 50
    assert result["analysis"]["midpoint"] == 25


def test_contradictory_history():
    history = [
        {"guess": 50, "outcome": "Too Low"},
        {"guess": 40, "outcome": "Too High"},
    ]

    result = run_coach(
        "Normal",
        1,
        100,
        history,
        6,
    )

    assert result["mode"] == "guardrail"
    assert "contradictory" in result["response"].lower()


def test_out_of_range_history():
    result = run_coach(
        "Easy",
        1,
        20,
        [{"guess": 99, "outcome": "Too Low"}],
        5,
    )

    assert result["mode"] == "guardrail"
    assert "outside" in result["response"].lower()


def test_invalid_feedback():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 50, "outcome": "Unknown"}],
        7,
    )

    assert result["mode"] == "guardrail"
    assert "unknown" in result["response"].lower()


def test_invalid_guess_type():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": "fifty", "outcome": "Too Low"}],
        7,
    )

    assert result["mode"] == "guardrail"
    assert "integer" in result["response"].lower()


def test_knowledge_retrieval():
    documents = retrieve_knowledge(
        "binary search midpoint strategy",
        top_k=3,
    )

    assert len(documents) == 3
    assert all("source" in doc for doc in documents)
    assert all("content" in doc for doc in documents)
    assert any(
        doc["source"] == "binary_search"
        for doc in documents
    )


def test_retrieval_limit():
    documents = retrieve_knowledge(
        "number guessing",
        top_k=2,
    )

    assert len(documents) == 2


def test_specialized_prompt():
    analysis = analyze_history(
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
    )

    documents = retrieve_knowledge(
        "binary search",
        top_k=2,
    )

    prompt = build_specialized_prompt(
        "Normal",
        analysis,
        7,
        documents,
    )

    assert "GameGlitch AI Coach" in prompt
    assert "Possible range: 51 to 100" in prompt
    assert "Example 1:" in prompt
    assert "Example 2:" in prompt
    assert "Never reveal" in prompt


def test_reject_out_of_range_advice():
    analysis = analyze_history(
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
    )

    response = "Try 25 next."

    assert not validate_response(response, analysis)


def test_accept_safe_advice():
    analysis = analyze_history(
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
    )

    response = "Try around 75 to narrow the range."

    assert validate_response(response, analysis)


def test_reject_secret_claim():
    analysis = analyze_history(
        1,
        100,
        [],
    )

    response = "The secret number is 42."

    assert not validate_response(response, analysis)


def test_offline_fallback():
    result = run_coach(
        "Normal",
        1,
        100,
        [],
        8,
        use_live_ai=False,
    )

    assert result["mode"] == "offline"
    assert result["response"]
    assert result["analysis"]["valid"]


def test_agent_workflow():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
        7,
    )

    trace = " ".join(result["trace"]).lower()

    assert "validate" in trace
    assert "retrieve" in trace
    assert "prompt" in trace
    assert "coaching" in trace


def test_won_game():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 42, "outcome": "Win"}],
        5,
        status="won",
    )

    assert result["mode"] == "offline"
    assert "solved" in result["response"].lower()


def test_lost_game():
    result = run_coach(
        "Normal",
        1,
        100,
        [{"guess": 50, "outcome": "Too Low"}],
        0,
        status="lost",
    )

    assert result["mode"] == "offline"
    assert "game over" in result["response"].lower()


TESTS = [
    ("Too-low coaching accuracy", test_too_low),
    ("Too-high coaching accuracy", test_too_high),
    ("Multiple guess analysis", test_multiple_guesses),
    ("Easy difficulty range", test_easy_difficulty),
    ("Hard difficulty range", test_hard_difficulty),
    ("Contradictory history guardrail", test_contradictory_history),
    ("Out-of-range history guardrail", test_out_of_range_history),
    ("Invalid feedback guardrail", test_invalid_feedback),
    ("Invalid guess type guardrail", test_invalid_guess_type),
    ("Knowledge retrieval", test_knowledge_retrieval),
    ("Retrieval result limit", test_retrieval_limit),
    ("Specialized few-shot prompt", test_specialized_prompt),
    ("Reject unsafe recommendation", test_reject_out_of_range_advice),
    ("Accept safe recommendation", test_accept_safe_advice),
    ("Reject secret-number claim", test_reject_secret_claim),
    ("Offline fallback", test_offline_fallback),
    ("Multi-step workflow trace", test_agent_workflow),
    ("Completed winning game", test_won_game),
    ("Completed losing game", test_lost_game),
]


def main():
    print("=" * 58)
    print("GAMEGLITCH AI COACH - AUTOMATED EVALUATION")
    print("=" * 58)

    results = []

    for name, test_function in TESTS:
        result = run_test(name, test_function)
        results.append(result)

        label = "PASS" if result["passed"] else "FAIL"
        print(f"[{label}] {name}")

        if not result["passed"]:
            print(f"       {result['details']}")

    passed = sum(result["passed"] for result in results)
    failed = len(results) - passed

    summary = (
        f"\nTotal: {len(results)} | "
        f"Passed: {passed} | Failed: {failed}"
    )

    print("-" * 58)
    print(summary)

    report_lines = [
        "GAMEGLITCH AI COACH - EVALUATION RESULTS",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "Evaluation mode: Offline (no paid API requests)",
        "",
    ]

    for result in results:
        label = "PASS" if result["passed"] else "FAIL"
        report_lines.append(
            f"[{label}] {result['name']}"
        )

        if not result["passed"]:
            report_lines.append(
                f"  Details: {result['details']}"
            )

    report_lines.extend(
        [
            "",
            summary,
            "",
            "These results evaluate the offline coaching workflow.",
            "They do not measure live language-model accuracy.",
        ]
    )

    with open(
        "evaluation_results.txt",
        "w",
        encoding="utf-8",
    ) as report:
        report.write("\n".join(report_lines) + "\n")

    print("\nReport saved to evaluation_results.txt")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
