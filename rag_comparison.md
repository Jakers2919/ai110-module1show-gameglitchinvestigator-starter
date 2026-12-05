
# GameGlitch AI Coach — RAG Comparison

## Purpose

This comparison documents how adding custom knowledge documents
expanded the information available to the GameGlitch AI Coach.

## Original Knowledge Base

The original system used four built-in reference entries:

- binary_search
- game_rules
- reliability
- limited_attempts

These provided short explanations of guessing strategies,
general game rules, and safe coaching behavior.

The original game_rules entry described the guessing process
but did not list the specific difficulty ranges or attempt limits.

## Enhanced Knowledge Base

Two custom text documents were added:

- knowledge/binary_search.txt
- knowledge/game_rules.txt

The binary_search document includes worked examples of
Too Low, Too High, and multiple-guess scenarios.

The game_rules document includes the exact difficulty settings,
attempt limits, feedback definitions, and game-state rules.

## Retrieval Test

Query:

"Hard difficulty number range maximum attempts"

Observed retrieval order:

1. game_rules
2. binary_search
3. reliability
4. limited_attempts

The enhanced game_rules document was ranked first.

## Before-and-After Comparison

| Feature | Original knowledge | Enhanced knowledge |
|---|---|---|
| Binary search explanation | Short summary | Detailed steps and examples |
| Difficulty ranges | Not specified in general rules | Easy 1–20, Normal 1–100, Hard 1–50 |
| Attempt limits | Not specified | Easy 6, Normal 8, Hard 5 |
| Multiple-guess example | Not provided | Example narrowing 1–100 to 66–79 |
| Guardrail guidance | Short summary | Expanded reliability instructions |

## Result

The custom documents provide more detailed, game-specific
reference material than the original built-in entries.

The retrieval test confirmed that the enhanced game_rules
document was ranked first for a difficulty-related query.

This demonstrates improved knowledge coverage and successful
retrieval of the added documents. It does not, by itself,
demonstrate improved language-model answer accuracy.

## Limitations

- Retrieval currently uses keyword overlap rather than embeddings.
- The offline coach uses verified game rules to generate its answer.
- Retrieved text is supplied to the optional live AI prompt.
- Live AI answer quality has not yet been evaluated.

## Next Steps

Evaluate answer quality with and without retrieved documents,
and test whether live AI responses follow the game rules.
