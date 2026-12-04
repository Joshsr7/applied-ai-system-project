"""VibeFinder AI command line app.

Ask one question:   python -m src.app "something calm for studying"
Interactive mode:   python -m src.app
"""

import sys

from src.assistant import VibeFinderAI


def show(result: dict) -> None:
    """Print one result in a readable layout."""
    if result["status"] != "ok":
        label = {"clarify": "NEEDS MORE INFO", "refused": "REFUSED", "error": "ERROR"}[result["status"]]
        extra = f" (best guess {result['vibe']}, confidence {result['confidence']:.2f})" \
            if "vibe" in result else ""
        print(f"[{label}] {result['message']}{extra}")
        return

    p = result["profile"]
    print(f"Understood: vibe={p['vibe']} (confidence {result['confidence']:.2f}), "
          f"genre={p['genre'] or 'any'}, energy={p['energy']}"
          + (f", likes_acoustic={p['likes_acoustic']}" if "likes_acoustic" in p else ""))
    for rank, (song, score, why) in enumerate(result["recommendations"], 1):
        print(f"{rank}. {song['title']} by {song['artist']} [{song['genre']}, {song['mood']}]  score {score:.2f}")
        print(f"     because: {why}")
    print(f"Self check: {result['fits_vibe']}/{len(result['recommendations'])} songs fit the vibe, "
          f"match strength {result['match_strength']:.2f}")
    for warning in result["warnings"]:
        print(f"WARNING: {warning}")


def main() -> None:
    """Answer the request given on the command line, or start an interactive loop."""
    ai = VibeFinderAI()
    if len(sys.argv) > 1:
        request = " ".join(sys.argv[1:])
        print(f'Request: "{request}"')
        show(ai.ask(request))
        return

    print("VibeFinder AI. Describe what you want to hear. Press Enter on an empty line to quit.")
    while True:
        request = input("\nYou: ").strip()
        if not request:
            break
        show(ai.ask(request))


if __name__ == "__main__":
    main()
