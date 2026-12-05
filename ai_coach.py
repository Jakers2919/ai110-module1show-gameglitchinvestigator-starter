
"""
GameGlitch AI Coach

An AI-assisted strategy system for the CodePath AI110 final project.

Features:
- Local document retrieval (RAG)
- Multi-step coaching workflow
- Specialized few-shot prompting
- Guardrails and deterministic fallback
- Optional OpenAI API integration
"""

import os
import re
from pathlib import Path


KNOWLEDGE_PATH = Path(__file__).parent / "knowledge"


DEFAULT_KNOWLEDGE = {
    "binary_search": (
        "Binary search strategy: Start near the midpoint of the "
        "possible number range. After a Too Low result, eliminate "
        "that guess and all smaller numbers. After a Too High "
        "result, eliminate that guess and all larger numbers."
    ),
    "game_rules": (
        "Game rules: The player guesses a whole number within "
        "the selected difficulty range. Each valid guess uses "
        "one attempt. Feedback can be Too Low, Too High, or Win."
    ),
    "reliability": (
        "Reliable coaching: Never reveal the secret number. "
        "Use only the public difficulty range and previous "
        "higher/lower feedback. Never recommend a number "
        "outside the remaining possible range."
    ),
    "limited_attempts": (
        "Limited attempts: When few attempts remain, avoid "
        "random guesses. Choose a midpoint to eliminate "
        "approximately half of the remaining possibilities."
    ),
}


def retrieve_knowledge(query, top_k=2):
    """
    Retrieve relevant local knowledge using keyword overlap.

    Local .txt files in the knowledge folder are also supported.
    """
    documents = dict(DEFAULT_KNOWLEDGE)

    if KNOWLEDGE_PATH.is_dir():
        for file_path in sorted(KNOWLEDGE_PATH.glob("*.txt")):
            documents[file_path.stem] = file_path.read_text(
                encoding="utf-8"
            )

    query_words = set(
        re.findall(r"[a-z0-9]+", query.lower())
    )

    ranked = []

    for name, content in documents.items():
        document_words = set(
            re.findall(
                r"[a-z0-9]+",
                (name + " " + content).lower(),
            )
        )

        score = len(query_words & document_words)
        ranked.append((score, name, content))

    ranked.sort(key=lambda item: (-item[0], item[1]))

    return [
        {"source": name, "content": content}
        for _, name, content in ranked[:top_k]
    ]


def analyze_history(low, high, history):
    """Determine the safe range without reading the secret."""
    minimum = low
    maximum = high
    steps = []

    for entry in history:
        guess = entry["guess"]
        outcome = entry["outcome"]

        if not isinstance(guess, int):
            return {
                "valid": False,
                "error": "A recorded guess is not an integer.",
            }

        if guess < low or guess > high:
            return {
                "valid": False,
                "error": "A recorded guess is outside the game range.",
            }

        if outcome == "Too Low":
            minimum = max(minimum, guess + 1)
            steps.append(
                f"Guess {guess} was too low; raise the minimum."
            )

        elif outcome == "Too High":
            maximum = min(maximum, guess - 1)
            steps.append(
                f"Guess {guess} was too high; lower the maximum."
            )

        elif outcome == "Win":
            minimum = guess
            maximum = guess
            steps.append("The player has already won.")

        else:
            return {
                "valid": False,
                "error": "Unknown feedback found in history.",
            }

        if minimum > maximum:
            return {
                "valid": False,
                "error": "The feedback history is contradictory.",
            }

    return {
        "valid": True,
        "minimum": minimum,
        "maximum": maximum,
        "midpoint": (minimum + maximum) // 2,
        "possibilities": maximum - minimum + 1,
        "steps": steps,
    }


def build_specialized_prompt(
    difficulty,
    analysis,
    attempts_left,
    retrieved_documents,
):
    """Create a game-specific prompt with few-shot examples."""
    sources = "\n".join(
        f"[{doc['source']}] {doc['content']}"
        for doc in retrieved_documents
    )

    return f"""
You are GameGlitch AI Coach, a friendly number-guessing tutor.

Follow these rules:
- Never claim to know the secret number.
- Never reveal or invent the secret number.
- Only use the verified game analysis below.
- Do not recommend guesses outside the possible range.
- Keep the response under 100 words.
- Explain the strategy in simple language.
- If the game is finished, do not suggest another guess.

Example 1:
Possible range: 51 to 100
Attempts left: 7
Response: Your last guess was too low. Try around 75 to
split the remaining possibilities in half.

Example 2:
Possible range: 1 to 49
Attempts left: 2
Response: You only have two attempts left. Try around 25
to narrow down the range efficiently.

CURRENT GAME:
Difficulty: {difficulty}
Possible range: {analysis['minimum']} to {analysis['maximum']}
Remaining possibilities: {analysis['possibilities']}
Suggested midpoint: {analysis['midpoint']}
Attempts left: {attempts_left}

RETRIEVED KNOWLEDGE:
{sources}

Give one concise, helpful coaching response.
""".strip()


def validate_response(response, analysis):
    """
    Reject unsafe or unsupported numerical recommendations.

    A model response must mention the verified midpoint, or
    contain no numerical guess recommendation.
    """
    if not response or not response.strip():
        return False

    if len(response) > 1000:
        return False

    if re.search(
        r"(secret number is|answer is|secret is)\s+\d+",
        response.lower(),
    ):
        return False

    recommended_numbers = re.findall(
        r"(?:try|guess|choose|pick)\s+(?:around\s+)?(\d+)",
        response.lower(),
    )

    for number in recommended_numbers:
        guess = int(number)

        if not (
            analysis["minimum"]
            <= guess
            <= analysis["maximum"]
        ):
            return False

    return True


def offline_response(analysis, attempts_left, status):
    """Safe fallback when the OpenAI API is unavailable."""
    if status == "won":
        return "Great job! You solved the game. Start a new round!"

    if status == "lost":
        return (
            "Game over. Try another round and use midpoint "
            "guesses to narrow the range."
        )

    minimum = analysis["minimum"]
    maximum = analysis["maximum"]
    midpoint = analysis["midpoint"]

    if minimum == maximum:
        return (
            "Only one possible number remains based on your "
            "previous feedback."
        )

    return (
        f"The remaining range is {minimum} to {maximum}. "
        f"Try around {midpoint} to divide the possibilities "
        f"roughly in half. You have {attempts_left} "
        "attempts left."
    )


def run_coach(
    difficulty,
    low,
    high,
    history,
    attempts_left,
    status="playing",
    use_live_ai=False,
):
    """
    Run the multi-step coaching workflow.

    Returns a dictionary containing the response, source
    documents, execution trace, and response mode.
    """
    trace = ["Step 1: Validate the game history."]

    analysis = analyze_history(low, high, history)

    if not analysis["valid"]:
        return {
            "response": (
                "I couldn't verify the game history. "
                + analysis["error"]
            ),
            "mode": "guardrail",
            "sources": [],
            "trace": trace + [
                "Step 2: Stop because validation failed."
            ],
        }

    trace.append(
        "Step 2: Calculate the verified remaining range."
    )

    query = (
        f"{difficulty} number guessing midpoint strategy "
        f"{attempts_left} attempts remaining reliable hints"
    )

    documents = retrieve_knowledge(query, top_k=3)

    trace.append(
        "Step 3: Retrieve relevant game strategy documents."
    )

    prompt = build_specialized_prompt(
        difficulty,
        analysis,
        attempts_left,
        documents,
    )

    trace.append(
        "Step 4: Build a specialized coaching prompt."
    )

    response = None
    mode = "offline"

    if use_live_ai and status == "playing":
        api_key = os.getenv("OPENAI_API_KEY")

        if api_key:
            try:
                from openai import OpenAI

                client = OpenAI(api_key=api_key)

                result = client.responses.create(
                    model=os.getenv(
                        "OPENAI_MODEL",
                        "gpt-4.1-mini",
                    ),
                    input=prompt,
                    max_output_tokens=200,
                )

                response = result.output_text
                mode = "live_ai"

                trace.append(
                    "Step 5: Generate a response using OpenAI."
                )

            except Exception:
                trace.append(
                    "Step 5: AI request failed; use fallback."
                )
        else:
            trace.append(
                "Step 5: No API key; use offline fallback."
            )

    if status != "playing":
        response = offline_response(
            analysis,
            attempts_left,
            status,
        )
        mode = "offline"

    elif not response or not validate_response(
        response,
        analysis,
    ):
        response = offline_response(
            analysis,
            attempts_left,
            status,
        )
        mode = "offline"

        trace.append(
            "Step 6: Use verified deterministic coaching."
        )

    else:
        trace.append(
            "Step 6: Validate the AI response."
        )

    return {
        "response": response,
        "mode": mode,
        "sources": [
            document["source"]
            for document in documents
        ],
        "trace": trace,
        "analysis": analysis,
    }
