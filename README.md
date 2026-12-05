
# 🎮 GameGlitch AI Coach

### A Number-Guessing Game with AI-Assisted Strategy and Reliability Checks

## Project Overview

GameGlitch AI Coach is an upgraded version of my original CodePath project, Game Glitch Investigator: The Impossible Guesser.

The original project was a broken number-guessing game built with Python and Streamlit. My first task was to debug the game, fix the logic, and make sure it worked correctly.

For Project 4, I expanded the game by adding an AI coaching system that analyzes previous guesses, calculates the remaining possible numbers, retrieves relevant strategy information, and recommends a logical next guess.

The goal is to help players improve their guessing strategy while demonstrating how AI features, retrieval, validation, and automated testing can work together.

## Original Project

The original game contained three main bugs:

1. Higher and lower feedback was incorrect.
2. The New Game button did not reset everything properly.
3. Guess history updated one guess late.

I used AI assistance in VS Code to help debug these problems.

I corrected the game logic, fixed the reset behavior, updated guess history, and organized the reusable functions in `logic_utils.py`.

The original game also included automated tests to verify the fixes.

## New Features for Project 4

### AI Coaching

Players can request advice based on their previous guesses.

The coach analyzes the feedback and calculates the remaining possible range.

It then recommends a midpoint to help eliminate approximately half of the remaining possibilities.

### Retrieval-Augmented Generation (RAG)

The project includes a keyword-based knowledge retrieval system.

The system uses built-in strategy entries and custom text documents:

- `knowledge/binary_search.txt`
- `knowledge/game_rules.txt`

These documents provide game rules, difficulty settings, guessing strategies, and worked examples.

Retrieved information is included in the prompt for the optional live AI model.

### Multi-Step Coaching Workflow

The coaching system follows a structured workflow:

1. Validate the player's game history.
2. Calculate the remaining possible number range.
3. Retrieve relevant knowledge documents.
4. Build a specialized coaching prompt.
5. Select live AI or offline coaching.
6. Validate generated advice when applicable.
7. Return the coaching response.

The application displays an execution trace so users can inspect the workflow.

### Specialized Prompting

The optional live AI integration uses a specialized prompt containing game information, retrieved documents, and few-shot examples.

These examples demonstrate how to respond to Too Low and Too High feedback.

No model weights were fine-tuned.

### Reliability and Guardrails

The coaching system checks for invalid inputs and contradictory game history.

It also includes response validation to reject certain unsafe recommendations.

When live AI is unavailable or disabled, the system uses verified deterministic coaching.

### Automated Evaluation

The project includes `evaluate_coach.py`, which tests coaching accuracy, difficulty settings, retrieval, prompting, guardrails, and fallback behavior.

The recorded evaluation passed all 19 predefined tests.

## Technologies Used

- Python
- Streamlit
- OpenAI API (optional)
- Pytest
- Markdown
- Mermaid diagrams

## Game Difficulty Settings

| Difficulty | Number Range | Maximum Attempts |
|---|---|---|
| Easy | 1–20 | 6 |
| Normal | 1–100 | 8 |
| Hard | 1–50 | 5 |

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Jakers2919/ai110-module1show-gameglitchinvestigator-starter.git
cd ai110-module1show-gameglitchinvestigator-starter
```


### 2. Install Dependencies

Make sure Python 3 is installed.

On macOS or Linux:

```bash
python3 -m pip install -r requirements.txt
```

On Windows:

```powershell
py -m pip install -r requirements.txt
```

If you plan to use the optional live AI feature, install the OpenAI Python package:

```bash
python3 -m pip install openai
```

On Windows, use `py -m pip install openai`.

### 3. Launch the Application

On macOS or Linux:

```bash
python3 -m streamlit run app.py
```

On Windows:

```powershell
py -m streamlit run app.py
```

Streamlit will display a local URL in the terminal.

Open that URL in your browser.

## How to Play

1. Open the application.
2. Select Easy, Normal, or Hard.
3. Enter a guess within the allowed number range.
4. Read the game's Too Low, Too High, or Win feedback.
5. Continue guessing until you win or run out of attempts.
6. Select the AI coaching option to receive a strategy recommendation.
7. Review the retrieved sources and workflow trace.
8. Select New Game to start again.

The Developer Debug Info section can be used to inspect the hidden number during testing.

## Example Inputs and Outputs

The following examples demonstrate the coaching backend using known game histories.

### Example 1: Guess Too Low

Input:

```text
Difficulty: Normal
Number range: 1–100
Guess: 50
Feedback: Too Low
Attempts remaining: 7
```

Recorded output:

```text
Mode: offline

The remaining range is 51 to 100.
Try around 75 to divide the possibilities roughly in half.
You have 7 attempts left.
```

### Example 2: Guess Too High

Input:

```text
Difficulty: Normal
Number range: 1–100
Guess: 50
Feedback: Too High
Attempts remaining: 7
```

Expected output:

```text
Remaining possible range: 1–49
Recommended midpoint: 25
```

### Example 3: Contradictory Feedback

Input:

```text
Difficulty: Normal
Number range: 1–100

Guess 1: 50 — Too Low
Guess 2: 40 — Too High

Attempts remaining: 6
```

Recorded output:

```text
Mode: guardrail

I couldn't verify the game history.
The feedback history is contradictory.
```

This example demonstrates how the guardrail stops the workflow when the history is impossible.

## Optional Live OpenAI Integration

The application can optionally use an OpenAI language model to generate coaching responses.

The default configured model is `gpt-4.1-mini`, unless the `OPENAI_MODEL` environment variable specifies another model.

To enable the live feature, set the `OPENAI_API_KEY` environment variable.

On macOS or Linux:

```bash
export OPENAI_API_KEY="your_api_key_here"
python3 -m streamlit run app.py
```

On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="your_api_key_here"
py -m streamlit run app.py
```

Then enable the live AI option in the application sidebar.

An API key is not required for offline coaching.

OpenAI API usage may incur charges.

Never commit an API key to GitHub.

**Note:** The live AI pathway is implemented but has not yet been tested with an API key.

## Testing

### Original Game Tests

Run:

```bash
python3 -m pytest -q
```

Previously recorded result:

```text
9 passed
```

### AI Coach Evaluation

Run:

```bash
python3 evaluate_coach.py
```

Recorded result:

```text
Total: 19 | Passed: 19 | Failed: 0
Report saved to evaluation_results.txt
```

The evaluation includes:

- Too Low and Too High coaching
- Multiple-guess analysis
- Difficulty-specific ranges
- Contradictory-history detection
- Invalid guess and feedback handling
- Knowledge retrieval
- Specialized prompt construction
- Response validation
- Offline fallback
- Workflow execution tracing
- Completed game states

These results cover predefined offline tests. They do not verify live language-model accuracy.

## Project Structure

```text
GameGlitch-AI-Final/
├── app.py
├── ai_coach.py
├── logic_utils.py
├── evaluate_coach.py
├── requirements.txt
├── README.md
├── model_card.md
├── rag_comparison.md
├── agent_workflow_log.md
├── ai_interactions.md
├── evaluation_results.txt
├── reflection.md
├── AGENTS.md
├── knowledge/
│   ├── binary_search.txt
│   └── game_rules.txt
├── diagrams/
│   └── system_architecture.mmd
└── tests/
    └── test_game_logic.py
```

## System Architecture

The system architecture diagram explains the application's components and data flow.

[View System Architecture](diagrams/system_architecture.mmd)

## RAG Enhancement Evidence

The custom knowledge documents expand the reference material available to the coaching system.

The retrieval test ranked `game_rules` first for a question about difficulty settings.

[View RAG Comparison](rag_comparison.md)

## Workflow Evidence

The coaching system records the application steps executed during a request.

The execution log includes recorded inputs, outputs, retrieved sources, and guardrail behavior.

[View Workflow Execution Log](agent_workflow_log.md)

[View AI Interactions Log](ai_interactions.md)

## Model Card and Reflection

The model card documents the AI design, collaboration decisions, testing, limitations, and potential biases.

[View Model Card](model_card.md)

## Limitations

- Offline coaching uses deterministic Python logic rather than a language model.
- Knowledge retrieval uses keyword overlap instead of embeddings.
- Retrieved text is used in the optional live AI prompt, not directly in offline response generation.
- Live AI responses have not yet been evaluated.
- Response validation detects selected errors but is not comprehensive.
- The system is designed specifically for a number-guessing game.

## Future Improvements

Potential improvements include testing live AI responses, measuring prompt-specialization effects, adding more knowledge sources, and expanding automated evaluation.

## Conclusion

GameGlitch AI Coach builds on my original debugging project by adding a structured coaching system with knowledge retrieval, specialized prompting, reliability checks, and automated testing.

The project helped me understand how to integrate AI-related features into an existing Python application while keeping important game logic independently verifiable.
