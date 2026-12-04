# Model Card: VibeFinder AI

## 1. Model Name

VibeFinder AI, built on VibeFinder 1.0 from my Module 3 Music Recommender Simulation.

## 2. Intended Use

VibeFinder AI turns a short plain English request into 5 song suggestions from a 20 song catalog, with a reason for each one. It is a portfolio and classroom project that shows how to make an AI decision measurable and safe.

**Not intended for:** real music apps, large catalogs, requests in other languages, or anything about a person's mental health. A request like "something to cry to" is treated as music taste, not as a sign of how someone is doing.

## 3. How It Works

A small text model reads the request and picks one of six vibes: chill, happy, intense, sad, focused, or romantic. It also says how sure it is. Simple rules pick up a genre, energy words like slow or loud, and acoustic words. If the request is not about music, the system refuses. If the model is less than 40 percent sure and no genre was named, it asks a question instead of guessing. Otherwise it builds a taste profile and scores every song. A song gets 2 points for a genre match or 1 for a related genre, 1 point for a mood match or 0.5 for a mood in the same vibe, up to 1.5 points for close energy, and up to 0.5 for acoustic fit. The top 5 are checked and any problems are shown as warnings.

## 4. Data

**Catalog:** 20 songs, 16 genres, 14 moods, from Module 3. Lofi has 4 songs and most genres have 1.

**Training data:** 96 requests I wrote and labeled, 16 per vibe, in data/vibe_training.csv.

**Evaluation data:** 30 different requests, 5 per vibe, in data/vibe_eval.csv. The model never trains on them.

All requests are short, casual, American English, and written by one person, which is me.

## 5. Testing Results

| Check | Result |
|---|---|
| Unit tests | 24 of 24 pass |
| Vibe accuracy on held out requests | 26 of 30, 87 percent |
| Requests answered without asking | 20 of 30, all 20 correct |
| Average confidence when right vs wrong | 0.57 vs 0.36 |
| Guardrail cases | 5 of 5 |
| Weakest vibes | chill 3 of 5, sad 3 of 5 |

**What surprised me:** the confidence score was more useful than the accuracy number. All 4 wrong guesses fell below the threshold, so the system asked instead of giving a wrong answer. I also expected "something calm for studying" to be focused, but the model said chill because "calm" is a strong chill word in my training data. The songs it returned were still reasonable for studying.

## 6. Limitations and Bias

- **One writer's language.** I wrote all training requests, so the model knows my slang and phrasing. "crying in the car songs" failed because none of those words were in training. People who describe music differently, or who write in another dialect or language, will get more clarifying questions and worse guesses.
- **Thin catalog.** Romantic has only 2 fitting songs, so a romantic request fills the list with unrelated songs. The self check warns about this, but it cannot fix it.
- **Fixed vibes.** Everything is forced into six vibes, so mixed feelings like "happy but tired" lose detail.
- **Genre bias from Module 3 is still there.** Genre is still worth the most points, so one genre word can outweigh the rest of a request.
- **The threshold is a tradeoff.** At 0.40 the system asked a question on a third of the test requests, which could annoy real users.

## 7. Misuse and Safety

Mood based recommendations could be used to profile people's emotions or target ads at people who seem sad. My system stores nothing about the user beyond the log file of requests, and the log should not be kept or shared in a real product without consent. It does not respond to signs of distress. A real app would need to handle that carefully instead of just recommending sad songs.

## 8. AI Collaboration

I used an AI assistant to plan the pipeline, draft the model and guardrail code, write test cases, and outline this card. I reviewed and ran everything myself.

**A suggestion I accepted:** using the model's predicted probability as a confidence score, and asking a clarifying question when it is low. The evaluation backed it up, since every wrong guess was below the threshold.

**A suggestion I revised:** the first off topic check counted every word in the request, including words like "my", "is", and "the". When I ran the guardrail cases, "fix my printer driver" passed the check and got song recommendations. I changed it to ignore filler words and music words. After that, all 5 guardrail cases passed.

**A suggestion I rejected:** after the evaluation, lowering the threshold to 0.35 would have answered 1 more test request with no new mistakes. I rejected it because I would be tuning the system on my test set, which makes the results look better than they are. I kept the 0.40 I picked before running the evaluation.

## 9. Future Work

- Collect training requests from other people to reduce the one writer bias
- Add more songs for thin vibes like romantic
- Let a request carry two vibes with weights instead of one
- Add an optional LLM step that rewrites unclear requests before the model reads them, with the same guardrails after it

## 10. Personal Reflection

The biggest lesson was that a trustworthy AI system is mostly about what happens around the model. The model itself is a few lines. The guardrails, the held out test set, the logs, and the honest threshold choice are what make it something I would let a real user try.
