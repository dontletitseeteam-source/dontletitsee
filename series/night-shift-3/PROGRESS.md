**2026-12-10 ~12:10 IST (creator): Ep 6 (vidaai, posts 12-11) is now VOICED** (RESEARCH v6's optional step after the 12-12 P1 rebuild): the paid 12-08 take `RXk3CYJnqFk1akpHvrvZ` + a scribe transcript (0 credits) -> `P22` in scripts.py with the same 18-line structure as NV[22], so part22.js re-timed itself; 55.0 s, -14.2 LUFS, peak -1.2 dBFS, hookcheck V 178-185 / S avg 122 PASS; SFX pulled 4-9 dB under the voice in mix.py. Output `outputs/night-shift-3-p6v.mp4` (jsDelivr @ `936e733`, 200 video/mp4 9,857,054 B); the 12-11 queue entry's video URLs now point to it (caption, cover, statuses unchanged). The no-voice file `outputs/night-shift-3-p6.mp4` and `p22/timeline_nv.json` are kept.

**2026-12-10 ~12:00 IST (creator): Ep 7 (tent house, `night-shift-3-p7`) no longer posts on 12-12: owner directive v6 allowed rebuilding that slot, and In This Town #1 took it. Ep 7 is unchanged under `spares` in queue.json (date "spare"), ready for any empty day.**

# NIGHT SHIFT Season 3 "Shaadi Season" — progress log

**OWNER SESSION 2026-12-10 06:05 IST: network is back (owner allowed all domains). The paid Ep 6 take `RXk3CYJnqFk1akpHvrvZ` is now
saved as `night-shift/p22/audio/vo.mp3` (53.6 s; script `night-shift/p22/audio/vo_prompt.txt`; transcript not made yet). A voiced
rebuild of Ep 6 for 12-11 is optional and only after the 12-12 P1 "In This Town" rebuild (RESEARCH.md v6).**

**SEASON 3 COMPLETE (2026-12-10 ~01:55 IST): all 8 episodes queued (last one 2026-12-13). Post-mortem in `series/RESEARCH.md`. Next series:
`series/night-shift-4/SERIES.md` (Season 4 "Every Family Has One"), Ep 1 for 2026-12-14 (engine part 25).**

**DONE 2026-12-10 ~01:50 IST (continuation task): S3 Ep 8 FINALE "The wedding video" QUEUED for 2026-12-13 — NO-VOICE, 0 credits.**
The shell still has no network (elevenlabsusercontent.com and jsDelivr both `000`, PLAYBOOK 4.3), so no voice was bought.
`account_get_usage`: starter, 26,129/30,835 used (4,706 left, unchanged), reset 2027-01-06 00:49 IST.
- Story: you edit wedding videos at "Lucky Video Mixing". Thirty years of tapes (1996, 2004, 2011, 2019), each a different family on the
  stage, and the same man behind every couple, taller than the backdrop, never older (the S2 finale's man, now a callback). Rules: cut him
  out of every tape / never pause on his face. Every cut, he stands closer (stage front, then the aisle, his long neck stooping his face
  towards the lens). Tonight's tape is your cousin's wedding; he's nearest the camera with his back to it. Your aunty: "Pause it! Who is
  that?" "Every family does it. You pause on his face." Everyone on the tape freezes; he turns his head round to the camera, grinning. The
  studio's power goes out, the CRT stays on, he walks towards the lens frame by frame, his palm covers it. Power back: your chair is empty,
  spinning; on the tape YOU stand behind the couple; it jumps to a wedding that hasn't happened yet (FEB 14 2027): "You're in the next one."
  He edits the tapes in your chair (his long grey neck out of your khaki collar, head turning round to grin).
- Applied from ANALYTICS (12-09 / 12-10): no stand-alone role line and no note card (the setup-leak fix from Ep 7 is kept, not re-tested):
  the tapes switch on every date word (4.5 / 4.9 / 5.2 s), all three faces turn to the lens at 7.0 s, the rules ride on the CUT key, the
  CRT and fast-forward; ONE whole wrong body centred in frame 1 with his head snapping to the camera at 0.25 s; YT title "taller than the
  backdrop" shape; SENDS caption line "Send this to the cousin whose wedding is next."
- New: `night-shift/engine/sets_video.js` (YEARS: per-tape family palettes + tints + camcorder date stamps; `tape()` = the S2 Ep 8 stage
  (sets_photo) with the family re-coloured per year; `man()` = the tall man with legs, stoop (`head` on a bending neck), `turn` (back of
  the head -> face, with whorl, strands, ears), `grin`, `glow`, `you` (your khaki shirt + scared face); `pose(c)` = behind the couple ->
  stage front -> aisle -> filling the lens; `vhs()` = scanlines, tracking band, PAUSE jitter, FF bands, static, PLAY/PAUSE/FF labels with
  drawn icons (the mono font has no ▶/❙❙), orange date stamp; the studio: mint wall, tube light, "LUCKY VIDEO MIXING" sign, tape shelf,
  framed wedding photos (each with a tall figure behind the couple), calendar, desk, two VCRs, beige CRT with a marigold garland, edit
  controller; `chairBack` (you / empty + spinning / him with his neck out of your collar); `controls` (CUT / pause / play / FF keys, your
  hand or his long grey finger); `cassette` ("Riya weds Karan 12.12.2026"); `face`; `aunty` (pointing, shouting); `palm`), `part24.js`
  (31 shots), `nv_timeline.py` NV[24], `mix.py part24` (the band as a camcorder recorded it: Kafi-ish shehnai line over a 92 bpm dhol,
  band-passed with wow/flutter + hiss; static + VCR head clunk on every tape switch; plastic key clicks; FF squeal + whirr; PAUSE = band
  stops dead, a jittery pause buzz + tube hum + heartbeat; neck creak + smile stinger on the turn; tube flicker + lights-off; frame-advance
  click + thud on each of his 5 steps; power back = the band slower and a semitone flat).
- Output: `outputs/night-shift-3-p8.mp4` (57.75 s, 10.4 MB, -14.8 LUFS, peak -0.7 dBFS) + `.jpg`; jsDelivr @ `dc29d0f` (mp4 206 video/mp4
  10,438,907 B; jpg 200 image/jpeg 553,063 B, bytes match; the jpg gave one transient 403 "Package size exceeded the configured limit of
  50 MB" before 200; checked from the Composio workbench).
- hookcheck: **V 153 154 154 154 148 149 (PASS), S 161 157 156 156 164 142 (avg 156, PASS)**.
- QA: test sheet of every set piece, then 42 stills, 8 re-checks, then the final MP4 every 2 s. Fixed: ▶/❙❙ rendered as boxes (drawn icons
  now), the stooped neck reading as a pole/handle (short hump into the top of the head), the back of his head reading as a black hole
  (whorl, strands, ears, nape), the cassette starting off-frame, the CUT finger between keys, the hook stacking caption + title + date
  (caption raised to y 1430), the triptych date stamps under the caption, the red twist caption on the red stage (caption band 0.8 on tapes).
- Clarity test: (a) "You edit wedding videos; in thirty years of tapes the same too-tall man stands behind every couple and never gets
  older. The rules: cut him out, never pause on his face, but every cut he stands closer. Your aunty asks you to pause your cousin's wedding
  tape to see who he is; you pause, he turns to the camera, the power goes out, he walks up to the lens and covers it, and when the lights
  come back your chair is empty and you're the man behind the couple in the tapes, even in next year's wedding, while he edits in your
  chair." (b) captions + 2 s stills alone retell it: PASS.
- v5 checks: 1 place = the wedding stage, seen in the wedding videos every family watches (PASS); 2 figure = the relative behind the couple,
  taller than the backdrop, whole and centred from frame 1 (outline, PASS); 3 trap = the family ritual of watching the wedding video: "Pause
  it! Who is that?" / "Every family does it. You pause on his face." (PASS); 4 twist "You're in the next one." (5 words, PASS); 5 bright
  warm opening, head snaps to the camera at 0.25 s with a tracking glitch, italic title "He's in every wedding video." (PASS); 6 two-sentence
  setup "Thirty years of wedding videos. / The same man behind every couple." (PASS); 7 57.75 s, 2 rules, 119 words on screen (PASS).
  Dark only 34.6-43.0 s (studio power cut).
- Choice: **Which rule would you break? A) cut him out  B) pause on his face** ("Just type A or B").
- YT title: "In every wedding video since 1996, one man was taller than the backdrop | NIGHT SHIFT #shorts" (93 chars).
- Votes: standalone episodes do not wait on votes; comments: 1 on the buffet (IG), 0 elsewhere (ANALYTICS 12-10).

**2026-12-09 ~11:15 IST (continuation task, second run of the day): NO BUILD. Queue full to 12-12 (Ep 4-7 queued; Ep 8 is for 12-13 =
today+4, outside the build window). Today's analytics review (01:20) and the Monday research scan (12-08) are already done.
`account_get_usage`: starter, 26,129/30,835 used (4,706 left, unchanged), reset 2027-01-06 00:49 IST. The shell still has no network
(elevenlabsusercontent.com and jsDelivr both `000`), so the optional voiced rebuild of Ep 6 from take `RXk3CYJnqFk1akpHvrvZ` was NOT done;
the no-voice Ep 6 stays queued for 12-11. No pre-11-22 episode is queued, so no RESEARCH.md rebuild applies. Still open: the haldi reel
(night-shift-3-p2, 12-07) is `queued` on Instagram (poster failure, logged in ANALYTICS 12-09); posting is the Instagram task's job.
Next: Ep 8 FINALE "The wedding video" for 2026-12-13 (engine part 24) in the 12-10 runs; network test first; no network -> no-voice.**

**DONE 2026-12-09 ~01:45 IST (continuation task, first run after the original creator task ended): S3 Ep 7 "The tent house at dawn" QUEUED
for 2026-12-12 — NO-VOICE, 0 credits.** The shell still has no network (elevenlabsusercontent.com and jsDelivr refused, PLAYBOOK 4.3), so no
voice was bought. `account_get_usage`: starter, 26,129/30,835 used (4,706 left, unchanged), reset 2027-01-06 00:49 IST.
- Applied from ANALYTICS 12-09 (the one video change): the first v5 YouTube curves (exam hall, family photo) lose ~50 pts at 5-12 s on the
  "You are the ... / Rule one / Rule two" stretch. This episode has NO stand-alone role line and NO note card: line 2 is an escalation ("And
  every snore, his neck grows a little more.", neck +170 px, crows burst off the roof at 6.2 s), the rules are one 5-word caption each over
  action (you swinging a chair onto the stack; his sleeping face, eyelids twitching), 8.0-12.1 s, and his neck grows on 7 snores (0.15 s,
  2.7, 4.8, 6.2, 11.6, 14.7, 21.6 s). Judge on IG avg watch vs Ep 1-6 and the YouTube 5-12 s slope. SENDS caption test continues: "Send this
  to the uncle who always falls asleep at every wedding."
- New: `night-shift/engine/sets_tent.js` (dawn sky + city rooftops with water tanks, sun rising over the episode; the half-dismantled
  shamiana: cream side walls, bamboo frame wrapped red/white, striped gable open in the middle, valance, marigolds, bulb strings; red dhurrie,
  petals, cups; white chair covers with red-gold sashes; towers of red plastic chairs; THE UNCLE: seated in the last chair, beige shawl,
  checked muffler, mustard monkey cap, neck as a bezier with creases, `neck` / `head` / `arcY` (bend) / `fallen` / `you` / `part`
  (head drawn in front of the roof); breath mist on every snore; the tent man in a white vest + gamchha (`tentMan`, poses stand / lift /
  stack / pull; `him` + `muffler` for the uncle in your vest); `youFace`; the Lucky Tent House register (tally, 299 circled); `clothDrop`;
  `underCloth`; `scene`), `part23.js` (29 shots), `nv_timeline.py` NV[23], `mix.py part23` (morning shehnai on a Bhairav-ish phrase +
  harmonium drone, synthesised birds and crows, a synthesised snore + neck creak + bulb rattle on every growth, plastic-chair clacks,
  pencil tally, chair scrape + body thump, bamboo clatter + cloth whoosh; under the cloth = heartbeat + skin sliding; after = the shehnai a
  semitone flat and slower).
- Output: `outputs/night-shift-3-p7.mp4` (56.6 s, 10.2 MB, -14.0 LUFS after +1.4 dB/limiter (was -15.2), peak -1.2 dBFS) + `.jpg`;
  jsDelivr @ `049bb9c` (mp4 video/mp4 10,162,843 B + jpg 510,064 B, bytes match; checked from the Composio workbench).
- hookcheck: **V 200 200 200 200 196 197 (PASS, brightest opening yet), S 115 111 111 111 94 93 (avg 106, PASS)** (white chair covers
  pull saturation below the recent 126-156; still above target).
- QA: 3 contact sheets (32 + 32 stills, then the final MP4 every 2 s). Fixed: black sky (nested colour mix returned rgb()), rooftop
  antennas that read as crosses (now dish antennas), the chair under him too big, the neck reading as a bamboo pole (now pink flesh with a
  shadow side + creases, poles greener-gold), the monkey cap reading as straw, the head hidden behind the rafters (now drawn in front of the
  roof, 1.8x), close-ups aimed at the wrong height after he falls, caption contrast on the red floor (band 0.7), the tent man cut off in
  the pull shot, bloodshot eyes for the reveal, the uncle's muffler on him in your vest (so you can tell who he is).
- Clarity test: (a) "After a wedding you take the tent down at sunrise. One uncle is still asleep in the last chair, and every snore his
  neck grows until his head is above the tent. The rules: stack every chair, never wake him. 299 chairs are stacked; the last one is
  under him, so you pull it, his eyes open, his neck bends down to your face, the tent falls on you, and when the cloth lifts you're in the
  chair with the growing neck while he stacks chairs in your vest." (b) captions + 2 s stills alone retell it: PASS.
- v5 checks: 1 place = the wedding tent the morning after (PASS); 2 figure = the last guest asleep in his chair (every wedding has him),
  neck taller than the tent, whole body centred from frame 1 (outline, PASS); 3 trap = the tent house count: "Every tent man does it. You
  pull the chair." (PASS); 4 twist "Now you're the last guest." (5 words, PASS); 5 bright warm dawn opening, the snore + neck jump +
  bulb rattle at 0.15 s, italic title "His neck rose above the tent." (PASS); 6 two-sentence setup "The wedding is over. One uncle is
  still asleep." / "And every snore, his neck grows a little more." (PASS); 7 56.6 s, 2 rules, 112 words on screen (PASS). Dark only under
  the cloth, 35.3-41.1 s.
- Choice: **Which rule would you break? A) leave his chair  B) pull the chair** ("Just type A or B").
- YT title: "At my cousin's wedding, the last guest's neck was taller than the tent | NIGHT SHIFT #shorts" (92 chars, "taller than" shape).
- Votes: standalone episodes do not wait on votes; comments are still 0 on every reel (ANALYTICS 12-09).
- Next: **Ep 8 FINALE "The wedding video" for 2026-12-13 (engine part 24)**, build in the 12-10 runs. Test the network first; voice only if
  the take can be downloaded (4,706 left ≈ 5 voiced episodes), else no-voice. After queuing it: mark this file COMPLETE, write the Season 3
  post-mortem in RESEARCH.md, design Season 4 (run the competitor scan first: due Thursday 12-10/11, the 12-08 YouTube search hit quota).

**2026-12-08 ~11:15 IST (creator run): NO BUILD. Queue full to 12-11 (Ep 3-6 queued). Today's analytics review and the Monday research
scan were already done in the 01:20 run. `account_get_usage`: starter, 26,129/30,835 used (4,706 left, unchanged since 01:30), reset
2027-01-06 00:49 IST. The shell still has no network (elevenlabsusercontent.com and jsDelivr refused by the proxy), so the optional voiced
rebuild of Ep 6 from take `RXk3CYJnqFk1akpHvrvZ` was NOT done; the no-voice Ep 6 stays queued. Next: Ep 7 "The tent house at dawn" for
2026-12-12 (engine part 23) in the 12-09 runs; test the network first (PLAYBOOK 4.3); no network -> no-voice, 0 credits.**

**DONE 2026-12-08 ~01:55 IST (creator run): S3 Ep 6 "The vidaai car" QUEUED for 2026-12-11 — NO-VOICE (voice paid but not downloadable).**
- Voice: generated BEFORE the download path was tested (lesson, now in PLAYBOOK 4.3): eleven_v4 Jack, 808 chars, 141 words, 7 tags,
  generation `RXk3CYJnqFk1akpHvrvZ` in flow `YHXGyGdZN9LOCZNvIo1D`, 53.6 s, script `night-shift/p22/audio/vo_prompt.txt`. REAL
  `account_get_usage` 25,321 -> 26,129 (808); 4,706 left (reset 2027-01-06). This session's shell has no network (only GitHub): the
  MP3 could not be fetched, so Ep 6 was built no-voice (`nv_timeline.py` NV[22], 0 more credits). Optional for a later run WITH
  network, only if the queue is full and before 2026-12-11 13:00 IST: rebuild Ep 6 voiced from that take (0 credits; `scripts.py`
  P22 from the prompt, prep_vo/build_timeline, re-render, mix), publish as `outputs/night-shift-3-p6-v2.*` and update the 12-11 entry
  IN PLACE. If in doubt, leave the no-voice version: it passes every check.
- Environment: `npm install` fails (no registry); linked `/opt/npm-tools/node_modules/@napi-rs/canvas` (+ `-linux-x64-gnu`) into
  `night-shift/engine/node_modules/@napi-rs/` (PLAYBOOK 3). jsDelivr was verified from the Composio workbench (the shell can't reach it).
- New: `night-shift/engine/sets_vidaai.js` (the bride's home: cream facades drowned in golden fairy-light cascades, marigold toran,
  halogen poles, red carpet, rice + petals; the white doli car in profile with rose/rajnigandha strings, rose heart, open rear door,
  `bulge` roof dome, `fall` flowers, `inside` occupants; the bride: red lehenga, ghoonghat, chooda + kaleere, `throw` / `veil` / `face:
  'you'`; rice burst; crying/waving family; driver cockpit with mirror + tassel; visor note; back seat with the folded bride and the
  roof lining rising; window hands; the mother's palm at your window; mirror close-up with your grinning face under her veil; you
  veiled; veil drop; the lane in one-point perspective with string lights + streetlight; the bride driving seen from the back seat),
  `part22.js` (28 shots), `mix.py part22` (original Bhairavi-ish shehnai line over a 70 bpm dholak + drone, synthesised family murmur
  and sobs, rice patter, engine idle, palms on glass, roof creak, mirror click; dark = crickets + veil whoosh; lights back = the
  shehnai slower and a semitone flat). crowd.mp3 is near-silent (-57 dBFS): later mixes should synthesise crowd beds the same way.
- Output: `outputs/night-shift-3-p6.mp4` (59.3 s, 10.5 MB, -14.9 LUFS, peak -0.6 dBFS) + `.jpg`; jsDelivr @ `c6cf99b` (mp4 video/mp4
  10,524,347 B + jpg 528,676 B, bytes match).
- hookcheck: **V 180 181 181 181 188 173 (PASS), S 129 128 127 127 107 138 (avg 126, PASS)**.
- QA contact sheets (36 stills, 2 re-checks, then the final MP4 every 2 s): fixed the dupatta drawn over her whole body (now a back
  drape), the falling-tree "fold" (now she stoops and shrinks into the door), the mother's knuckles reading as a blob (flat palm),
  the A/B caption over the departing car, the crying shot framed on the car wheel (now on the family).
- Clarity test: (a) "You drive the wedding car that takes a too-tall bride away. The rules: don't stop till the lane ends, never look
  in the mirror; her mother begs you to let her see them once more, so you look, and the bride has your face. The lights go out, a
  veil drops over you, and now you're the bride in the back seat while she drives." (b) captions + 2 s stills alone retell it: PASS.
- v5 checks: 1 place = the vidaai at the bride's gate (PASS); 2 figure = the bride, far taller than the doli car, whole and centred
  (outline, PASS); 3 trap = the mother's "Bhaiya, let her see us once more" / "Every driver does it. You look in the mirror." (PASS);
  4 twist "You're the one leaving." (4 words, PASS); 5 bright warm opening, arms + rice at 0.08-0.5 s, italic title "She was taller
  than the car." (PASS); 6 two-sentence setup "Vidaai. Everyone cries at the gate. / But the bride is taller than the car." (PASS);
  7 59.3 s, 2 rules, 124 words on screen (PASS). Lights out ~41.6 s.
- Applied from ANALYTICS 12-08: the SENDS test: the IG caption adds "Send this to the cousin who cries the most at every vidaai."
  (the A/B line and the video are unchanged). Also kept: ONE whole wrong body centred from frame 1; "taller than <place object>" title.
- Choice: **Which rule would you break? A) stop the car  B) look in the mirror** ("Just type A or B").
- YT title: "At my cousin's vidaai, the bride in the back seat was taller than the car | NIGHT SHIFT #shorts" (95 chars).
- Votes: standalone episodes do not wait on votes; comments are still 0 on every reel (ANALYTICS 12-08).
- Instagram missed 12-07 (S3 Ep 2 haldi not posted: both poster tasks failed with USAGE_LIMIT_REACHED); owner notified.
- Next: Ep 7 "The tent house at dawn" for 2026-12-12 (engine part 23); its twist must be rewritten to <= 5 words about "you". Check
  the shell's network first (PLAYBOOK 4.3): no network -> no-voice, 0 credits. Keep ~850 for the finale (Ep 8, wedding video).

**DONE 2026-12-07 ~11:25 IST (creator run): S3 Ep 5 "The milni hug" QUEUED for 2026-12-10 — VOICED.**
- Voice: eleven_v4 Jack, 832 chars, 139 words, 8 tags (tool cost 832); word timings from a scribe transcript (0 credits, the
  estimate said 0). `account_get_usage` before: 24,489/30,835 used (6,346 left); it had not updated right after the call, so the
  ledger says 5,514 = 6,346 - 832. Reset 2027-01-06. ~6 voiced episodes left this cycle if nothing else is used: Ep 6-8 fit, keep
  the finale (Ep 8) funded first; check the real balance in the next run.
- New: `night-shift/engine/sets_milni.js` (hot-pink drape wall, marigold + rajnigandha strands, the floral gate, bulb strings, marble
  floor + red carpet + petals, both families in rows, the uncle in a cream kurta + saffron safa + marigold/rupee mala whose arms
  hang to the floor, drag, swing open, or spiral round someone N turns; `armsOnly` to draw his arms over a figure in front; you in a
  white kurta whose arms grow to the floor (`armLong`); milni list card, Pandit ji's rules card, mic, low carpet shot, aunty, your
  POV arms, dark wrap POV), `part21.js` (29 shots), `mix.py part21` (100 bpm dhol chaal + shehnai-like lead, cheers, back-pats,
  claps after lights back; dark = crickets + arm-stretch creaks once, twice; band slower + a semitone flat after).
- Output: `outputs/night-shift-3-p5.mp4` (58.4 s, 10.2 MB, -14.1 LUFS, peak -2.2 dBFS) + `.jpg`; jsDelivr @ `259e079` (mp4 + jpg 200, bytes match).
- hookcheck: **V 193 192 191 191 194 191 (PASS), S 150 148 148 148 169 174 (avg 156, PASS: brightest + most colourful opening yet)**.
- QA contact sheet (36 stills, then 2 re-checks): fixed the hugged relative hidden behind his kurta ("twice"), your face hidden under
  his arms in the twist (now you are drawn in front and only his arms go over you, coils at chest height), twist caption moved off
  the red carpet; cover retitled "His arms were / too long." (arms are open on the cover, so "touched the ground" did not match).
- Applied from ANALYTICS 12-07: ONE whole wrong body, centred, head to shoes, from frame 1; the arms lift off the carpet and swing wide
  open at 0.1-0.5 s (the outline doubles in width); title "His arms touched the ground." low at y 1782, clear of his face.
- v5 checks: 1 place = the milni at the venue gate (PASS); 2 figure = the groom's-side uncle, arms far too long (outline, PASS);
  3 trap = the aunty's "hug the announcer!" / "Every announcer does it. You open your arms." (PASS); 4 twist "Now you're his family."
  (4 words, PASS); 5 bright warm opening, whole silhouette, italic title (PASS); 6 two-sentence setup (PASS); 7 58.4 s (PASS).
  Lights out ~38.5 s.
- Choice: **Which rule would you break? A) skip his hug  B) open your arms** ("Just type A or B").
- YT title: "At my cousin's milni, one uncle's arms were so long they dragged on the ground | NIGHT SHIFT #shorts" (100 chars).
- Votes: standalone episodes do not wait on votes; analytics 12-07 says comments are still 0 on every reel.
- Next: Ep 6 "The vidaai car" for 2026-12-11 (engine part 22).

**DONE 2026-12-07 ~01:30 IST (creator run): S3 Ep 4 "The wedding buffet line" QUEUED for 2026-12-09 — VOICED.**
- Voice: eleven_v4 Jack, 807 chars, 133 words, 8 tags; word timings from the TTS alignment (no scribe). REAL `account_get_usage`
  23,682 -> 24,489 (807). 6,346 left this cycle (reset 2027-01-06). 2,055 more were used outside this routine since 12-06 12:10.
- New: `night-shift/engine/sets_buffet.js` (striped saffron/crimson shamiana that bulges over his head, cream kanat walls, marigolds,
  bulb strings, line of guests with plates, steel chafing dishes with blue burners + steam, the giant guest in a cream Nehru jacket,
  serve POV with ladle, Halwai ji's menu-card rules, the aunty, dark lift POV, top-view thali with you on it, his face over the plate),
  `part20.js` (27 shots), `mix.py part20` (80 bpm dhol + shehnai-like lead with vibrato, steel clinks, crowd; lights out = crickets,
  burner hiss and chewing coming closer; lights back = the band slower and a semitone flat).
- Output: `outputs/night-shift-3-p4.mp4` (55.8 s, 9.8 MB, -14.0 LUFS, peak -1.5 dBFS) + `.jpg`; jsDelivr @ `ada4497` (mp4 + jpg 200, bytes match).
- hookcheck: **V 189 188 188 188 186 186 (PASS), S 142 138 136 136 136 135 (avg 137, PASS)**.
- QA contact sheet (33 stills, then 18 re-check): fixed his head cropped off the top of the wides (h 1120 -> 1020), the arm/plate
  invisible against the cream walls (dark outline), the twist close-up (face was at the bottom, plate on top), cover head crop.
- Applied from ANALYTICS 12-07 (mehndi 33.9% skip, thin arm): ONE whole wrong body, centred, head to shoes visible in frame 1; the
  plate swings out at 0.1-0.5 s and the roof jumps; title "He was taller than the tent." sits low (y 1782) so it never covers his face.
- v5 checks: 1 place = the wedding buffet (PASS); 2 figure = the last guest in line, taller than the tent (outline, PASS); 3 trap = the
  aunty's "give him more!" / "Every server does it. You add one more scoop." (PASS); 4 twist "You're on his plate now." (5 words,
  PASS); 5 bright warm opening, whole silhouette, italic title (PASS); 6 two-sentence setup (PASS); 7 55.8 s (PASS). Lights out ~35.7 s.
- Choice: **Which rule would you break? A) let him leave hungry  B) give him seconds** ("Just type A or B").
- YT title: "At my cousin's wedding buffet, the last guest in line was taller than the tent | NIGHT SHIFT #shorts" ("too tall" shape, the
  @lexter2025 winner pattern).
- Votes: standalone episodes do not wait on votes; Ep 1 (posted 12-06) had 0 IG comments at 10 h.
- Next: Ep 5 "The milni hug" for 2026-12-10 (engine part 21). Credits: 6,346 left = ~7 voiced episodes this cycle if nothing else
  is used; Ep 5-8 fit (~3,300), keep the finale (Ep 8, wedding video) funded first.

**DONE 2026-12-06 ~12:15 IST (creator run): S3 Ep 3 "The sangeet dance floor" QUEUED for 2026-12-08 — VOICED (first voiced wedding-season reel).**
- Voice paid in the 01:15 run (819 credits, eleven_v4 Jack, 133 words, 8 tags; commit 454d59c) and REUSED here (0 spent this run).
  `account_get_usage` at ~12:05: starter, 21,627/30,835 used (9,208 left); 10,404 used outside this routine since 01:15 (logged in ELEVENLABS.md).
- New: `night-shift/engine/sets_sangeet.js` (pink-gold drapes, fairy-light canopy, beat-cycling LED floor, colourful crowd dancers, the
  backwards-knee dancer, DJ console POV, phone, note, aunties, booth front), `part19.js` (28 shots), `mix.py part19` (synth DJ track at
  100 bpm: kick + dhol + claps + bass + pluck lead; "one last song" switches the hook; lights-out cuts to crickets + knee clicks closer;
  lights back = the same song slower and a semitone flat).
- Output: `outputs/night-shift-3-p3.mp4` (57.6 s, 10.3 MB, -14.2 LUFS, peak -1.8 dBFS) + `.jpg`; jsDelivr @ `0126259` (mp4 + jpg 200, bytes match).
- hookcheck: **V 188 170 169 170 174 180 (PASS), S 137 133 132 132 138 141 (avg 135, PASS)**.
- QA contact sheet (34 stills): fixed broken crowd figures (own `crowdDancer`), the fairy-light close-up (head off frame), black tops
  on the console POV shots (blurred hall behind the decks), removed the neon sign behind his head; captions clear of faces.
- v5 checks: 1 place = sangeet night (PASS); 2 figure = the dancer in the middle, knees bending backwards, taller every song (outline,
  PASS); 3 trap = the aunties' "one last song!" / "Every DJ does it. You press play." (PASS); 4 twist "Now you can't stop dancing."
  (5 words, PASS); 5 bright warm opening, knees snap at 0.12-0.47 s, italic title "His knees bent backwards." (PASS); 6 two-sentence
  setup (PASS); 7 57.6 s (PASS). Lights out at ~35 s (no dark before 6 s).
- Cover: the floor + the dancer, "His knees bent / {backwards.}", "NIGHT SHIFT · the sangeet dance floor".
- Choice: **Which rule would you break? A) refuse a request  B) play one last song** ("Just type A or B").
- YT title: "At my cousin's sangeet, the dancer in the middle had knees that bent backwards | NIGHT SHIFT #shorts".
- Test running (ANALYTICS 12-06): voiced Ep 3 vs no-voice Ep 1-2 — compare IG skip + avg watch.
- Votes: Ep 1 posts 12-06 15:00, Ep 2 12-07; standalone episodes do not wait on votes; none to count yet.
- Next: Ep 4 "The wedding buffet line" for 2026-12-09 (engine part 20). Voice if the balance allows (~830); else no-voice.

**DONE 2026-12-05 ~11:30 IST (creator run): S3 Ep 2 "The haldi morning" QUEUED for 2026-12-07 — NO-VOICE, 0 credits.**
ElevenLabs `account_get_usage` at 11:10 IST: still **payg** (485/10,000 characters used, not by this routine; overage 0 INR), so no
voice per the owner rule. The 12-06 run must check `account_get_usage` again before Ep 3 (2026-12-08).
- Resumed the 01:30 run's WIP (commit ce69575: NV[18] script, `sets_haldi.js`, `part18.js`, mix.py `part18`); rendered, QA'd, finished.
- Output: `outputs/night-shift-3-p2.mp4` (60.0 s, 10.6 MB, -14.0 LUFS after +1.6 dB/limiter (was -15.6), peak -0.4 dBFS) + `.jpg`;
  jsDelivr @ `a7e4e8a` (mp4 + jpg 200, bytes match; jpg gave transient proxy 403s before 200).
- hookcheck: **V 192 190 190 190 195 193 (PASS, brightest opening yet), S 131 131 131 131 141 146 (avg 135, PASS)**.
- QA contact sheet (32 stills): bright courtyard under the yellow canopy, the cousin's upside-down head centred from frame 1, captions
  clear of faces, chadar drop at ~31 s (no dark before 6 s), twist frame = your own face upside down in haldi, A/B over her grin, loop.
- v5 checks: 1 place = haldi morning (PASS); 2 figure = the cousin on the haldi stool, head upside down (outline, PASS); 3 trap = the
  ritual, haldi on every cheek / "Every cousin does it. You smear her cheeks." (PASS); 4 twist "It won't wash off you." (5 words,
  PASS); 5 opening bright+warm, italic title "Her head was upside down." (PASS); 6 two-sentence setup (PASS); 7 60.0 s (PASS).
- Cover: the canopy + upside-down cousin, "Her head was / {upside down.}", "NIGHT SHIFT · the haldi morning".
- Choice: **Which rule would you break? A) skip her cheeks  B) touch her face** ("Just type A or B").
- YT title: "At my cousin's haldi, the girl on the stool had her head upside down | NIGHT SHIFT #shorts".
- Ep 1 votes: Ep 1 posts 12-06 15:00, so none to count yet (standalone episodes don't wait on votes).
- Next: Ep 3 "The sangeet dance floor" for 2026-12-08 (engine part 19), build in the 12-06 runs.

**2026-12-04 ~11:15 IST (creator run): NO BUILD. Queue full to 12-06; `account_get_usage` still `payg` (0/10,000, 0 overage). Ep 2 (2026-12-07) stays with the 12-05 run (voice if renewed, else no-voice); 12-06 is the last safe chance.**

**2026-12-04 ~01:20 IST (creator run): NO BUILD. Queue full to 12-06; next slot 2026-12-07 = Ep 2 "The haldi morning". `account_get_usage` still `payg` (0/10,000, 0 overage); the owner renews on 12-05, so Ep 2 is left to the 12-05 run (voice if a subscription is back, else no-voice). The 12-05 run MUST build it either way; the 12-06 run is the last safe chance.**

**DONE 2026-12-03 ~01:40 IST (creator run): S3 Ep 1 "The mehndi night" QUEUED for 2026-12-06 — NO-VOICE, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner (ELEVENLABS.md top) no voice. The owner said
they renew on 12-05: the 12-05 / 12-06 runs must check `account_get_usage` again before building Ep 2 (2026-12-07).
- Output: `outputs/night-shift-3-p1.mp4` (60.3 s, 10.1 MB, -14.3 LUFS, peak -0.4 dBFS) + `.jpg`; jsDelivr @ `f1107ea` (mp4 + jpg 200,
  bytes match).
- hookcheck: **V 174 172 171 171 171 171 (PASS), S 159 155 156 156 158 158 (avg 157, PASS: the most colourful opening yet)**.
- Cover: the bright courtyard under the striped shamiana, the aunty in pink at the back, her arm jointed three times zig-zagging over
  every head to her palm on your cushion, "Her arm crossed / {the courtyard.}", "NIGHT SHIFT · the mehndi night".
- v5 checks: 1 place = a mehndi night in a home courtyard (PASS, peak wedding season); 2 monster = the aunty nobody knows, wrong in
  outline: one arm, bent in three extra places, crossing the whole courtyard (PASS); 3 trap = the ritual itself: every mehndi
  artist hides the groom's name in the bride's pattern ("Every mehndi artist does it. / You hide the groom's name.") (PASS);
  4 twist "Her palm says your name." (5 words; the name "Ravi" is planted on your stall sign at 0-7 s) (PASS); 5 opening bright +
  warm, her whole silhouette centred, the arm swings forward and her palm slaps onto the cushion at 0.2-0.5 s, italic title "Her arm
  crossed the courtyard." (PASS); 6 setup "Mehndi night. Every aunty wants her turn. / But one aunty's arm reaches across the whole
  courtyard." (PASS); 7 60.3 s, 2 rules, 122 words (PASS, at the top of the 55-60 s range).
- Applied from ANALYTICS 2026-12-03 (baraat 8,846 plays / 28 saves; sleeper coach avg watch only 27%): the baraat's recipe (live
  band score from frame 1: dholak + harmonium + clapping + bangles, colour, one sentence at a time), no dark beat until 32 s, a new
  shot every <= 2.5 s through the middle (hands row, palm close-ups, guests turning, your face) to lift average watch.
- 23 shots: bright hook (palm slap 0.3 s, cut closer 1.7 s), camera travels along the arm from palm over the heads to her smile, you
  (face, cone, the "Ravi" sign), note 1, row of hands getting mehndi, note 2, her bare palm twitching, last hands done, guests
  admiring, the long arm down to the palm waiting on your cushion, guests turn and look up at her, your face, you draw her palm,
  "Sameer" written into the pattern, lights out (wide, her eyes glow), diya-lit palm + the cone moving by itself, her fingers
  wrapping your wrist, POV dragged down the runner to her, her face in the dark, lights on, you sitting beside her at the back, her
  palm says "Ravi" (twist), her hand holding your hand (your palm in mehndi now), her bright face grinning wider + A/B, loop.
- New files: `engine/sets_mehndi.js` (courtyard: shamiana, drapes, marigolds, fairy lights, dhurrie runner, seated guests, dholak,
  stall + sign; `aunty` + jointed `arm`; `bigPalm` (progressive mandala pattern + hidden name), `cone`, `grip`, `face`, `note`,
  `handsRow`, `diya`, `youBeside`), `engine/part17.js`, `nv_timeline.py` NV[17], mix.py `part17` (dholak groove, reedy harmonium on a
  Kafi-ish phrase, women's 'ooh' pad, claps, bangles; dark = crickets + her bangles jingling nearer + the drag; lights back = the
  groove slower and a semitone flat).
- Choice: **Which rule would you break? A) skip her hand  B) hide the name** ("Just type A or B").
- YT title: "At my cousin's mehndi, one aunty's arm reached across the whole courtyard | NIGHT SHIFT #shorts".
- Next: Ep 2 "The haldi morning" for 2026-12-07 (bible). Standalone episode, so it does not wait for votes; log the Ep 1 A/B counts.
