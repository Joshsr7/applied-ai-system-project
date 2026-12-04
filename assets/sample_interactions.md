# Sample Interactions

Each block is the exact output of the command above it.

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
$ python -m src.app "something calm for studying"
Request: "something calm for studying"
Understood: vibe=chill (confidence 0.44), genre=any, energy=0.2
1. Spacewalk Thoughts by Orbit Bloom [ambient, chill]  score 2.38
     because: mood match (+1.0), energy 0.28 vs target 0.20 (+1.38)
2. Library Rain by Paper Lanterns [lofi, chill]  score 2.28
     because: mood match (+1.0), energy 0.35 vs target 0.20 (+1.28)
3. Midnight Coding by LoRoom [lofi, chill]  score 2.17
     because: mood match (+1.0), energy 0.42 vs target 0.20 (+1.17)
4. Moonlit Sonata Redux by Clara Vance [classical, peaceful]  score 1.97
     because: peaceful fits the chill vibe (+0.5), energy 0.18 vs target 0.20 (+1.47)
5. Coffee Shop Stories by Slow Stereo [jazz, relaxed]  score 1.75
     because: relaxed fits the chill vibe (+0.5), energy 0.37 vs target 0.20 (+1.25)
Self check: 5/5 songs fit the vibe, match strength 0.95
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
