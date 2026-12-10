# IN THIS TOWN — progress log

**NEXT (creator):** 12-13 is queued (S3 finale); the next free date is **12-14 = P5 "Concert season"** (RESEARCH.md v6.9), then
**12-15 = the HINDI cut of #1** (v6.5: same animation, voice Raunak M `oHxj8sUpVpscBK7Mmroq`, Hinglish captions, new cover, Hinglish
title/caption). For the Hindi cut: write `P101H` in `night-shift/engine/scripts.py` with the SAME 12 lines (one Hindi line per English
line; "huss, huss, huss" kept), voice it into `night-shift/p102/audio/`, and copy `part101.js` to `part102.js` with the `K` word indices
re-pointed to the Hindi words (K is built from `Wd(line, wordIndex)`; e.g. K.whistle = the Hindi word for whistle in line 5). mix.py:
`part102 = part101` (it reads only K + this part's own voice for the huss chops: update the three source times in `huss_s`).

## #1 "Everyone got GTA 6" (engine part 101, for 2026-12-12; the allowed v6 rebuild of the 12-12 slot)
**2026-12-10 11:15 IST (creator):** designed; checks before spending credits:
1. Place everyone knows: a mohalla lane at night (every Indian viewer has one) - PASS.
2. That place's familiar figure, wrong in outline: the whistle-blowing night chowkidar, as a giant with a blank (unpainted) face - PASS.
3. The place's ritual is the trap: the chowkidar's whistle round; he stops to breathe and it catches up - PASS.
4. Twist <= 6 words: "They were hiding." / "And I just stopped running." - PASS.
5. Bright opening with the threat in frame 1: game-night toy palette, the giant whole behind him in frame 1 - check with hookcheck after render.
6. First line = place + wrong fact: "In this town, everyone got GTA Six. Nobody's been outside in three weeks." - PASS.
7. Length (P1: 30-45 s), 79 words, 8 tags, 545 characters (P1 budget ~450-550) - PASS.
Clarity test (a stranger, no context): everyone is inside "gaming"; the watchman jogs alone; when he stops, the breathing goes on
behind him; a giant faceless copy of him; the town was hiding from it; he stopped, so it has him. PASS.

**2026-12-10 ~12:00 IST (creator): BUILT and QUEUED for 2026-12-12** (replaces the tent house, which is kept unchanged under
`spares` in queue.json). Engine part 101; output `outputs/in-this-town-p1.mp4` (35.2 s, 6.2 MB, -14.1 LUFS, peak -2.1 dBFS) + `.jpg`;
jsDelivr @ `65bc975` (mp4 200 video/mp4 6,161,729 B; jpg 200 image/jpeg 302,616 B).
- hookcheck: **V 188 191 193 162 160 181 (PASS), S 105 104 106 118 102 94 (avg 105, PASS)** (finalized with `VF_EXTRA="eq=saturation=1.12,"`;
  `finalize.sh` now takes an optional `VF_EXTRA` filter prefix, other parts unchanged).
- Voice: Tate Dalton, one take, 545 credits (balance 4,161). Word timings from the TTS alignment; scribe check matched (0 credits).
- New look (owner v6 / v6.4 style 1): `night-shift/engine/box3d.js` (software 3D: boxes, flat Lambert + coloured point lights, toon
  outlines, hard shadows, fog, decals on faces, depth-sorted wires, glow sprites), `sets_town.js` (seeded mohalla: candy houses, shop
  shutters + signboards, balconies, laundry, water tanks, lamps + pools, wires, scooters, game-light window flicker with PAUSE/HIDE
  states and gamer silhouettes, the last house closing the lane, the gamers' first-floor room that can be seen into, blocky people
  with painted-face decals: chowkidar, giant blank copy, gamer family; breath puffs; sky with a square moon), `memecap.js` (outlined
  meme captions, red circle + arrow, game-pad, DAY 21 calendar, HUSS pops, pause icon, name card, skull, A/B card, freeze FX).
  `render.js`: a part may export `caption` to replace the v4 serif captions (old parts unchanged).
- Shots (32): poster hook (him jogging at us, the giant blank-faced copy behind, red circle at 0.45 s) / the gamer family / drone over
  the flickering lane + pad sticker / gully-cricket stumps with cobwebs / delivery boxes up to the door + DAY 21 / "Except me" freeze-zoom /
  name card / 3 HUSS angles / whistle at doors / drone with the giant circled / the giant peeking in at the family's window ("Nobody looks
  up") / the last house / arrive + stop / ECU held breath with red "huss" from behind / freeze + record scratch / eye slide / reveal
  (low front, the giant bent over him) / in-my-rhythm two-shot / every window freezes + pause icon / the family crouched behind the sofa /
  curtains + lights out in a wave / the blank face comes down / black + skull / outro loop: the giant runs the round wearing his face
  and cap, A/B card "Open your door for him? A) OPEN B) HIDE".
- Sound: original 140 bpm phonk/Jersey-club beat (synth 808 + sub, clap, hats, our own cowbell riff) with our huss breaths chopped in;
  intro = the riff muffled + chiptune bleeps from the windows + two sets of footsteps (his + a heavy one in the same rhythm); beat sinks
  on the stop, record scratch on "didn't stop", drops on "behind me" with the giant's huss in sync, tape-stops on "paused", returns for
  the loop. No other creator's audio.
- Caption: send line "Send this to the friend who hasn't left the house since GTA 6 came out." (running SENDS test).
