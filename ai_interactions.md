
# AI Interactions Log

## Project 4 — GameGlitch AI Coach

This document describes how I used AI assistance while developing and testing GameGlitch AI Coach.

## AI-Assisted Development

I used ChatGPT to help plan the project, understand the implementation, troubleshoot errors, and create documentation.

I reviewed the changes in VS Code and tested the application through the terminal and Streamlit interface.

The main features added were:

- AI coaching based on previous guesses
- Knowledge retrieval using custom text documents
- Specialized few-shot prompting
- Input validation and response guardrails
- Offline coaching fallback
- Automated evaluation

## Agent Workflow (SF8)

### What task did I give the AI assistant?

I asked for help expanding my original number-guessing game into a coaching application that could analyze previous guesses, retrieve strategy information, and provide safe recommendations.

### What did the AI assistant help me do?

The AI assistant helped me:

1. Plan the coaching workflow.
2. Implement `ai_coach.py`.
3. Connect the coaching system to the Streamlit interface.
4. Add custom knowledge documents.
5. Create automated evaluation cases.
6. Document the architecture and workflow.

I manually created and saved the files in VS Code and executed the test commands.

### What did I verify or fix manually?

I tested the coaching system with different guess histories and checked whether the recommended number stayed inside the valid range.

I also tested contradictory feedback to confirm that the system stopped instead of recommending an impossible guess.

The original application produced some Streamlit runtime warnings, and I reviewed the terminal output while checking whether the application remained usable.

### Recorded Workflow Evidence

The application records its executed workflow stages.

The detailed commands, inputs, outputs, and execution traces are available in:

[Agent Workflow Execution Log](agent_workflow_log.md)

The workflow is application-controlled. I did not use an autonomous coding agent to independently modify project files.

## Test Generation (SF7)

I used AI assistance to help design tests covering normal behavior, edge cases, and reliability.

| Edge Case | Test Approach | Result | Reasoning |
|---|---|---|---|
| Guess is too low | Verify remaining range and midpoint | Passed | Coaching should eliminate lower numbers |
| Guess is too high | Verify remaining range and midpoint | Passed | Coaching should eliminate higher numbers |
| Contradictory history | Submit incompatible feedback | Passed | Invalid history must not produce coaching |
| Out-of-range history | Submit a guess outside allowed bounds | Passed | Invalid input must be rejected |
| Invalid feedback | Use an unsupported outcome | Passed | Only recognized feedback is accepted |
| Invalid guess type | Submit a non-integer guess | Passed | Game history must contain valid numbers |
| Unsafe recommendation | Check response validation | Passed | Out-of-range suggestions should be rejected |
| Secret-number claim | Check response validation | Passed | The coach must not claim to know the secret |

### Automated Evaluation

I ran:

```bash
python3 evaluate_coach.py
```

Recorded result:

```text
Total: 19 | Passed: 19 | Failed: 0
Report saved to evaluation_results.txt
```

The evaluation results are saved in:

[evaluation_results.txt](evaluation_results.txt)

## RAG Enhancement

I expanded the original built-in strategy entries with custom documents:

- `knowledge/binary_search.txt`
- `knowledge/game_rules.txt`

These documents provide detailed guessing examples, difficulty settings, and attempt limits.

The retrieval system successfully selected the custom `game_rules` document as the highest-ranked result for a difficulty-related query.

See [RAG Comparison](rag_comparison.md).

## Reliability and Guardrails

The coaching system validates game history before generating recommendations.

It rejects contradictory feedback, invalid guess types, and guesses outside the allowed range.

The optional live AI pathway includes response validation.

When live AI is unavailable or disabled, the application uses deterministic offline coaching.

## Model and Prompt Specialization

The system constructs a specialized prompt with game rules, verified range information, retrieved documents, and few-shot examples.

This prompt is intended for the optional live OpenAI integration.

I have not performed model fine-tuning or a measured comparison between different language models.

## Architecture and Reflection

The complete architecture diagram is available at:

[System Architecture Diagram](diagrams/system_architecture.mmd)

My reflection on AI collaboration, design decisions, limitations, and testing is available at:

[Model Card](model_card.md)

## Limitations

The live OpenAI integration has not yet been tested with an API key.

The offline coach is rule-based, not language-model-generated.

The knowledge retrieval system uses keyword matching rather than embeddings.

The automated evaluation covers predefined cases rather than every possible interaction.

## Conclusion

AI assistance helped me expand my original project, but I was responsible for creating the files, running the code, checking the outputs, and verifying the results.

The final system demonstrates knowledge retrieval, structured coaching, validation, and automated testing.
