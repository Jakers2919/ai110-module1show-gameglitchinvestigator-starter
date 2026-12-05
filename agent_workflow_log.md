
# GameGlitch AI Coach — Workflow Execution Log

## Purpose

This document records the multi-step coaching workflow implemented in
`ai_coach.py`.

The workflow validates game history, calculates the remaining possible
number range, retrieves strategy documents, prepares a specialized
prompt, and returns coaching advice.

The examples below are based on actual terminal tests.

## Test 1: Valid Game History

### Input

Difficulty: Normal

Number range: 1–100

Previous guess: 50

Feedback: Too Low

Attempts remaining: 7

### Command

```bash
python3 -c "from ai_coach import run_coach; result = run_coach('Normal', 1, 100, [{'guess': 50, 'outcome': 'Too Low'}], 7); print('Mode:', result['mode']); print('Response:', result['response']); print('Sources:', result['sources']); print('Workflow:', result['trace'])"
```

### Recorded Output

```text
Mode: offline
Response: The remaining range is 51 to 100. Try around 75 to divide the possibilities roughly in half. You have 7 attempts left.
Sources: ['binary_search', 'limited_attempts', 'reliability']
Workflow: ['Step 1: Validate the game history.', 'Step 2: Calculate the verified remaining range.', 'Step 3: Retrieve relevant game strategy documents.', 'Step 4: Build a specialized coaching prompt.', 'Step 6: Use verified deterministic coaching.']
```

### Execution Explanation

1. The application validated the player's guess history.
2. It calculated the remaining range as 51–100.
3. It retrieved relevant knowledge documents.
4. It constructed a specialized coaching prompt.
5. It selected offline coaching because live AI was not enabled.
6. It recommended approximately 75 as the midpoint.

The workflow did not use the hidden secret number.

## Test 2: Contradictory Game History

### Input

Difficulty: Normal

Number range: 1–100

Previous guesses:

- 50 — Too Low
- 40 — Too High

Attempts remaining: 6

These feedback values are contradictory because the secret number
cannot simultaneously be greater than 50 and less than 40.

### Command

```bash
python3 -c "from ai_coach import run_coach; r = run_coach('Normal', 1, 100, [{'guess': 50, 'outcome': 'Too Low'}, {'guess': 40, 'outcome': 'Too High'}], 6); print('Mode:', r['mode']); print('Response:', r['response']); print('Workflow:', r['trace'])"
```

### Recorded Output

```text
Mode: guardrail
Response: I couldn't verify the game history. The feedback history is contradictory.
Workflow: ['Step 1: Validate the game history.', 'Step 2: Stop because validation failed.']
```

### Execution Explanation

1. The application checked the previous guesses.
2. It detected contradictory feedback.
3. It stopped the coaching process.
4. It returned a guardrail message instead of recommending an invalid guess.

This demonstrates that the system can reject inconsistent input.

## Test 3: Knowledge Retrieval

### Query

Hard difficulty number range maximum attempts

### Recorded Retrieval Output

```text
RAG RETRIEVAL TEST
game_rules : GAMEGLITCH AI COACH KNOWLEDGE DOCUMENT: GAME RULES
binary_search : GAMEGLITCH AI COACH KNOWLEDGE DOCUMENT: BINARY SEARCH STRATEGY
reliability : Reliable coaching: Never reveal the secret number.
limited_attempts : Limited attempts: When few attempts remain, avoid random guesses.
```

The actual terminal output contained additional text from each
document. The lines above are shortened for readability.

### Interpretation

The retrieval system ranked `game_rules` first for a question
about difficulty settings.

This shows that the system can select relevant custom reference
material.

## Workflow Design

The coaching workflow follows these stages:

1. Input validation
2. Game-state analysis
3. Knowledge retrieval
4. Specialized prompt construction
5. Optional live language-model call
6. Response validation or deterministic fallback

The application records its executed stages in a trace.

This is a predefined multi-step workflow with retrieval and
conditional branching. It does not independently develop plans
or autonomously select new tools.

## Reliability Features

The system includes:

- Contradictory-history detection
- Input range validation
- Feedback validation
- Restricted coaching recommendations
- Offline fallback when live AI is unavailable
- Automated evaluation

## Evaluation Summary

The automated evaluation script `evaluate_coach.py`
produced the following recorded results:

```text
Total: 19 | Passed: 19 | Failed: 0
Report saved to evaluation_results.txt
```

These results cover predefined test cases for the implemented
coaching functions.

## Limitations

The tested workflow used offline mode.

Although the application prepares a specialized prompt and
supports an optional OpenAI API call, the live AI pathway has
not yet been evaluated.

The workflow trace represents actual application steps,
not hidden language-model reasoning.

## Conclusion

These tests demonstrate a working multi-step coaching system
that analyzes game history, retrieves knowledge, prepares
prompts, and applies reliability checks.

The workflow improves the original guessing game by adding
structured coaching and safeguards.
