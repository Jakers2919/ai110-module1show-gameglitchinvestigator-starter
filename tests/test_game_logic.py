
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from logic_utils import check_guess


APP_PATH = str(Path(__file__).resolve().parents[1] / "app.py")


def create_app():
    app = AppTest.from_file(APP_PATH)
    app.run()
    assert not app.exception
    return app


def test_winning_guess():
    result = check_guess(50, 50)
    assert result == ("Win", "🎉 Correct!")


def test_guess_too_high():
    result = check_guess(60, 50)
    assert result == ("Too High", "📉 Go LOWER!")


def test_guess_too_low():
    result = check_guess(40, 50)
    assert result == ("Too Low", "📈 Go HIGHER!")


def test_submitted_guesses_display_matching_hints():
    app = create_app()
    app.session_state["secret"] = 77

    expected_history = []

    for guess, outcome in [
        (50, "Too Low"),
        (90, "Too High"),
        (9, "Too Low"),
        (77, "Win"),
    ]:
        app.text_input[0].set_value(str(guess))
        app.button[0].click().run()

        assert not app.exception
        assert app.session_state["secret"] == 77

        expected_history.append({
            "guess": guess,
            "outcome": outcome,
        })

        assert app.session_state["history"] == expected_history

    assert app.session_state["status"] == "won"
    assert app.session_state["history"][-1] == {
        "guess": 77,
        "outcome": "Win",
    }


@pytest.mark.parametrize("status", ["won", "lost", "playing"])
def test_new_game_resets_round_and_accepts_guesses(status):
    app = create_app()

    app.sidebar.selectbox[0].select("Easy").run()

    app.session_state["secret"] = 17
    app.session_state["attempts"] = 5
    app.session_state["history"] = [
        {"guess": 3, "outcome": "Too Low"},
        {"guess": 17, "outcome": "Win"},
    ]
    app.session_state["status"] = status
    app.session_state["score"] = 60

    with patch("random.randint", return_value=12) as generate_secret:
        app.button[1].click().run()
        generate_secret.assert_called_once_with(1, 20)

    assert not app.exception
    assert app.session_state["attempts"] == 0
    assert app.session_state["history"] == []
    assert app.session_state["status"] == "playing"
    assert app.session_state["score"] == 0
    assert app.session_state["secret"] == 12

    app.text_input[0].set_value("10")
    app.button[0].click().run()

    assert not app.exception
    assert app.session_state["attempts"] == 1

    assert app.session_state["history"] == [
        {"guess": 10, "outcome": "Too Low"}
    ]

    assert app.session_state["secret"] == 12


def test_debug_history_updates_on_each_submission():
    app = create_app()
    app.session_state["secret"] = 77

    expected_history = []

    for guess, outcome in [
        (50, "Too Low"),
        (90, "Too High"),
        (77, "Win"),
    ]:
        app.text_input[0].set_value(str(guess))
        app.button[0].click().run()

        expected_history.append({
            "guess": guess,
            "outcome": outcome,
        })

        assert not app.exception
        assert app.session_state["history"] == expected_history

        debug_history = json.loads(
            app.expander[0].json[0].value
        )

        assert debug_history == expected_history

    app.run()

    assert json.loads(
        app.expander[0].json[0].value
    ) == expected_history


def test_invalid_guess_does_not_change_valid_history():
    app = create_app()
    app.session_state["secret"] = 77

    app.text_input[0].set_value("50")
    app.button[0].click().run()

    history_before = list(app.session_state["history"])
    attempts_before = app.session_state["attempts"]

    app.text_input[0].set_value("oops")
    app.button[0].click().run()

    assert not app.exception
    assert app.session_state["history"] == history_before
    assert app.session_state["attempts"] == attempts_before
