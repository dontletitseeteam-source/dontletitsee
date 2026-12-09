# Series 5 — NIGHT SHIFT · Season 3 "Shaadi Season" (standalone episodes, from 2026-12-06)

Slug: `night-shift-3` · Workspace: reuse `night-shift/engine` (same v4 engine). Season 3 episode n = engine part 16+n
(`night-shift/p17` = S3 Ep 1 ...); outputs `outputs/night-shift-3-p<n>.mp4/.jpg`. Render: `cd night-shift/engine && node render.js
<16+n> ...`, `python3 mix.py <16+n>`, `bash finalize.sh <16+n> NIGHTSHIFT3`. Caption name: `NIGHT SHIFT`. Designed 2026-12-02 from
the Season 2 post-mortem (RESEARCH.md) and ANALYTICS 2026-12-02. Read RESEARCH.md top (v5 wedding recipe) first.

## Why "Shaadi Season"
The two best reels the channel ever made are both wedding-world: S1 Ep 8 (wedding bride, 1,607 IG views, 21.4% skip) and S2 Ep 4
(baraat, 2,854 IG views at 10 h, 23.5% skip, 10 saves), and it is peak Indian wedding season (Nov-Feb). Every place below is a
part of a wedding most viewers have attended; every monster is that ritual's most familiar figure, wrong in outline; every trap is
the ritual itself. Each episode still stands alone (a stranger understands it with zero context).

## Format (unchanged from Season 2; every episode 55-60 s)
- v4 look, serif sentence-case captions, grain + bloom + handheld, each episode its own palette, the time once in the world.
- Frame 1 must PASS `python3 night-shift/engine/hookcheck.py` (every sample V >= 130, avg S >= 100): bright, warm, colourful, the
  monster whole and centred, >= half the frame height, moving within 0.5 s; italic hook title (<= 6 words) for 1.7 s. **No dark beat
  before 6 s** (lights-out lands around 30-35 s).
- 2 rules on a note (<= 3 s), rule 1 kept in action, rule 2 broken by doing the ritual's normal thing; twist <= 5 words about "you".
- A/B over the last scary shot ("Just type A or B"), loop cut to frame 1.
- Voice: **check `account_get_usage` first.** Subscription back -> voiced (eleven_v4, Jack, 120-145 words, <= 10 tags, ~850
  credits). Still `payg` -> no-voice (nv_timeline.py; the no-voice baraat is the best reel ever, so this is not a downgrade).
  Optional test once voice is back: alternate voiced / no-voice on two similar episodes and compare skip + avg watch.
- Titles: "<At my / In every> <wedding place>, <the wrong figure> | NIGHT SHIFT #shorts" (place in the first 5 words).

## Episodes (original; order may change)
1. **The mehndi night** (2026-12-06) — you are the mehndi artist. Monster: **the aunt whose arm reaches across the whole courtyard
   to hold out her palm**. Ritual trap: hiding the groom's name in the bride's mehndi; rules: 1) Every hand gets mehndi. 2) Never
   write a name in her palm. Twist: "Her palm says your name."
2. **The haldi morning-before** — you carry the haldi bowl. Monster: **the cousin sitting on the haldi stool whose head is upside
   down under the yellow paste**. Ritual: haldi on every cheek. Twist: "It won't wash off you."
3. **The sangeet dance floor** — you are the DJ. Monster: **the dancer in the middle whose knees bend backwards, dancing taller
   every song**. Ritual: "one last song" requests. Twist: "Now you can't stop dancing."
4. **The wedding buffet line** — you serve at the halwai counter. Monster: **the guest at the end of the line, taller than the
   shamiana, plate held out on a long arm**. Ritual: no guest leaves hungry. Twist: "Your plate is next."
5. **The milni hug** — you announce the milni (relatives embrace). Monster: **the uncle whose arms wrap around you twice**.
   Ritual: every relative must be welcomed with a hug. Twist: "Now you're his family."
6. **The vidaai car** — you drive the doli car. Monster: **the bride in the back seat whose veil touches the roof and keeps
   rising**. Ritual: rice thrown back over the head, never look back. Twist: "You're the one leaving."
7. **The tent house at dawn** — you take down the shamiana. Monster: **the last guest in the last chair whose neck is longer
   than the tent poles**. Ritual: count and stack every chair. Twist: "One chair is still warm." -> revise to <= 5 words about you.
   **Made 2026-12-09 (part 23):** the uncle asleep in the last chair, his neck grows on every snore; rules "stack every chair" / "never
   wake him"; 299 stacked, the last one is under him; you pull it; twist "Now you're the last guest."
8. **Finale: the wedding video** — you edit wedding videos in a small studio. Monster: **the same too-tall guest standing behind
   every couple in thirty years of wedding videos** (calls back S2 Ep 8). Ritual: "add the family to the final cut". Twist:
   "You're in the next one." **Made 2026-12-10 (part 24):** ritual changed to the family watching the tape ("Pause it! Who is that?");
   rules "cut him out of every tape" / "never pause on his face"; every cut he stands closer; queued for 2026-12-13. SEASON COMPLETE.

## Credit plan
- 2026-12-02: tier `payg`, 0 credits available without owner consent; owner said they renew on 2026-12-05. Ep 1 (12-06) is built
  in the 12-03/12-04 runs: no-voice if still payg, or wait for a run after the renewal if the queue allows (build it no later than
  the morning of 12-06).
- When renewed: ~850 credits per voiced episode; plan the season so its finale is made with the last credits of the month
  (balance ÷ 1,000 = days of voice left) and switch to no-voice rather than leave a day empty.
