# VibeFinder AI

VibeFinder AI is a music recommender you can talk to in plain English. You type something like "hype hip hop for the gym". A small trained text model figures out the vibe and how sure it is, guardrails decide whether to answer, ask, or refuse, and the recommender pulls the best matching songs from the catalog with the reason for each pick. It matters because it shows how to put a model in charge of a real decision while keeping that decision measurable, logged, and safe to get wrong.

## Base Project

This extends my **Music Recommender Simulation** from Module 3, which is my original project repo at https://github.com/Joshsr7/ai110-module3show-musicrecommendersimulation-starter. The original version scored 20 songs against a hand written profile dictionary using genre, mood, energy, and acousticness, then returned the top 5 with reasons. It could not understand a request in words, and it gave no credit to close matches like indie pop for a pop fan.

## What Is New

| Area | Original | VibeFinder AI |
|---|---|---|
| Input | Python dictionary typed in the code | A plain English request |
| AI | None | Specialized TF IDF and logistic regression model trained on 96 labeled requests |
| Decision | Always answers | Answers, asks a clarifying question, or refuses based on confidence and scope |
| Scoring | Exact genre and mood only | Half credit for related genres and moods in the same vibe |
| Reliability | 7 unit tests | 24 tests, held out evaluation, self check warnings, and a log file |

The AI feature is a **specialized model** plus a **reliability and testing system**. The model's prediction directly sets the taste profile that the recommender ranks songs with, so the AI changes what the system recommends. It is not a side script.

## Architecture Overview

Source: [diagrams/architecture.mmd](diagrams/architecture.mmd). Picture: [assets/architecture.png](assets/architecture.png).

1. **Input guardrail** stops empty or very long requests.
2. **VibeModel** predicts one of six vibes: chill, happy, intense, sad, focused, or romantic. It also gives a confidence score from 0 to 1.
3. **Parser** finds a genre using aliases like rap for hip hop, plus energy words like slow or loud and acoustic words like piano.
4. **Scope and confidence guardrail** refuses requests that are not about music and asks a clarifying question when confidence is under 0.40.
5. **Retriever and ranker** scores every song in data/songs.csv with the profile and sorts them.
6. **Self check** counts how many results really fit the vibe, measures match strength, and warns when the catalog is thin.
7. **Logging** writes every request and outcome to logs/vibefinder.log.
8. **Testing and human review:** pytest checks the model and ranker, src.evaluate measures held out accuracy and guardrails, and I review assets/eval_report.md by hand.

## Setup

1. Install Python 3.10 or newer.
2. Clone the repo and open the folder:
   ```bash
   git clone https://github.com/Joshsr7/applied-ai-system-project.git
   cd applied-ai-system-project
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run it:
   ```bash
   python -m src.app "something calm for studying"   # one request
   python -m src.app                                  # interactive mode
   python -m src.evaluate                             # reliability report
   python -m src.main                                 # original Module 3 profiles
   pytest                                             # 24 tests
   ```

There is no API key. The model trains from data/vibe_training.csv in about a second at startup, so every run gives the same answers.

## Sample Interactions

More in [assets/sample_interactions.md](assets/sample_interactions.md), with the matching log in [assets/sample_log.txt](assets/sample_log.txt).

```
$ python -m src.app "hype hip hop for the gym"
Request: "hype hip hop for the gym"
Understood: vibe=intense (confidence 0.68), genre=hip hop, energy=1.0
1. Concrete Crown by Kilo Verse [hip hop, confident]  score 3.67
     because: genre match (+2.0), confident fits the intense vibe (+0.5), energy 0.78 vs target 1.00 (+1.17)
2. Gym Hero by Max Pulse [pop, intense]  score 2.40
     because: mood match (+1.0), energy 0.93 vs target 1.00 (+1.40)
3. Storm Runner by Voltline [rock, intense]  score 2.37
     because: mood match (+1.0), energy 0.91 vs target 1.00 (+1.36)
4. Iron Lung Choir by Grave Signal [metal, angry]  score 1.96
     because: angry fits the intense vibe (+0.5), energy 0.97 vs target 1.00 (+1.46)
5. Bassline Fever by DJ Prism [edm, energetic]  score 1.92
     because: energetic fits the intense vibe (+0.5), energy 0.95 vs target 1.00 (+1.42)
Self check: 5/5 songs fit the vibe, match strength 0.82
```

```
$ python -m src.app "romantic r&b for date night"
Request: "romantic r&b for date night"
Understood: vibe=romantic (confidence 0.79), genre=r&b, energy=0.5
1. Velvet Hours by Amara Lee [r&b, romantic]  score 4.47
     because: genre match (+2.0), mood match (+1.0), energy 0.52 vs target 0.50 (+1.47)
2. Night Drive Loop by Neon Echo [synthwave, moody]  score 1.62
     because: moody fits the romantic vibe (+0.5), energy 0.75 vs target 0.50 (+1.12)
3. Blue Train Home by Ray Holloway [blues, melancholy]  score 1.42
     because: energy 0.45 vs target 0.50 (+1.42)
4. Midnight Coding by LoRoom [lofi, chill]  score 1.38
     because: energy 0.42 vs target 0.50 (+1.38)
5. Focus Flow by LoRoom [lofi, focused]  score 1.35
     because: energy 0.40 vs target 0.50 (+1.35)
Self check: 2/5 songs fit the vibe, match strength 0.99
WARNING: Only 2 of 5 songs fit the romantic vibe. The catalog is thin here.
```

```
$ python -m src.app "sad acoustic songs for a rainy night"
Request: "sad acoustic songs for a rainy night"
[NEEDS MORE INFO] I am not sure. Do you want something sad or something chill? (best guess sad, confidence 0.39)
```

```
$ python -m src.app "what is the capital of france"
Request: "what is the capital of france"
[REFUSED] That does not look like a music request, so I will not guess. Try describing a mood or activity. (best guess sad, confidence 0.25)
```

## Design Decisions

- **A small local model instead of an LLM API.** It runs without a key, costs nothing, gives the same output every time, and gives a real probability I can use as a confidence score. The tradeoff is that it only knows words from 96 training examples.
- **Ask before guessing.** Below 0.40 confidence the system asks instead of answering. That costs convenience, since 10 of 30 test requests got a question, but every request it did answer in testing was right.
- **The model decides the vibe, rules handle the rest.** Genre and energy words are easy to catch with simple rules, so I kept them out of the model. That keeps the model's job small enough to learn from a little data.
- **Partial credit.** Related genres and moods in the same vibe get half points. This fixed my Module 3 limitation where indie pop got nothing for a pop fan. Rooftop Lights now ranks 2nd for the pop profile, and Gym Hero no longer does.
- **Explanations come only from the scoring reasons.** The system never writes free text about a song, so it cannot make up facts.

## Testing Summary

- **24 of 24 tests pass.** They cover genre aliases, energy and acoustic parsing, every guardrail, repeatable answers, logging, related genre and vibe credit, self check warnings, and an accuracy floor.
- **Held out evaluation:** 26 of 30 requests got the right vibe, which is 87 percent. The system answered 20 of them directly and all 20 were right. It asked a question on the other 10, which included all 4 wrong guesses.
- **Confidence works as a signal.** It averaged 0.57 when the model was right and 0.36 when it was wrong.
- **Guardrails:** 5 of 5 cases behaved as expected: empty input, too long, two off topic questions, and a vague request.
- **What did not work well:** chill and sad were the weakest at 3 of 5 each. Requests like "crying in the car songs" use words the model never saw. "something calm for studying" was read as chill instead of focused, because "calm" pulled harder than "studying."

Full table: [assets/eval_report.md](assets/eval_report.md).

## Reflection

This project taught me that the hard part of an AI feature is deciding what to do when the model is unsure, not getting it to produce an answer. Once confidence was something I could measure, I could design around it, and the system became more trustworthy because it was allowed to say it did not know. The full responsible AI reflection is in [model_card.md](model_card.md).
