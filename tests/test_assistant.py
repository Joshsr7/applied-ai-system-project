"""Tests for the VibeFinder AI pipeline, guardrails, and scoring additions."""

import os

import pytest

from src.assistant import VibeFinderAI, build_profile, extract_genre, self_check
from src.recommender import score_song
from src.vibe_model import load_labeled


@pytest.fixture(scope="module")
def ai():
    return VibeFinderAI()


# Parsing
@pytest.mark.parametrize("text, genre", [
    ("some rap for the car", "hip hop"),
    ("lo-fi beats please", "lofi"),
    ("indie pop for a picnic", "indie pop"),
    ("smooth rnb", "r&b"),
    ("something calm", None),
])
def test_extract_genre_handles_aliases(text, genre):
    assert extract_genre(text) == genre


def test_build_profile_nudges_energy_and_reads_acoustic():
    profile = build_profile("slow acoustic songs", "chill")
    assert profile["energy"] == 0.2
    assert profile["likes_acoustic"] is True
    assert build_profile("loud electronic music", "intense")["likes_acoustic"] is False


# Guardrails
def test_empty_input_is_an_error(ai):
    assert ai.ask("   ")["status"] == "error"


def test_too_long_input_is_an_error(ai):
    assert ai.ask("a" * 301)["status"] == "error"


def test_off_topic_request_is_refused(ai):
    result = ai.ask("what is the capital of france")
    assert result["status"] == "refused"
    assert "recommendations" not in result


def test_vague_music_request_asks_for_more(ai):
    assert ai.ask("music")["status"] == "clarify"


# Full pipeline
def test_clear_request_is_answered_from_the_catalog(ai):
    result = ai.ask("hype hip hop for the gym")
    assert result["status"] == "ok"
    assert result["vibe"] == "intense"
    titles = {song["title"] for song in ai.songs}
    assert all(song["title"] in titles for song, _, _ in result["recommendations"])
    assert result["recommendations"][0][0]["genre"] == "hip hop"


def test_answers_are_repeatable(ai):
    first = ai.ask("romantic dinner music")
    second = VibeFinderAI().ask("romantic dinner music")
    assert first["vibe"] == second["vibe"]
    assert first["confidence"] == second["confidence"]


def test_requests_are_logged(ai):
    ai.ask("study music for finals week")
    with open("logs/vibefinder.log", encoding="utf-8") as f:
        assert "study music for finals week" in f.read()


def test_held_out_accuracy_stays_above_80_percent(ai):
    texts, expected = load_labeled("data/vibe_eval.csv", "expected_vibe")
    correct = sum(ai.ask(t)["vibe"] == want for t, want in zip(texts, expected))
    assert correct / len(texts) >= 0.80


# Scoring additions
def test_related_genre_gets_half_credit():
    song = {"genre": "indie pop", "mood": "happy", "energy": 0.8, "acousticness": 0.3}
    score, reasons = score_song({"genre": "pop", "mood": "happy", "energy": 0.8}, song)
    assert score == 3.5
    assert "related genre indie pop (+1.0)" in reasons


def test_mood_in_same_vibe_gets_half_credit():
    song = {"genre": "classical", "mood": "peaceful", "energy": 0.3, "acousticness": 0.9}
    score, reasons = score_song({"mood": "chill", "vibe": "chill", "energy": 0.3}, song)
    assert "peaceful fits the chill vibe (+0.5)" in reasons


def test_self_check_warns_when_catalog_is_thin():
    profile = {"vibe": "romantic", "genre": None, "energy": 0.5, "mood": "romantic"}
    recs = [({"mood": m, "genre": "pop"}, 1.0, "") for m in ["romantic", "chill", "sad", "happy"]]
    assert self_check(profile, recs)["warnings"]
