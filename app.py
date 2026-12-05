
import os
import random

import streamlit as st

from ai_coach import run_coach
from logic_utils import (
    check_guess,
    get_range_for_difficulty,
    parse_guess,
    update_score,
)

st.set_page_config(
    page_title="GameGlitch AI Coach",
    page_icon="🎮",
    layout="centered",
)

ATTEMPT_LIMITS = {
    "Easy": 6,
    "Normal": 8,
    "Hard": 5,
}


def start_new_game(low, high, difficulty):
    """Start a new round and reset the previous game state."""
    st.session_state.secret = random.randint(low, high)
    st.session_state.attempts = 0
    st.session_state.score = 0
    st.session_state.status = "playing"
    st.session_state.history = []
    st.session_state.feedback = ""
    st.session_state.feedback_type = "info"
    st.session_state.game_difficulty = difficulty
    st.session_state.coach_result = None


st.title("🎮 GameGlitch AI Coach")

st.caption(
    "A CodePath AI110 Applied AI System built from "
    "my original Game Glitch Investigator project."
)

st.sidebar.header("Game Settings")

difficulty = st.sidebar.selectbox(
    "Difficulty",
    ["Easy", "Normal", "Hard"],
    index=1,
)

low, high = get_range_for_difficulty(difficulty)
attempt_limit = ATTEMPT_LIMITS[difficulty]

st.sidebar.write(f"**Number range:** {low}–{high}")
st.sidebar.write(f"**Maximum attempts:** {attempt_limit}")

st.sidebar.divider()
st.sidebar.subheader("AI Settings")

api_key_available = bool(os.getenv("OPENAI_API_KEY"))

use_live_ai = st.sidebar.checkbox(
    "Use Live OpenAI",
    value=False,
    disabled=not api_key_available,
    help=(
        "Live AI requires an OPENAI_API_KEY environment variable "
        "and may incur API usage charges."
    ),
)

if api_key_available:
    st.sidebar.success("OpenAI API key detected.")
else:
    st.sidebar.info(
        "No OpenAI API key detected. "
        "The coach will use its free offline mode."
    )

st.sidebar.caption(
    "Offline mode uses document retrieval, game analysis, "
    "and verified strategy rules. It does not call a language model."
)

if (
    "secret" not in st.session_state
    or st.session_state.get("game_difficulty") != difficulty
):
    start_new_game(low, high, difficulty)

attempts_left = max(
    0,
    attempt_limit - st.session_state.attempts,
)

st.subheader("Guess the Secret Number")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Attempts Left", attempts_left)

with col2:
    st.metric("Score", st.session_state.score)

with col3:
    st.metric("Guesses Made", st.session_state.attempts)

st.info(
    f"Guess a whole number between {low} and {high}. "
    f"You have {attempts_left} attempts remaining."
)

with st.form("guess_form", clear_on_submit=True):
    raw_guess = st.text_input(
        "Enter your guess:",
        placeholder=f"Enter {low}–{high}",
        disabled=st.session_state.status != "playing",
    )

    submit = st.form_submit_button(
        "Submit Guess 🚀",
        disabled=st.session_state.status != "playing",
    )

if submit:
    ok, guess_int, error = parse_guess(raw_guess)

    if not ok:
        st.session_state.feedback = error
        st.session_state.feedback_type = "error"

    elif guess_int < low or guess_int > high:
        st.session_state.feedback = (
            f"Your guess must be between {low} and {high}."
        )
        st.session_state.feedback_type = "error"

    else:
        st.session_state.attempts += 1

        outcome, message = check_guess(
            guess_int,
            st.session_state.secret,
        )

        st.session_state.history.append(
            {
                "guess": guess_int,
                "outcome": outcome,
            }
        )

        st.session_state.score = update_score(
            current_score=st.session_state.score,
            outcome=outcome,
            attempt_number=st.session_state.attempts,
        )

        if outcome == "Win":
            st.session_state.status = "won"
            st.session_state.feedback = (
                f"🎉 You won! The secret number was "
                f"{st.session_state.secret}. "
                f"Final score: {st.session_state.score}"
            )
            st.session_state.feedback_type = "success"

        elif st.session_state.attempts >= attempt_limit:
            st.session_state.status = "lost"
            st.session_state.feedback = (
                f"Game over! The secret number was "
                f"{st.session_state.secret}. "
                f"Final score: {st.session_state.score}"
            )
            st.session_state.feedback_type = "error"

        else:
            st.session_state.feedback = message
            st.session_state.feedback_type = "warning"

    st.session_state.coach_result = None
    st.rerun()

if st.session_state.feedback:
    feedback_type = st.session_state.feedback_type
    feedback = st.session_state.feedback

    if feedback_type == "success":
        st.success(feedback)
    elif feedback_type == "error":
        st.error(feedback)
    elif feedback_type == "warning":
        st.warning(feedback)
    else:
        st.info(feedback)

if st.button("🔁 Start New Game"):
    start_new_game(low, high, difficulty)
    st.rerun()

st.divider()

st.subheader("🧠 AI Game Coach")

st.write(
    "The coach reviews your previous guesses, calculates "
    "the possible range, retrieves strategy information, "
    "and provides advice without seeing the secret number."
)

if st.button("Get AI Coaching Advice 💡"):
    st.session_state.coach_result = run_coach(
        difficulty=difficulty,
        low=low,
        high=high,
        history=st.session_state.history,
        attempts_left=attempts_left,
        status=st.session_state.status,
        use_live_ai=use_live_ai,
    )

if st.session_state.coach_result is not None:
    result = st.session_state.coach_result

    st.info(result["response"])

    if result["mode"] == "live_ai":
        st.success("Response mode: Live OpenAI")
    elif result["mode"] == "guardrail":
        st.warning("Response mode: Guardrail protection")
    else:
        st.caption(
            "Response mode: Offline verified strategy coach"
        )

    if result.get("sources"):
        with st.expander("📚 Retrieved Knowledge Sources"):
            for source in result["sources"]:
                st.write(f"• {source}")

    if result.get("trace"):
        with st.expander("🔍 Coaching Workflow"):
            st.caption(
                "These are recorded system operations, "
                "not hidden model reasoning."
            )

            for step in result["trace"]:
                st.write(step)

    analysis = result.get("analysis")

    if analysis and analysis.get("valid"):
        with st.expander("📊 Verified Game Analysis"):
            st.write(
                "Minimum possible number:",
                analysis["minimum"],
            )
            st.write(
                "Maximum possible number:",
                analysis["maximum"],
            )
            st.write(
                "Remaining possibilities:",
                analysis["possibilities"],
            )
            st.write(
                "Midpoint recommendation:",
                analysis["midpoint"],
            )

st.divider()

st.subheader("📊 Guess History")

if st.session_state.history:
    history_rows = []

    for index, entry in enumerate(
        st.session_state.history,
        start=1,
    ):
        history_rows.append(
            {
                "Attempt": index,
                "Guess": entry["guess"],
                "Result": entry["outcome"],
            }
        )

    st.dataframe(
        history_rows,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.write(
        "No guesses yet. Start playing to build your history."
    )

with st.expander("🛠️ Developer Debug Information"):
    st.warning(
        "Testing only: this panel reveals the secret number."
    )

    st.write(
        "Secret number:",
        st.session_state.secret,
    )
    st.write("Difficulty:", difficulty)
    st.write("Attempts:", st.session_state.attempts)
    st.write("Score:", st.session_state.score)
    st.write("Game status:", st.session_state.status)
    st.write("History:", st.session_state.history)

st.divider()

st.caption(
    "GameGlitch AI Coach | CodePath AI110 Applied AI System Project"
)
