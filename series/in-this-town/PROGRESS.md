# IN THIS TOWN — progress log

**NEXT (creator, updated 2026-12-16 03:45 IST):** queued: **12-16 #4 "Snow Day"**, **12-17 #5 "Half"** (below). The next free date is **12-18**.
ElevenLabs is still **payg** (owner rule: no spend); `account_get_usage` first every run. #2 "The Better Son" never went out on Instagram (the 12-14
scheduled runs hit the Claude usage limit); its entry is still `queued`.
**How to make #6 (copy ep5, it is the new quality bar):** 40-45 s, ~110 words, a new event every 3-5 s. Steps: prompts -> `localgen.py` plates (5 steps,
768x1344, ~3 min each) -> `depth.py` -> `scene.py paint` (our monster as a LAYER behind the kid) -> `localgen.py --hires` blend (strength 0.34-0.36,
1088x1920, 5-9 min each) -> `collect.py` -> voice with `cbx_takes.py` + `vo_pick.py` -> `build.py` (sound) + `shots.py` (pictures). Whole run ~2.5 h.
**#6 idea (12-18 to 12-23 only, Christmas):** "In this town, the doll on the shelf moves every night. You never move it back." NIGHT 1 / NIGHT 2 / NIGHT 3.
OUR OWN doll design (never the branded elf, its name, suit or logo). Otherwise the IRL STREAM format (v8.5).

## #5 "Half" (winter; for 2026-12-17; creator run 2026-12-16 01:12-03:45 IST)
Sources: `in-this-town/ep5/` (script.txt, vo_lines.json, cbx_takes.py, vo_pick.py, audio/ with the takes, localgen.py, prompts*.json, fix_plates.py,
porch_red.py, bed_scene.py, back_heads.py, depth.py, scene.py + scenes.json, collect.py, engine25.py, build.py, shots.py, spots.json, img/ masks/ depth/,
qa_sheet.jpg). Output `outputs/in-this-town-p5.mp4` (39.9 s, 17.6 MB, -14.5 LUFS, peak -0.7 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `a5bce66`
(mp4 200 video/mp4 17,612,782 B, byte-identical; jpg 200 image/jpeg 383,158 B).
- **Story (standalone; also Part 2 of #4, whose last line is "It wants half."):** "In this town, if a snowman asks for half, you give it half." His
  snowman won $500 and wants two fifty; "I said no. It's snow." First night every snowman on the street turns to face his house, second night they are in
  the yard, third night something tall breathes at his window. He pays, plus a tip. By morning the money is still there, the front door is open, there is
  snow on the stairs: "It never wanted the money. It wanted half the bed. Anyway... I sleep on the left now. It snores." (huss = the snore).
- **Why 39.9 s (changed on purpose):** the 12-16 review: none of our 11 reels under 15 s average watch passed 172 reach. A 12-14 take of a 29 s version
  was replaced (kept as `audio/v1_seg*.mp3`).
- **v8 recipe check:** rule in the first words (PASS); catch / reason / break / nights / twist / dark-funny last line (PASS); same hero (PASS; he looks a
  little older in two pictures); fast chopped huss, two triplets + a slow pitched-down set as snoring (PASS); AI pictures only, code adds captions, bubbles,
  badges, frost, snow (PASS); global setting (PASS); voice: free local (payg).
- **Frame 1:** bright, the whole snowman leaning over the worried kid, the stick hand coming in at 0.25 s. hookcheck V 138-172 (PASS), S 85-108 (avg 94,
  just under the soft target of 100).
- **Clarity test:** whisper on the final file returns every line. A stranger gets: the rule, the prize, he refuses, three nights, he pays, it is in the
  house, it wanted the bed, it snores. PASS.
- **New in the engine:** (1) real layers: the depth map cuts out the kid, the monster is painted on its own layer, so it leans in, reaches, turns around
  and breathes while the camera moves past it (the owner's "these are just photos" note); (2) single pictures move in 2.5D from their depth map; (3) the
  crowd jumps closer in three blackouts; (4) a hidden figure in the dark hallway from 26 s (comment bait, not explained); (5) new voice: **Chatterbox**
  (MIT licence, its built-in voice). Pitch movement 4.7 semitones vs Adam's 5.4 and Kokoro's 3.0-3.5. Short lines alone come out garbled, so lines are
  spoken in pairs, 2 takes each, whisper picks. Not listened to by a person yet.
- QA: contact sheets and full-size frames looked at; fixed: a second little face the model put under the hood, a would-be logo on the hoodie, a two-headed
  trophy picture (re-made), a hood with holes in its cut-out, frost covering the kid, a green porch in front of a red house, cropped faces, a speech bubble
  over the eye, the kid smiling after the blend (first face put back).
- Cost: **0 credits.**

## #4 "Snow Day" (winter; for 2026-12-16; creator run 2026-12-13 01:15-02:50 IST)
Sources: `in-this-town/ep4/` (script.txt, gen_vo.py, whisper_words.py, localgen.py, prompts*.json, paint_snowman.py, behind_glass.py,
bed_blocked.py, reface.py, dehoodie.py, build.py, shots.json, spots.json, img/ (the 8 final pictures), plates/ (the unpainted backgrounds),
audio/, qa_sheet.jpg). Output `outputs/in-this-town-p4.mp4` (28.4 s, 16.9 MB, -14.2 LUFS, peak -0.6 dBFS, h264 1080x1920 + AAC) + `.jpg` cover;
jsDelivr @ `d898f61` (mp4 200 video/mp4 16,919,082 B; jpg 200 image/jpeg 460,282 B).
- **Story (standalone, topical: snow days):** "In this town, you never build a snowman taller than you. Because they don't stay in the yard."
  The biggest snowman wins $500, so he uses a ladder (ten feet, coal eyes, coal smile); at three the room goes dark, something tall blocks the
  window, breathing (huss); by morning it is back in the yard, same smile, just taller than the house. "Anyway, I won the five hundred bucks.
  It wants half." End card PART 2? / IN THIS TOWN #4. 80 words.
- **v8 recipe check:** rule in the first words (PASS); catch / reason (prize money) / break (ladder) / night / twist / dark-funny last line
  (PASS); 28.4 s (PASS, 28-32 s); same hero, the red-hoodie kid (PASS); fast chopped huss, two triplets, pitched down + echo, red HUSS pops
  (PASS); AI pictures only (PASS: 8 local pictures; code adds only captions, the meme circle, the $500 sticker, frost, breath fog, snow);
  global setting (PASS); voice: Kokoro `am_michael` (payg).
- **Applied from the 12-13 review:** frame 1 = bright daylight, the whole too-tall snowman (taller than the house) centred-right with the kid
  looking up and a red meme circle on its face from 0.25 s; hookcheck V 147-160 (PASS; #1's opening was dark), S 60-65 (below the soft
  target of 100: snow is pale; lifted with eq=saturation 1.28). YouTube title in the "taller than <place object>" shape.
- **Clarity test:** whisper on the final mix returns every line word for word ("coal" is heard as "cold"; the captions and the ladder picture say
  coal). A stranger gets: the rule, why (they wander), the prize, the ladder, the night visit at the window, it grew, the joke. PASS.
- **Pictures (0 credits):** S_street (snowmen standing in the street with footprints) and B_bed straight from text; H_hook / G_reveal = our
  5-ball snowman with the red hat and scarf painted on generated yard plates, img2img 0.42 at 1088x1920; L_built = the model's ladder scene with
  our face (inpaint + repaint), img2img 0.35; W_win / K_end = the head painted behind the window glass only (frames, lamps and the kid stay in
  front), img2img 0.40 / 0.38; B_bed_blocked = the moonlit window filled by the head. Rejected: a snowman that looked like a famous film
  character (twig hair, buck-tooth grin), top-hat versions, a "snowman" of black rocks, a human-faced egg on the sill, a money ruff.
- QA: contact sheets of the test frames and the final file looked at; fixed: the series tag colliding with the meme circle (moved below the
  captions), the frost texture (spidery -> fine ferns, the face stays visible), the cover title over the face (moved into the 3:4 grid crop),
  a would-be logo the model printed on the hoodie (cloned out).
- Cost: **0 credits.**

## #3 "Fire Watch" (Christmas; for 2026-12-15; creator run 2026-12-12 01:15-02:40 IST)
Sources: `in-this-town/ep3/` (script.txt, gen_vo.py, whisper_words.py, localgen.py, prompts.json, edit_newdad.py, clean_chimney.py,
sketches.py (rejected roof layouts), build.py, shots.json, spots.json, img/ (the 7 final pictures), audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p3.mp4` (29.7 s, 17.9 MB, -14.6 LUFS, peak -1.4 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `9431d3f`
(mp4 200 video/mp4 17,876,409 B; jpg 200 image/jpeg 418,405 B).
- **Story (standalone, topical: Christmas):** "In this town, Christmas week, you keep the fire burning all night. Because what comes down the
  chimney... isn't Santa. It's taller." The family takes shifts; the kid's 4 o'clock shift, he games, the controller dies, he closes his eyes
  "one second", the fire goes out, huss from the chimney, "In the morning, Dad was gone. But we had a new one. Mom says he doesn't even need a
  ladder for the star." End card PART 2? / IN THIS TOWN #3.
- **v8 recipe check:** rule in the first words (PASS); catch / reason / break / twist / dark-funny last line echoing #1's "mom says" (PASS);
  82 words, 29.7 s (PASS, 28-32 s); same hero, the red-hoodie kid (PASS); the whole wrong figure in frame 1: the faceless thing in a Santa hat and
  an ugly Christmas sweater, tight then pulling out (PASS); fast chopped huss, two triplets, pitched down with echo, red HUSS pops (PASS); AI
  pictures only (PASS: 7 new pictures made locally; only captions, eyelids, soot, fire flicker/die and the light twinkle are done in code);
  global setting (PASS); voice: Kokoro `am_michael` (ElevenLabs payg), same as #2.
- **Clarity test:** whisper on the final mix returns every line word for word (after ducking the beat ~5 dB under the words; before that
  "shifts" came out as "ships"). A stranger gets: rule, why, his shift, he dozes, the fire dies, it comes down, Dad replaced, the joke. PASS.
- **New in the edit:** the POV blink (eyelids close twice over the fire, open on a dead fire), the fire dying on the picture (mask + cold
  grade), living fire flicker, twinkling tree lights, falling soot in the flue, match of the faceless head (hook) and the reveal (loop to
  frame 1), an original 140 bpm trap beat with a music-box figure on the public-domain "Shchedryk" (Leontovych, 1916) bell motif and
  sleigh-bell hats, tape-stop + hiss when the fire dies, a slow detuned music box for the morning, music ducked under the voice.
- **Pictures (all 0 credits, made on this machine):** B_fire, D_game, E_sleep, H_morning straight from text; I_newdad2 + J_star = the model's
  ordinary man re-painted (blank egg face, grey hands) then img2img 0.42; G_chimney = img2img of a rough flue layout, face blanked, model's
  "fingers" painted out. Rejected: roof shots (cute snowman / grinning cartoon ghost), a real-looking man's face, an "asleep" picture whose
  eyes stayed open (replaced by the POV blink).
- QA: contact sheets of the test frames and the final file looked at; fixed: mirrored edges at the top of the star shot (camera now clamped
  inside the picture), the stove fire still burning in the morning shot, the over-bright chimney face (highlights compressed, zoom eased),
  the caption sitting on the kid's mouth (framing), cover title over the hat.
- Cost: **0 credits.**

## #2 "The Better Son" (Part 2 of "Replaced"; for 2026-12-14; creator run 2026-12-11 01:15-01:40 IST)
Sources: `in-this-town/ep2/` (script.txt, gen_vo.py, build.py, whisper_words.py, audio/ with the voice + word timings, qa_sheet.jpg).
Output `outputs/in-this-town-p2.mp4` (28.7 s, 16.9 MB, -14.5 LUFS, peak -0.8 dBFS, h264 1080x1920 + AAC) + `.jpg` cover;
jsDelivr mp4 @ `1f55a24` (200 video/mp4 16,851,402 B), jpg @ `471f027` (200 image/jpeg 397,138 B). (The first mp4 commit `471f027`
held a JSON file by mistake; `1f55a24` is the real video and the one in the queue.)
- **Story:** told by the tall copy that replaced the kid in #1: "In this town, if you stop moving after midnight... you get replaced.
  I should know. I'm the one who replaced him." He lives the kid's life ("His mom says I'm a way better son"), the real kid runs past
  the window every night (his huss) waiting for him to stop; the power goes out, the whole town stops moving, huss from every street:
  "He wasn't the only one waiting. Now I'm the one outside. And his mom wants the tall one back." End card PART 3? / IN THIS TOWN #2.
- **v8 recipe check:** first words = the town rule (PASS); catch / reason / break / twist / dark-funny last line (PASS); 80 words,
  28.7 s (PASS, 28-32 s); same hero (red hoodie kid) + the tall copy (PASS); fast chopped huss, two triplets, second set pitched down
  with echo, HUSS pop-ups (PASS); AI pictures only, nothing code-drawn (PASS: the six paid #1 stills; only captions, breath clouds and
  the light changes are done in code); global setting (PASS); voice: NOT Adam (ElevenLabs on payg) -> the owner-tested free Kokoro
  fallback `am_michael`, sped up the same way; a new narrator (the copy) makes the new voice part of the story.
- **Clarity test (stranger, zero context):** the rule, then "I'm the one who replaced him" = the narrator is the monster; he enjoys the
  stolen life; the real kid outside wants it back; a power cut stops everyone; many runners were waiting; the copy is out, and the mom
  prefers the tall one. PASS (whisper on the final mix returns every line word-perfect over the beat).
- **New in the edit:** power cut done on the pictures (masks on the lit windows / lamps, the TV and the monitor; the town goes dark in
  a wave from the far end toward the camera, the monitor flickers off), breath clouds blooming at every door on the dead street,
  the second huss set as red HUSS pops that pile up all over the frame, captions held through short pauses (no blank flicker), a
  small "PART 2" tag for 2.6 s, the #1 beat with a new answer bar, tape-stop + thunk when the power dies, sparse beat back for the end.
- QA: contact sheets of the test frames and the final file looked at; fixed the too-dark dead town / family (brighter moonlit grade),
  breath-cloud placement on the sidewalks, the end card moved below the window.
- Cost: **0 credits.**

## #1 (queued 12-12 = the owner-session AI cut "Replaced", `in-this-town/ep1/`, `outputs/in-this-town-1-replaced-v2.mp4`). The creator build below, "Everyone got GTA 6" (engine part 101), is kept as `spare_creator_version`
### creator build "Everyone got GTA 6" (engine part 101)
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
