"""VibeFinder AI pipeline: plain English request in, grounded recommendations out.

Steps
1. Guardrails check the raw input.
2. The VibeModel predicts the vibe and a confidence score.
3. The parser pulls out genre, energy, and acoustic hints.
4. A second guardrail decides to answer, ask a clarifying question, or refuse.
5. The recommender retrieves and ranks songs from the catalog.
6. A self check measures how well the results fit and adds warnings.
Every step is written to logs/vibefinder.log.
"""

import logging
import os
import re
from typing import Dict, List, Optional

from src.recommender import load_songs, recommend_songs, VIBE_MOODS, WEIGHTS
from src.vibe_model import VibeModel

os.makedirs("logs", exist_ok=True)
logger = logging.getLogger("vibefinder")
if not logger.handlers:
    handler = logging.FileHandler("logs/vibefinder.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

CONFIDENCE_THRESHOLD = 0.40   # below this, ask instead of guessing
MIN_KNOWN_SHARE = 0.20        # below this, the request is probably not about music
MAX_LENGTH = 300

GENRE_ALIASES = {
    "hip hop": ["hip hop", "hiphop", "hip-hop", "rap"],
    "edm": ["edm", "electronic", "techno", "rave"],
    "lofi": ["lofi", "lo-fi", "lo fi"],
    "r&b": ["r&b", "rnb", "r and b"],
    "indie pop": ["indie pop", "indie"],
    "synthwave": ["synthwave", "synth"],
    "reggaeton": ["reggaeton", "latin"],
}
for _genre in ["rock", "metal", "pop", "jazz", "country", "classical", "folk", "blues", "ambient"]:
    GENRE_ALIASES.setdefault(_genre, [_genre])

VIBE_ENERGY = {"chill": 0.30, "happy": 0.80, "intense": 0.92,
               "sad": 0.35, "focused": 0.42, "romantic": 0.50}
LOWER_ENERGY = {"slow", "soft", "quiet", "calm", "gentle", "sleepy"}
HIGHER_ENERGY = {"fast", "loud", "hype", "upbeat", "energetic", "dance"}
ACOUSTIC_YES = {"acoustic", "unplugged", "piano", "guitar"}
ACOUSTIC_NO = {"electronic", "edm", "synth", "techno"}


def extract_genre(text: str) -> Optional[str]:
    """Return the catalog genre named in the request, longest alias first."""
    lowered = f" {text.lower()} "
    pairs = sorted(((alias, g) for g, aliases in GENRE_ALIASES.items() for alias in aliases),
                   key=lambda p: -len(p[0]))
    for alias, genre in pairs:
        if re.search(rf"(?<![a-z]){re.escape(alias)}(?![a-z])", lowered):
            return genre
    return None


def build_profile(text: str, vibe: str) -> Dict:
    """Turn the predicted vibe plus keyword hints into a recommender profile."""
    words = set(re.findall(r"[a-z&]+", text.lower()))
    energy = VIBE_ENERGY[vibe]
    if words & LOWER_ENERGY:
        energy -= 0.10
    if words & HIGHER_ENERGY:
        energy += 0.10
    profile = {"genre": extract_genre(text), "mood": vibe, "vibe": vibe,
               "energy": round(min(max(energy, 0.0), 1.0), 2)}
    if words & ACOUSTIC_YES:
        profile["likes_acoustic"] = True
    elif words & ACOUSTIC_NO:
        profile["likes_acoustic"] = False
    return profile


def max_possible_score(profile: Dict) -> float:
    """Highest score any song could get for this profile."""
    total = WEIGHTS["mood"] + WEIGHTS["energy"]
    if profile.get("genre"):
        total += WEIGHTS["genre"]
    if "likes_acoustic" in profile:
        total += WEIGHTS["acoustic"]
    return total


def self_check(profile: Dict, recs: List) -> Dict:
    """Measure how well the results fit the request and collect warnings."""
    warnings = []
    vibe_moods = VIBE_MOODS[profile["vibe"]]
    fits_vibe = sum(song["mood"] in vibe_moods for song, _, _ in recs)
    if fits_vibe * 2 < len(recs):
        warnings.append(f"Only {fits_vibe} of {len(recs)} songs fit the {profile['vibe']} vibe. "
                        "The catalog is thin here.")
    if profile.get("genre") and not any(profile["genre"] in song["genre"] for song, _, _ in recs):
        warnings.append(f"No {profile['genre']} songs made the list.")
    match_strength = round(recs[0][1] / max_possible_score(profile), 2) if recs else 0.0
    return {"fits_vibe": fits_vibe, "match_strength": match_strength, "warnings": warnings}


class VibeFinderAI:
    """The full applied AI system used by the CLI, the evaluator, and the tests."""

    def __init__(self, songs_csv: str = "data/songs.csv",
                 training_csv: str = "data/vibe_training.csv"):
        self.songs = load_songs(songs_csv)
        self.model = VibeModel(training_csv)
        logger.info("startup songs=%d training_examples=%d",
                    len(self.songs), self.model.training_size)

    def ask(self, text: str, k: int = 5) -> Dict:
        """Answer one request. Status is ok, clarify, refused, or error."""
        text = (text or "").strip()
        if not text:
            return self._finish(text, {"status": "error", "message": "Please type what you want to hear."})
        if len(text) > MAX_LENGTH:
            return self._finish(text, {"status": "error",
                                       "message": f"Please keep requests under {MAX_LENGTH} characters."})

        vibe, confidence, probs = self.model.predict(text)
        genre = extract_genre(text)
        known = self.model.known_word_share(text)
        base = {"vibe": vibe, "confidence": round(confidence, 2), "probabilities": probs,
                "known_word_share": round(known, 2)}

        if known < MIN_KNOWN_SHARE and genre is None:
            if self.model.mentions_music(text):
                return self._finish(text, {**base, "status": "clarify",
                                           "message": "What kind of music? Tell me a mood or an "
                                                      "activity, like studying or a workout."})
            return self._finish(text, {**base, "status": "refused",
                                       "message": "That does not look like a music request, "
                                                  "so I will not guess. Try describing a mood or activity."})
        if confidence < CONFIDENCE_THRESHOLD and genre is None:
            first, second = list(probs)[:2]
            return self._finish(text, {**base, "status": "clarify",
                                       "message": f"I am not sure. Do you want something {first} "
                                                  f"or something {second}?"})

        profile = build_profile(text, vibe)
        recs = recommend_songs(profile, self.songs, k)
        check = self_check(profile, recs)
        return self._finish(text, {**base, "status": "ok", "profile": profile,
                                   "recommendations": recs, **check})

    @staticmethod
    def _finish(text: str, result: Dict) -> Dict:
        """Log the outcome and return it."""
        logger.info("request=%r status=%s vibe=%s confidence=%s top=%s warnings=%s",
                    text[:80], result["status"], result.get("vibe"), result.get("confidence"),
                    result["recommendations"][0][0]["title"] if result.get("recommendations") else None,
                    result.get("warnings"))
        return result
