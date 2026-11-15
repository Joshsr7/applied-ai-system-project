import csv
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

# Algorithm recipe. Each weight is the most points a feature can add.
WEIGHTS = {
    "genre": 2.0,     # exact genre match
    "mood": 1.0,      # exact mood match
    "energy": 1.5,    # scaled by how close the song is to the target energy
    "acoustic": 0.5,  # scaled by acousticness, only if the user set likes_acoustic
}

# Phase 4 experiment: double energy, halve genre.
EXPERIMENT_WEIGHTS = {**WEIGHTS, "genre": 1.0, "energy": 3.0}

NUMERIC_FIELDS = {"id": int, "energy": float, "tempo_bpm": float, "valence": float,
                  "danceability": float, "acousticness": float}


@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float


@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """

    def __init__(self, songs: List[Song]):
        self.songs = songs

    @staticmethod
    def _prefs(user: UserProfile) -> Dict:
        """Turn a UserProfile into the prefs dict that score_song expects."""
        return {"genre": user.favorite_genre, "mood": user.favorite_mood,
                "energy": user.target_energy, "likes_acoustic": user.likes_acoustic}

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return the k songs with the highest score for this user."""
        prefs = self._prefs(user)
        ranked = sorted(self.songs, key=lambda s: (-score_song(prefs, asdict(s))[0], s.title))
        return ranked[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a readable list of the reasons behind a song's score."""
        score, reasons = score_song(self._prefs(user), asdict(song))
        return f"score {score:.2f}: " + ", ".join(reasons)


def load_songs(csv_path: str) -> List[Dict]:
    """Read the songs CSV into a list of dicts with numbers converted for math."""
    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            for field, cast in NUMERIC_FIELDS.items():
                row[field] = cast(row[field])
            songs.append(row)
    return songs


def score_song(user_prefs: Dict, song: Dict,
               weights: Optional[Dict] = None) -> Tuple[float, List[str]]:
    """Score one song against the user's prefs and return (score, reasons)."""
    w = weights or WEIGHTS
    score = 0.0
    reasons = []

    if song["genre"].lower() == str(user_prefs.get("genre", "")).lower():
        score += w["genre"]
        reasons.append(f"genre match (+{w['genre']:.1f})")

    if song["mood"].lower() == str(user_prefs.get("mood", "")).lower():
        score += w["mood"]
        reasons.append(f"mood match (+{w['mood']:.1f})")

    if "energy" in user_prefs:
        gap = abs(song["energy"] - user_prefs["energy"])
        points = w["energy"] * (1 - gap)
        score += points
        reasons.append(f"energy {song['energy']:.2f} vs target {user_prefs['energy']:.2f} (+{points:.2f})")

    likes_acoustic = user_prefs.get("likes_acoustic")
    if likes_acoustic is not None:
        closeness = song["acousticness"] if likes_acoustic else 1 - song["acousticness"]
        points = w["acoustic"] * closeness
        score += points
        label = "acoustic" if likes_acoustic else "not acoustic"
        reasons.append(f"{label} fit (+{points:.2f})")

    return round(score, 2), reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5,
                    weights: Optional[Dict] = None) -> List[Tuple[Dict, float, str]]:
    """Score every song, sort from highest to lowest, and return the top k."""
    scored = []
    for song in songs:
        score, reasons = score_song(user_prefs, song, weights)
        scored.append((song, score, ", ".join(reasons)))
    return sorted(scored, key=lambda item: (-item[1], item[0]["title"]))[:k]
