# 🎵 Music Recommender Simulation

## Project Summary

VibeFinder 1.0 is a small content based music recommender. It reads a catalog of 20 songs, compares each song to a user's taste profile, gives every song a score with reasons, and returns the top 5. I tested it with five profiles, ran a weight experiment, and wrote up where it becomes narrow or biased in [model_card.md](model_card.md).

---

## How The System Works

Real apps like Spotify mix two ideas. Collaborative filtering looks at what similar users liked, skipped, saved, or added to playlists. Content based filtering looks at the song itself, such as genre, tempo, energy, and mood. Real systems combine both at huge scale. My version only uses content based filtering so it can explain every pick. It prioritizes genre first, then energy, then mood.

**Song features used:** genre, mood, energy, acousticness. The CSV also has tempo_bpm, valence, and danceability, which are loaded but not scored.

**UserProfile stores:** favorite genre, favorite mood, target energy from 0.0 to 1.0, and an optional likes_acoustic setting.

**Algorithm recipe:**

| Feature | Points |
|---|---|
| Genre match | 2.0 |
| Mood match | 1.0 |
| Energy closeness | up to 1.5, which is 1.5 times one minus the gap between the song energy and the target energy |
| Acoustic fit | up to 0.5, only if the user set likes_acoustic |

The **scoring rule** judges one song. The **ranking rule** runs the scoring rule on every song, sorts from highest to lowest score, breaks ties by title, and keeps the top k.

**Data flow:** user prefs, then score every song in songs.csv, then sort by score, then return the top 5 with reasons.

**Expected bias:** genre is worth the most, so the system may push a weak genre match above a great song that fits the user's mood and energy.

---

## Getting Started

```bash
pip install -r requirements.txt
python -m src.main              # normal weights
python -m src.main experiment   # energy doubled, genre halved
pytest                          # 7 tests
```

```
tests/test_recommender.py .......                                        [100%]

============================== 7 passed in 0.02s ===============================
```

---

## Sample Recommendation Output

Default pop and happy profile:

```
Loaded songs: 20
Weights: genre 2.0, mood 1.0, energy 1.5, acoustic 0.5

=== High Energy Pop ===
Profile: genre=pop, mood=happy, energy=0.8
1. Sunrise City by Neon Echo [pop, happy]  score 4.47
     because: genre match (+2.0), mood match (+1.0), energy 0.82 vs target 0.80 (+1.47)
2. Gym Hero by Max Pulse [pop, intense]  score 3.30
     because: genre match (+2.0), energy 0.93 vs target 0.80 (+1.30)
3. Fuego Lento by Sol y Mar [reggaeton, happy]  score 2.50
     because: mood match (+1.0), energy 0.80 vs target 0.80 (+1.50)
4. Rooftop Lights by Indigo Parade [indie pop, happy]  score 2.44
     because: mood match (+1.0), energy 0.76 vs target 0.80 (+1.44)
5. Concrete Crown by Kilo Verse [hip hop, confident]  score 1.47
     because: energy 0.78 vs target 0.80 (+1.47)
```

Output for all five profiles is in the model card.

---

## Experiments You Tried

- **Weight shift.** I doubled energy from 1.5 to 3.0 and cut genre from 2.0 to 1.0. For the pop user, Gym Hero fell from 2nd to 4th, and the happy reggaeton and indie pop songs moved up. The list felt more accurate for a happy listener and less locked into one genre.
- **Edge case profiles.** A sad country fan who wants energy 0.9 still got a slow country song first, because the genre and mood points beat the energy gap. A k-pop fan got no genre matches at all, so mood and energy decided everything.
- **Data expansion.** I added 10 songs across hip hop, country, metal, classical, r&b, edm, reggaeton, folk, lofi, and blues, with moods like sad, angry, romantic, and nostalgic that the starter did not have.

---

## Limitations and Risks

- Only 20 songs, and most genres have one song, so many users get one real match and then filler.
- Genre is an exact text match, so indie pop gets no credit for a pop fan.
- It ignores lyrics, language, artist, and listening history.
- Gym Hero shows up for both pop and rock users because it is high energy and close to both profiles.

---

## Reflection

[**Model Card**](model_card.md)

I learned that a recommender is a scoring rule plus a sort. The weights I picked decide everything, and the reasons make it easy to see when one feature overpowers the rest. Even with simple math the results feel personal, which is why people can trust them too much.

Bias shows up in small choices. Exact genre matching hides close genres, the catalog has more lofi than anything else, and a user with mixed taste gets pushed toward whatever scores highest. A real app with these rules would keep feeding people the same genre and create a filter bubble.
