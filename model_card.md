# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Intended Use

VibeFinder suggests 5 songs from a small catalog based on a user's favorite genre, favorite mood, target energy, and whether they like acoustic music. It assumes the user can describe their taste with one genre and one mood. It is built for classroom exploration, not for real users.

**Not intended for:** real music apps, users whose taste spans many genres, or any decision that matters. It has no listening history and no idea what a song actually sounds like beyond four numbers and two labels.

---

## 3. How the Model Works

Every song gets points. A matching genre is worth 2 points. A matching mood is worth 1 point. Energy is worth up to 1.5 points, and the closer the song's energy is to what the user wants, the more of those points it gets. If the user says they like or dislike acoustic music, up to 0.5 more points go to songs that fit. Then all songs are sorted by points and the top 5 are shown with the reasons.

Changes from the starter: I wrote load_songs, score_song, and recommend_songs, made the scoring return reasons, rewarded energy closeness instead of high energy, added the acoustic setting, and connected the Recommender class to the same scoring rule.

---

## 4. Data

The catalog has 20 songs. The starter had 10 and I added 10. There are 16 genres and 14 moods. Lofi has 4 songs, pop has 2, and most other genres have only 1. Features are genre, mood, energy, tempo, valence, danceability, and acousticness. Missing parts of taste include lyrics, language, artist, era, and what the user has actually played or skipped.

---

## 5. Strengths

It works best for users whose favorite genre has several songs. The Chill Lofi profile got four lofi songs plus a chill ambient song, which matched my intuition. It also works well for clear profiles like Deep Intense Rock, where Storm Runner wins easily. Every pick comes with reasons, so it is easy to see why a song showed up.

---

## 6. Limitations and Bias

The biggest weakness is that genre is an exact text match worth the most points. A pop fan gets no genre credit for Rooftop Lights because its genre is "indie pop", even though most people would call that a close match. Users whose genre has only one song, like country or metal, get one real match and then a list filled by energy alone, so they are served worse than lofi fans. A user with mixed taste, like the sad but high energy country fan, gets pushed toward the genre match even when the energy is far off. With these rules a real app would keep showing the same genre and create a filter bubble.

---

## 7. Evaluation

I tested five profiles: High Energy Pop, Chill Lofi, Deep Intense Rock, and two edge cases meant to trick the scoring. One edge case is a country fan who wants sad music at energy 0.9. The other asks for k-pop, which is not in the catalog. I checked if the top results matched my own intuition and if the reasons made sense.

```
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

=== Chill Lofi ===
Profile: genre=lofi, mood=chill, energy=0.35, likes_acoustic=True
1. Library Rain by Paper Lanterns [lofi, chill]  score 4.93
     because: genre match (+2.0), mood match (+1.0), energy 0.35 vs target 0.35 (+1.50), acoustic fit (+0.43)
2. Midnight Coding by LoRoom [lofi, chill]  score 4.75
     because: genre match (+2.0), mood match (+1.0), energy 0.42 vs target 0.35 (+1.40), acoustic fit (+0.35)
3. Rainy Bus Window by LoRoom [lofi, sad]  score 3.84
     because: genre match (+2.0), energy 0.33 vs target 0.35 (+1.47), acoustic fit (+0.38)
4. Focus Flow by LoRoom [lofi, focused]  score 3.81
     because: genre match (+2.0), energy 0.40 vs target 0.35 (+1.42), acoustic fit (+0.39)
5. Spacewalk Thoughts by Orbit Bloom [ambient, chill]  score 2.85
     because: mood match (+1.0), energy 0.28 vs target 0.35 (+1.40), acoustic fit (+0.46)

=== Deep Intense Rock ===
Profile: genre=rock, mood=intense, energy=0.9, likes_acoustic=False
1. Storm Runner by Voltline [rock, intense]  score 4.93
     because: genre match (+2.0), mood match (+1.0), energy 0.91 vs target 0.90 (+1.48), not acoustic fit (+0.45)
2. Gym Hero by Max Pulse [pop, intense]  score 2.93
     because: mood match (+1.0), energy 0.93 vs target 0.90 (+1.46), not acoustic fit (+0.47)
3. Bassline Fever by DJ Prism [edm, energetic]  score 1.92
     because: energy 0.95 vs target 0.90 (+1.43), not acoustic fit (+0.49)
4. Iron Lung Choir by Grave Signal [metal, angry]  score 1.88
     because: energy 0.97 vs target 0.90 (+1.40), not acoustic fit (+0.48)
5. Sunrise City by Neon Echo [pop, happy]  score 1.79
     because: energy 0.82 vs target 0.90 (+1.38), not acoustic fit (+0.41)

=== Conflicted, sad but high energy ===
Profile: genre=country, mood=sad, energy=0.9
1. Broken Porch Light by Dusty Mae [country, sad]  score 3.72
     because: genre match (+2.0), mood match (+1.0), energy 0.38 vs target 0.90 (+0.72)
2. Rainy Bus Window by LoRoom [lofi, sad]  score 1.65
     because: mood match (+1.0), energy 0.33 vs target 0.90 (+0.64)
3. Storm Runner by Voltline [rock, intense]  score 1.48
     because: energy 0.91 vs target 0.90 (+1.48)
4. Gym Hero by Max Pulse [pop, intense]  score 1.46
     because: energy 0.93 vs target 0.90 (+1.46)
5. Bassline Fever by DJ Prism [edm, energetic]  score 1.43
     because: energy 0.95 vs target 0.90 (+1.43)

=== Genre not in catalog ===
Profile: genre=k-pop, mood=happy, energy=0.7
1. Rooftop Lights by Indigo Parade [indie pop, happy]  score 2.41
     because: mood match (+1.0), energy 0.76 vs target 0.70 (+1.41)
2. Fuego Lento by Sol y Mar [reggaeton, happy]  score 2.35
     because: mood match (+1.0), energy 0.80 vs target 0.70 (+1.35)
3. Sunrise City by Neon Echo [pop, happy]  score 2.32
     because: mood match (+1.0), energy 0.82 vs target 0.70 (+1.32)
4. Night Drive Loop by Neon Echo [synthwave, moody]  score 1.42
     because: energy 0.75 vs target 0.70 (+1.42)
5. Concrete Crown by Kilo Verse [hip hop, confident]  score 1.38
     because: energy 0.78 vs target 0.70 (+1.38)
```

**Comparing profiles:**

- **Pop vs Chill Lofi:** pop gets bright, high energy songs and lofi gets quiet, acoustic ones. That makes sense because energy and acousticness pull in opposite directions.
- **Chill Lofi vs Deep Intense Rock:** there is no overlap at all. The rock profile wants energy 0.9 and not acoustic, so it lands on rock, edm, and metal.
- **Pop vs Rock:** Gym Hero is 2nd for both. In plain terms, Gym Hero is a very high energy pop song, so the pop fan gets genre points and the rock fan gets mood and energy points. It is close enough to both that it keeps showing up.
- **Rock vs the sad high energy profile:** both lists end with the same loud songs, but the sad profile puts a slow country song first. Genre plus mood was worth 3 points, more than the energy gap took away. That surprised me.
- **Pop vs k-pop:** without a genre match, k-pop falls back on mood and energy, so it gets the same happy songs as pop in a different order. It does not tell the user it has nothing in their genre.

**Weight experiment:** I doubled energy and halved genre with `python -m src.main experiment`.

```
Weights: genre 1.0, mood 1.0, energy 3.0, acoustic 0.5
=== High Energy Pop ===
1. Sunrise City by Neon Echo [pop, happy]  score 4.94
2. Fuego Lento by Sol y Mar [reggaeton, happy]  score 4.00
3. Rooftop Lights by Indigo Parade [indie pop, happy]  score 3.88
4. Gym Hero by Max Pulse [pop, intense]  score 3.61
5. Concrete Crown by Kilo Verse [hip hop, confident]  score 2.94
=== Chill Lofi ===
1. Library Rain by Paper Lanterns [lofi, chill]  score 5.43
2. Midnight Coding by LoRoom [lofi, chill]  score 5.14
3. Rainy Bus Window by LoRoom [lofi, sad]  score 4.31
4. Spacewalk Thoughts by Orbit Bloom [ambient, chill]  score 4.25
5. Focus Flow by LoRoom [lofi, focused]  score 4.24
=== Deep Intense Rock ===
1. Storm Runner by Voltline [rock, intense]  score 5.42
2. Gym Hero by Max Pulse [pop, intense]  score 4.38
3. Bassline Fever by DJ Prism [edm, energetic]  score 3.34
4. Iron Lung Choir by Grave Signal [metal, angry]  score 3.27
5. Sunrise City by Neon Echo [pop, happy]  score 3.17
=== Conflicted, sad but high energy ===
1. Broken Porch Light by Dusty Mae [country, sad]  score 3.44
2. Storm Runner by Voltline [rock, intense]  score 2.97
3. Gym Hero by Max Pulse [pop, intense]  score 2.91
4. Bassline Fever by DJ Prism [edm, energetic]  score 2.85
5. Iron Lung Choir by Grave Signal [metal, angry]  score 2.79
=== Genre not in catalog ===
1. Rooftop Lights by Indigo Parade [indie pop, happy]  score 3.82
2. Fuego Lento by Sol y Mar [reggaeton, happy]  score 3.70
3. Sunrise City by Neon Echo [pop, happy]  score 3.64
4. Night Drive Loop by Neon Echo [synthwave, moody]  score 2.85
5. Concrete Crown by Kilo Verse [hip hop, confident]  score 2.76
```

The pop list got better because Gym Hero dropped from 2nd to 4th and happy songs from other genres moved up. The sad country profile got worse because the sad lofi song fell out and loud songs took over. The change made results different, and only some of them more accurate.

I also wrote 7 pytest tests for loading, scoring, sorting, and the experiment, and all pass.

---

## 8. Future Work

- Treat close genres like pop and indie pop as partial matches instead of all or nothing
- Limit how many songs from one genre or artist can appear in the top 5 so results are more diverse
- Tell the user when nothing matches their genre
- Use valence and tempo too, and let users like more than one genre

---

## 9. Personal Reflection

My biggest learning moment was seeing one song, Gym Hero, show up for very different users. It showed me the weights matter more than the code. AI tools helped me write the CSV loader, format the output, and suggest edge case profiles. I had to double check them. The starter main.py imported the recommender in a way that broke with `python -m src.main`, and I checked that the energy math always stays between 0 and its weight. It surprised me how a sort and a few weights can still feel like the app knows you. Next I would add partial genre matches and a diversity rule, then test with a bigger catalog.
