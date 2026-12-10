# Series 6 — NIGHT SHIFT · Season 4 "Every Family Has One" (standalone episodes, from 2026-12-14)

**Owner directive v6 (2026-12-10): Season 4 episodes are now the P0 (control) slots of the experiment rotation (12-14, 12-19, ...),
and any of them can be made as a P2 BHOOT KAHANI (Hindi) episode instead. The other days go to P1/P3/P4. See RESEARCH.md v6.**

Slug: `night-shift-4` · Workspace: reuse `night-shift/engine` (same v4 engine). Season 4 episode n = engine part 24+n
(`night-shift/p25` = S4 Ep 1 ...); outputs `outputs/night-shift-4-p<n>.mp4/.jpg`. Render: `cd night-shift/engine && node render.js
<24+n> ...`, `python3 mix.py <24+n>`, `bash finalize.sh <24+n> NIGHTSHIFT4`. Caption name: `NIGHT SHIFT`. Designed 2026-12-10 from the
Season 3 post-mortem (RESEARCH.md) and ANALYTICS 2026-12-10. Read RESEARCH.md top (v5 wedding recipe) and the S3 post-mortem first.

## Why "Every Family Has One"
Instagram tests every reel on ~1,000 accounts; only reels people SEND go further (baraat: 16 shares -> 11,482 plays; the rest 0-3 shares
-> ~1,300). People send a reel to the person it reminds them of. So each episode is built on ONE relative every Indian family has, at a
wedding or family function (still peak wedding season), made wrong in outline, and the IG caption's send line names that relative ("Send
this to the uncle who ..."). The wedding world stays (our best skip rates); the job/role is now the viewer's normal part in that
relative's ritual. Each episode stands alone.

## Format (S3 format, plus the relative; every episode 55-60 s)
- v4 look, serif sentence-case captions, grain + bloom + handheld, each episode its own palette, the time once in the world.
- Frame 1 passes `python3 night-shift/engine/hookcheck.py` (every sample V >= 130, avg S >= 100): bright, warm, the relative WHOLE and
  centred, >= half the frame height, moving within 0.5 s; italic hook title (<= 6 words) naming the relative. No dark beat before 6 s.
- Setup (12-09 rule): NO stand-alone "You are the ..." line and NO note card. Line 1 = the relative + the wrong fact; line 2 = an
  escalation by ~7 s; the 2 rules are one caption each over action shots (you doing the ritual, the relative reacting) within 8-13 s.
- Rule 1 kept in action, rule 2 broken by doing that relative's ritual ("Every nephew does it. You ...").
- Twist <= 5 words about "you", and NOT always the role swap: also "you're next", "it was never her", "it's your wedding", etc.
- A/B over the last scary shot ("Just type A or B"), loop cut to frame 1.
- IG caption: hook paragraph, `NIGHT SHIFT · Season 4 · Episode n (Every Family Has One)`, the A/B line, **"Send this to the <relative>
  who ..."** (the send line is now part of the format), "New shift tomorrow, 3 PM.", the 3 hashtags.
- YouTube title: "At my cousin's wedding, the <relative> <wrong outline, 'taller/longer than <place object>' when true> | NIGHT SHIFT
  #shorts" (<= 100 chars).
- Voice: run the PLAYBOOK 4.3 download test first. Network OK + credits -> voiced (eleven_v4, Jack, 120-145 words, <= 8 tags, ~850
  credits). No network -> no-voice (`nv_timeline.py`), 0 credits.

## Episodes (original; order may change with the analytics)
1. **The naagin-dance uncle** (sangeet / baraat dance floor). Every wedding has the uncle who drops to the floor for the naagin dance.
   Wrong outline: his body keeps sliding out of his kurta, longer than the dance floor, coiling under the chairs; head raised, hands as the
   hood. Ritual trap: a cousin always plays the "been" with a hanky. Rules: 1) Keep the dhol going. 2) Never play the been for him.
   "Every cousin does it. You play the been." Twist: "Now you can't stand up." Send: "...the uncle who does the naagin dance at every
   wedding." YT: "At my cousin's wedding, the naagin-dance uncle was longer than the dance floor".
2. **The shagun table** (the entrance table). The uncle who writes every envelope in his register. Wrong outline: six arms, all writing.
   Rules: 1) Every envelope goes in the box. 2) Never sign his register. Trap: "Beta, sign here also." "Every guest does it. You sign."
   Twist: "You're in his register." Send: "...the uncle who counts every shagun envelope."
3. **"Shaadi kab hai?" aunty** (any function). The aunty who asks every young guest when they're getting married. Wrong outline: her face
   is on both sides of her head; she is always facing you. Rules: 1) Smile, say "soon, aunty". 2) Never tell her a date. Trap: "Bata na,
   date bata!" "Every nephew does it. You say: next year." Twist: "Your wedding is tonight." Send: "...the aunty who asks everyone when
   they're getting married."
4. **Joota chupai** (the bride's sisters hide the groom's shoes). The bride's sister who leads the gang. Wrong outline: her feet face
   backwards (the chudail sign everyone knows). Rules: 1) Never let go of the shoes. 2) Never look at her feet. Trap: she drops her
   payal at your feet. "Every brother does it. You look down." Twist: "Now your feet face backwards." Send: "...the sister who hid the
   groom's shoes."
5. **Nani's kitchen** (the family function kitchen at night). Nani frying puris for everyone, tiny at the stove. Wrong outline: her
   shadow on the wall is taller than the house and moves on its own. Rules: 1) Eat whatever nani gives. 2) Never take the last puri.
   Twist to write (<= 5 words, not a swap). Send: "...the nani who never lets anyone leave hungry."
6. **The selfie cousin** (the stage after the pheras). The cousin who takes a hundred group selfies. Wrong outline: her phone arm reaches
   up into the ceiling for the "selfie from above". Ritual: "Squeeze in, everyone! One more!" Twist to write. Send: "...the cousin who
   takes a hundred selfies."
7-8. Open: pick from the analytics (which relative got sends). Finale candidate: **the whole family photo at the next wedding**, every
   relative from Ep 1-6 in one bright frame (bonus callback; still standalone).

## Credit plan
- 2026-12-10: 4,706 credits left (starter, reset 2027-01-06 00:49 IST) = ~5 voiced episodes, but the shell has had no network since
  12-08, so voice can't be downloaded. Until it can: no-voice (the baraat, our best reel, is no-voice). When network returns: voice the
  episodes in order, keep ~850 for the finale; after the 01-06 reset, plan the month (real voice cost x days first).
- Running tests carried in: SENDS (caption line; S3 Ep 6-8, now built into the format; judge S4 Ep 1-3 shares per 1,000 reach against
  S3 Ep 1-5's 0-3) and the setup-leak fix (S3 Ep 7-8: IG avg watch, YouTube 5-12 s slope). One new change per episode after Ep 1.
