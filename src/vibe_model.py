"""Specialized text model that reads a plain English request and predicts its vibe.

It is a TF IDF plus logistic regression classifier trained on data/vibe_training.csv.
It is small on purpose so it trains in under a second and gives the same answer
every run, which keeps the whole system reproducible without an API key.
"""

import csv
from typing import Dict, List, Tuple

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

VIBES = ["chill", "happy", "intense", "sad", "focused", "romantic"]

# Words that say "this is about music" but carry no mood.
MUSIC_WORDS = {"music", "song", "songs", "playlist", "tunes", "track", "tracks",
               "something", "play", "listen", "beats"}


def load_labeled(csv_path: str, label_field: str) -> Tuple[List[str], List[str]]:
    """Read a CSV of text and labels into two lists."""
    texts, labels = [], []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            texts.append(row["text"].strip())
            labels.append(row[label_field].strip())
    return texts, labels


class VibeModel:
    """Predicts one of six vibes and how confident it is."""

    def __init__(self, training_csv: str = "data/vibe_training.csv"):
        texts, labels = load_labeled(training_csv, "vibe")
        self.pipeline = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
            LogisticRegression(max_iter=2000, C=10, random_state=0),
        )
        self.pipeline.fit(texts, labels)
        self.vocabulary = set(self.pipeline[0].vocabulary_)
        self.training_size = len(texts)

    def predict(self, text: str) -> Tuple[str, float, Dict[str, float]]:
        """Return (best vibe, confidence from 0 to 1, probability for every vibe)."""
        probs = self.pipeline.predict_proba([text.lower()])[0]
        ranked = dict(sorted(zip(self.pipeline.classes_, probs), key=lambda p: -p[1]))
        best = next(iter(ranked))
        return best, float(ranked[best]), {k: round(float(v), 3) for k, v in ranked.items()}

    def content_words(self, text: str) -> List[str]:
        """Words in the request that could carry meaning, without filler or music words."""
        words = [w for w in text.lower().split() if w.isalpha()]
        return [w for w in words if w not in ENGLISH_STOP_WORDS and w not in MUSIC_WORDS]

    def known_word_share(self, text: str) -> float:
        """Share of meaningful words in the request that the model saw during training."""
        words = self.content_words(text)
        if not words:
            return 0.0
        return sum(w in self.vocabulary for w in words) / len(words)

    @staticmethod
    def mentions_music(text: str) -> bool:
        """True if the request uses a word like music, songs, or playlist."""
        return bool(set(text.lower().split()) & MUSIC_WORDS)
