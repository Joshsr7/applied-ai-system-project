"""
Command line runner for the Music Recommender Simulation.

Run from the project folder with:
    python -m src.main              normal weights
    python -m src.main experiment   energy doubled, genre halved
"""

import sys

from src.recommender import load_songs, recommend_songs, WEIGHTS, EXPERIMENT_WEIGHTS

PROFILES = {
    "High Energy Pop": {"genre": "pop", "mood": "happy", "energy": 0.8},
    "Chill Lofi": {"genre": "lofi", "mood": "chill", "energy": 0.35, "likes_acoustic": True},
    "Deep Intense Rock": {"genre": "rock", "mood": "intense", "energy": 0.9, "likes_acoustic": False},
    # Edge cases meant to trick the scoring
    "Conflicted, sad but high energy": {"genre": "country", "mood": "sad", "energy": 0.9},
    "Genre not in catalog": {"genre": "k-pop", "mood": "happy", "energy": 0.7},
}


def show(name: str, prefs: dict, songs: list, weights: dict) -> None:
    """Print the top 5 songs for one profile with scores and reasons."""
    print(f"\n=== {name} ===")
    print("Profile: " + ", ".join(f"{key}={value}" for key, value in prefs.items()))
    for rank, (song, score, why) in enumerate(recommend_songs(prefs, songs, 5, weights), 1):
        print(f"{rank}. {song['title']} by {song['artist']} [{song['genre']}, {song['mood']}]"
              f"  score {score:.2f}")
        print(f"     because: {why}")


def main() -> None:
    """Load the catalog and print recommendations for every test profile."""
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    experiment = len(sys.argv) > 1 and sys.argv[1] == "experiment"
    weights = EXPERIMENT_WEIGHTS if experiment else WEIGHTS
    print("Weights: " + ", ".join(f"{key} {value}" for key, value in weights.items()))

    for name, prefs in PROFILES.items():
        show(name, prefs, songs, weights)


if __name__ == "__main__":
    main()
