
# GameGlitch AI Coach — Model Card

## 1. Project Overview

GameGlitch AI Coach is an AI-assisted extension of my original Python number-guessing game, Game Glitch Investigator.

The original project focused on debugging, game logic, input validation, and automated testing.

For Project 4, I expanded the game by adding a coaching system that analyzes previous guesses, retrieves strategy information, and recommends a logical next guess.

The goal is to help players understand binary search while demonstrating how AI features can be integrated into an existing application.

## 2. AI System and Architecture

The project uses Python and Streamlit for its interface and game logic.

The coaching system is implemented in `ai_coach.py`.

Its workflow is:

1. Receive the player's difficulty, guess history, and remaining attempts.
2. Validate the history for invalid or contradictory feedback.
3. Calculate the remaining possible number range.
4. Retrieve relevant strategy documents.
5. Construct a specialized prompt containing examples and retrieved information.
6. Optionally request a response from an OpenAI language model.
7. Validate any generated response.
8. Return verified offline coaching when live AI is unavailable or its response fails validation.

The architecture diagram is located at:

`diagrams/system_architecture.mmd`

## 3. Model and AI Usage

The application supports two coaching modes.

### Offline Mode

Offline mode uses deterministic Python logic to calculate the possible range and recommend its midpoint.

This mode does not call a language model and does not require an API key.

### Optional Live AI Mode

When enabled and configured with an API key, the application can send a specialized coaching prompt to the OpenAI API.

The configured default model is `gpt-4.1-mini`, unless overridden through the `OPENAI_MODEL` environment variable.

The prompt contains verified game information, retrieved strategy documents, and examples of appropriate coaching responses.

The live AI pathway is implemented but has not yet been tested with an API key.

## 4. Retrieval-Augmented Generation (RAG)

The project includes a keyword-based knowledge retrieval system.

It uses built-in reference entries and custom documents stored in the `knowledge` folder.

Custom documents include:

- `knowledge/binary_search.txt`
- `knowledge/game_rules.txt`

These documents expand the available reference material with detailed strategies, worked examples, difficulty settings, and game rules.

The retrieval system selects documents using keyword overlap.

Retrieved content is included in the prompt for optional live AI responses.

Offline coaching does not generate its response from retrieved text.

### RAG Comparison

The original built-in knowledge entries contained short explanations.

The enhanced documents include additional examples and game-specific details.

A retrieval test using:

`Hard difficulty number range maximum attempts`

returned `game_rules` as the highest-ranked source.

The comparison is documented in `rag_comparison.md`.

This demonstrates expanded knowledge coverage and successful retrieval, but not a measured improvement in live AI answer accuracy.

## 5. Agentic Workflow

The AI Coach follows a multi-step workflow:

1. Validate the input.
2. Analyze the remaining possible range.
3. Retrieve relevant knowledge.
4. Build a specialized prompt.
5. Select the available coaching mode.
6. Validate generated advice when applicable.
7. Return a coaching response or safe fallback.

The application exposes a workflow trace showing the executed stages.

This is an application-controlled workflow rather than an autonomous agent that independently selects tools or develops plans.

## 6. Specialization and Prompt Engineering

The project uses few-shot examples to demonstrate appropriate coaching behavior.

For example:

Input:
A player guesses 50 and receives "Too Low" in a 1–100 game.

Expected coaching:
The possible range becomes 51–100, and the midpoint is approximately 75.

Another example:

Input:
A player guesses 50 and receives "Too High."

Expected coaching:
The possible range becomes 1–49, and the midpoint is approximately 25.

These examples guide the optional language model toward responses based on verified game history.

No model weights were fine-tuned.

The effect of few-shot prompting on live model accuracy has not yet been measured.

## 7. Reliability and Guardrails

The system includes safeguards designed to prevent incorrect coaching.

### Input Validation

The coach checks for:

- Contradictory game history.
- Guesses outside the difficulty range.
- Invalid feedback values.
- Invalid guess types.

### Response Validation

The application checks generated advice for certain unsafe recommendations, including out-of-range guesses and explicit secret-number claims.

These checks are limited and cannot guarantee that every incorrect statement will be detected.

### Offline Fallback

If live AI is unavailable, disabled, or fails validation, the application uses deterministic coaching based on the verified remaining range.

The offline system does not access the secret number.

## 8. Evaluation and Results

The project includes an automated evaluation script:

`evaluate_coach.py`

The script tests coaching accuracy, difficulty handling, invalid inputs, retrieval, prompting, response validation, and fallback behavior.

### Recorded Evaluation

Total tests: 19

Passed: 19

Failed: 0

Pass rate: 100%

The recorded results are saved in:

`evaluation_results.txt`

These results demonstrate that the tested offline functions and guardrails passed the predefined cases.

They do not establish that the optional live language model is fully reliable.

## 9. AI Collaboration Reflection

I used AI assistance during development to help plan the new features, understand the code, debug issues, and create tests and documentation.

I reviewed the suggested changes by running the application and checking terminal output.

### AI Suggestion Accepted

I accepted the suggestion to add a deterministic offline fallback.

This allows the coaching system to function without an API key and provides a predictable response when a live model is unavailable.

I also added automated evaluation so that important behaviors could be checked repeatedly.

### AI Suggestion Revised

I revised the approach of relying entirely on a language model to recommend guesses.

Instead, the application calculates the valid range using Python before preparing the coaching prompt.

This keeps the game-state calculations independent of language-model output and allows invalid history to be rejected.

### What I Learned

This project helped me understand how an AI feature can be integrated into an existing Python application.

I also learned the importance of validating inputs, testing edge cases, documenting AI limitations, and keeping a reliable fallback.

## 10. Limitations

The system has several limitations:

- The retrieval system uses keyword matching rather than semantic embeddings.
- The offline response is rule-based rather than language-model-generated.
- The live AI integration has not yet been tested.
- The response validator detects selected problems but is not a complete factual verification system.
- The project supports a limited number-guessing domain.
- The evaluation uses predefined test cases rather than a large independent benchmark.

## 11. Potential Biases

Keyword retrieval may favor documents containing repeated query terms.

Few-shot examples may influence the live model toward specific response styles.

The predefined evaluation cases may not represent every possible game interaction.

These limitations should be considered when interpreting the evaluation results.

## 12. Future Improvements

Possible future improvements include:

- Testing the live OpenAI integration.
- Comparing responses with and without retrieved documents.
- Measuring the effect of few-shot examples.
- Adding more strategy documents.
- Improving retrieval with semantic search.
- Expanding automated tests and response validation.

## 13. Conclusion

GameGlitch AI Coach extends my original number-guessing project with knowledge retrieval, specialized prompting, workflow tracing, reliability checks, and automated evaluation.

The project demonstrates an approach to AI-assisted application development that combines optional language-model capabilities with verified Python game logic.
