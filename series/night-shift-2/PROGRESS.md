# NIGHT SHIFT Season 2 — progress log

**SEASON 2 COMPLETE (2026-12-02 ~02:00 IST): all 8 episodes queued (last one 2026-12-05). Next series: `series/night-shift-3/SERIES.md`.**

**DONE 2026-12-02 ~02:00 IST (creator run): S2 Ep 8 "The wedding family photo" (SEASON FINALE) QUEUED for 2026-12-05 — NO-VOICE, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner no voice. (The owner said they renew on 12-05;
this episode had to be ready before 13:31 IST that day, so it was built now. If a later run on 12-05 morning finds a subscription
again it MAY re-make Ep 8 voiced and swap `video_url`, but the no-voice baraat is the best reel ever, so this is optional.)
- Output: `outputs/night-shift-2-p8.mp4` (59.2 s, 10.2 MB, -15.0 LUFS) + `.jpg`; jsDelivr @ `87d87c3` (mp4 + jpg 200, bytes match).
- hookcheck: **V 134 137 136 137 144 145 (PASS), S 145 140 141 140 134 133 (avg 139, PASS)**.
- Cover: the bright stage, the whole family in saturated colours, him in a maroon sherwani with his head above the backdrop and
  the chandelier, long arms on the couple's shoulders, "Too tall for / {the family photo.}", "NIGHT SHIFT · season finale".
- v5 checks: 1 place = a wedding stage, the family photo (PASS, the top-2 reels are wedding-world); 2 monster = the relative behind
  the couple, wrong in outline: so tall his head is above the backdrop, arms long enough to rest on the couple's shoulders, a
  too-wide photo smile, an old camera on his chest (the last photographer) (PASS); 3 trap = the photographer's own line
  ("Every photographer says it. / 'Uncle, bend down a little.'") (PASS); 4 twist "You're in every photo now." (5 words, PASS);
  5 opening bright + warm, him whole and centred, title "Too tall for the family photo." (PASS, hookcheck); 6 setup "The last
  photo: the whole family on stage. / But the man behind the couple is taller than the backdrop." (PASS); 7 59.2 s, 2 rules,
  130 words (PASS).
- Applied from ANALYTICS 2026-12-02 (baraat, no-voice, best reel ever): wedding world, most saturated opening (S 139), no dark beat
  until 33 s; YT title starts with the place ("In every wedding photo ...").
- New files: `engine/sets_photo.js` (on top of the S1 Ep 8 hall: `relative` (10 family members in saree/kurta colours, bride,
  groom), `tall` (him: maroon sherwani, long jointed arms, camera on a strap; `you` variant = khaki photographer's vest + your
  scared face; `vest` = him in your vest), `stage`, `camBack` (camera back + LCD with focus boxes, 02:58 = the only clock),
  `lcdStage`, `headDown` (his bowed head on a long neck in the flash strobes), `lensRing`, `takeCam`, `gallery` (LCD playback grid,
  you in every photo), `note`, `photographer`), `engine/part16.js`, `nv_timeline.py` NV[16], mix.py `part16` (synth shehnai on a
  Bhairav-ish phrase + dhol, crowd, flash charge whine + pop + shutter per photo; after the lights return the band is slower and a
  semitone flat).
- 22 shots: bright hook (head jerk 0.3 s, cut closer 1.7 s), tilt up from the couple's shoulders to his head, you from behind in the
  aisle (flash), note + LCD boxing every face, note 2 + his smiling head close, you stepping back, LCD "ALL IN", flash + push in
  on the headless photo, the family looking up at him, your face, LCD with a red box on him, him starting to bend, lights out,
  strobes: his spot behind the couple EMPTY, strobes: his bowed head nearer each time, his grin in your lens ring, his long grey
  hands take your camera, lights back, tilt up to YOUR face above the backdrop, LCD gallery fills (twist), him in your vest with
  your camera, flashing + A/B, loop cut to frame 1.
- Choice: **Which rule would you break? A) leave him out  B) tell him to bend** ("Just type A or B").
- YT title: "In every wedding photo, a man taller than the backdrop stood behind the couple | NIGHT SHIFT #shorts".

**DONE 2026-12-01 ~02:40 IST (creator run): S2 Ep 7 "The mela giant wheel" QUEUED for 2026-12-04 — NO-VOICE episode, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner (ELEVENLABS.md top) no voice. Story in one
serif sentence at a time over the mela itself: crowd, a tinny loudspeaker tune (square tones through a horn band-pass) and the
wheel's motor; everyone leaves and the tune thins out, the neck creaks down, the bulbs die, the wheel turns by itself on a slowed
creak, and when the bulbs come back the crowd and tune return a semitone flat.
- Output: `outputs/night-shift-2-p7.mp4` (61.8 s, 10.5 MB, -14.9 LUFS) + `.jpg`; jsDelivr @ `1a8a8e7` (mp4 + jpg 200, bytes match).
- hookcheck: **V 174 174 174 173 179 181 (PASS), S 140 137 137 137 138 137 (avg 138, PASS: most colourful opening so far)**.
- Cover: (the bright wheel, a pale neck hanging from the top cabin down to an
  upside-down head at the ticket booth, "Her head hangs / {to the ground.}", "NIGHT SHIFT · the mela giant wheel").
- v5 checks: 1 place = a mela giant wheel at night (PASS, everyone has ridden one); 2 monster = the girl in the top cabin, wrong in
  outline: her neck hangs over the cabin bar all the way down to the ground, her head upside down at your booth (PASS); 3 trap =
  the wheel's own ritual: one ticket, one round, and the wheel man takes every ticket ("Every wheel man takes the ticket. / So you
  take it.") (PASS); 4 twist "You never come down." (4 words, PASS); 5 opening bright + warm, wheel + neck + head centred, one
  serif line "Her head hangs to the ground." (PASS, see hookcheck); 6 setup "The giant wheel takes its last round. / But the girl
  in the top cabin lets her head hang to the ground." (PASS); 7 ~61.8 s, 2 rules, 135 words (PASS; 1.8 s over the 60 s target).
- Applied from ANALYTICS 2026-12-01 (S2 Ep 3 lost viewers when it drained dark at 2.9 s): no dark beat until 34 s; YT title
  starts with the place ("At my mela ...").
- New files: `engine/sets_mela.js` (dusk-violet to saffron sky, striped stalls, bunting, the wheel with bulb rims/spokes and 8
  candy cabins, booth + brake lever, `girl` (neck path to the booth, upside-down head), `coil` (neck wound round the rim, lifting
  you), `topClose`, `headClose` (inverted face, ticket in her teeth, your hand), `note`, `tickets`, `littleGirl` (your blue cap),
  `op` (you: dark shirt, blue cap)), `engine/part15.js`, `nv_timeline.py` NV[15], mix.py `part15`.
- Choice: **Which rule would you break? A) give her a 2nd round  B) take her ticket** ("Just type A or B").
- YT title: "At my mela, the girl in the top cabin let her head hang to the ground | NIGHT SHIFT #shorts".
- Next: 12-05 = Ep 8 (wedding family photo, season finale). Check `account_get_usage` first: voiced if the subscription is back
  (the owner said they renew on 12-05), no-voice if still payg. Build it in the 12-02 runs (it is standalone; no vote needed).


**DONE 2026-11-30 ~11:40 IST (creator run): S2 Ep 6 "The exam hall" QUEUED for 2026-12-03 — NO-VOICE episode, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner (ELEVENLABS.md top) no voice. Story in one
serif sentence at a time over the hall's own sound: fans, a wall clock ticking every second, forty pens scratching; a synth
electric school bell (22 Hz hammer on brass partials) stops the pens, his single pen keeps going, vertebrae cracks as his back
unfolds, and after the twist one pen (yours) scratches faster and faster.
- Output: `outputs/night-shift-2-p6.mp4` (59.2 s, 9.9 MB, -14.2 LUFS) + `.jpg` (cover: the bright hall, his white folded back
  towering over row 2 with knees splayed above the desk, "Too tall for / {his bench.}", "NIGHT SHIFT · the exam hall");
  jsDelivr @ `8c7f384` (mp4 + jpg 200, bytes match).
- hookcheck: **V 177 175 174 175 179 163 (PASS), S 115 112 111 111 94 113 (avg 109, PASS)**.
- v5 checks: 1 place = a board-exam hall (PASS, everyone has sat one); 2 monster = the student bent over his paper, wrong in
  outline: his folded back towers ~2.5 m over every bench, knees splayed above the desk like a folded insect; standing, bent
  under the ceiling, head hanging below his shoulders, blank face (PASS); 3 trap = the hall's own ritual: the invigilator checks
  every face against its hall ticket ("Every invigilator checks the face. / So you lift his head.") (PASS); 4 twist "You can't
  stop writing." (4 words, PASS); 5 opening bright + warm, him whole and centred (~50% of frame height), props = blackboard
  "Mathematics · 3 hrs", saffron "BOARD EXAMINATION 2026" banner, rows of benches + white shirts, one serif line "He is too tall
  for his bench." (PASS); 6 setup "Everyone is writing the board exam. / But one boy is too tall for his bench." (PASS);
  7 59.2 s, 2 rules, 127 words (PASS).
- Running test (family impersonation): NOT applied — no voice. Keep for the first voiced episode (12-05 if renewed).
- New files: `engine/sets_exam.js` (one-point hall from the back: amber walls, red-oxide floor, blackboard + banner + clock,
  window grilles, notice board, bell, tube lights + fans; `bench`, `student` (bowed, back view, `you` variant), `boy` (seated
  hump, `rise` 0..1 to standing), `boyFront` (bent under the ceiling, blank face, `badge`), `inv` (you: dark shirt, lanyard,
  sheet stack), close-ups `desk` (his head on the paper, long grey hand writing, your hand lifting his hair), `ticket` (hall
  ticket, empty photo box, his fingers pressing YOUR photo in), `note`, `bell` (clock + brass bell), `penGive`, `myWriting`),
  `engine/part14.js`, `nv_timeline.py` NV[14], mix.py `part14`. Nobody sits on the bench in front of seat 13.
- 24 shots: bright hook (cut closer 1.7 s), tilt up his back (dutch), knees over the bench, you from behind in the aisle, note +
  clock at 2:59, note 2 + push in on plate 13, bell ringing, you collecting sheets, you stopping beside him (scale), his desk from
  above (head on paper, hand writing), the hair close, hall ticket "PHOTO" empty, your face, your hand lifting his head, lights
  out (blue windows), his back unfolding to the ceiling, SCALE front view (you small, him bent under the roof), his fingers lay
  the pen in your palm, your face with his hanging head behind, your photo pressed onto his ticket ("Yours."), smash to light:
  a dark shirt at seat 13, closer, your hand racing across a full sheet (twist), him walking the rows with your badge + A/B,
  loop cut to frame 1.
- Choice: **Which rule would you break? A) leave his sheet  B) lift his head** ("Just type A or B").
- YT title: "The boy in my exam hall was too tall for his bench | NIGHT SHIFT #shorts".
- Next: Ep 7 (mela giant wheel, 12-04) — no-voice again if still payg (`NV[15]`, `part15.js`, `mix.py part15`). 12-05: check
  the tier; voiced if renewed. Ep 8 (wedding family photo) = season finale.

**DONE 2026-11-30 ~01:35 IST (creator run): S2 Ep 5 "The sleeper coach" QUEUED for 2026-12-02 — NO-VOICE episode, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner (ELEVENLABS.md top) no voice. Story in one
serif sentence at a time over the train itself (rumble + paired rail clacks, caged fans, snores), which drops to clacks alone on
the tap, dies with the lights, and comes back slower ("wrong") after the twist.
- Output: `outputs/night-shift-2-p5.mp4` (58.3 s, 10.1 MB, -13.8 LUFS) + `.jpg` (cover: the bright aisle, berth 72's red
  blanket, the two legs hanging to the floor, "His legs reach / {the floor.}", "NIGHT SHIFT · the sleeper coach");
  jsDelivr @ `b5f3ce9` (mp4 + jpg 200, bytes match).
- hookcheck: **V 166 164 164 164 170 172 (PASS), S 122 120 121 121 115 115 (avg 119, PASS)**.
- v5 checks: 1 place = a sleeper coach at 3 AM (PASS, everyone has slept in one; world of S1 Ep 2, the 2nd-best reel);
  2 monster = the passenger asleep on the top berth, wrong in outline: legs hanging from the side upper berth all the way to the
  floor; later standing, bent double under the roof, head snapped sideways (PASS); 3 trap = the coach's own ritual: the reservation
  chart and waking a ticketless sleeper by tapping his foot ("Every TTE wakes a ticketless sleeper. So you tap his foot.") (PASS);
  4 twist "Your legs reach the floor." (5 words, PASS); 5 opening bright + warm, legs centred and ~55% of frame height, props =
  blue berths, caged ceiling fans, red/saffron blankets, one serif line "His legs reach the floor." (PASS); 6 setup "The sleeper
  coach is asleep at 3 AM. / But his legs hang from the top berth down to the floor." (PASS); 7 58.3 s, 2 rules, 130 words (PASS).
- Running test (family impersonation): NOT applied — no voice again. Keep it for the first voiced episode (12-05 if renewed).
- New files: `engine/sets_sleeper.js` (one-point aisle: 3-tier bays left, side berths right, windows with bars + passing
  lights, caged fans, tubes + warm bulbs, blue night lamps for lights-out; `legs` (pyjama + bare shins, toe tap, slide up, `you`
  variant in black trousers + shoes), `tall` (bent under the roof, head sideways, `coat` variant), `tte`, `chart` (reservation
  chart with ticks, 72 VACANT, red scrawl), `note`, `foot` close-up with your tapping hand, `penHand`), `engine/part13.js`,
  `nv_timeline.py` NV[13], mix.py `part13`.
- 21 shots: bright hook (toes flex 0.2-0.5 s, cut closer 1.7 s), tilt down the legs (dutch), you from behind in the aisle, note
  (1.3 s) + chart ticking, note 2 + the "72" plate over the legs, ticks run down, your face, you reach 72, chart 72 = VACANT turns
  red, toes tapping (floor close-up), your hand taps his foot, lights out to the blue night lamps, legs slide up, he drops into
  the aisle, SCALE (bent double under the roof), your face with his sideways head lowering behind, his grey hand in YOUR black
  sleeve scrawling on 72 ("Yours."), smash to light, you lying on the top berth under a fan, your legs (black trousers) reach the
  floor, him in your coat with your chart walking up the aisle + A/B, loop cut to frame 1.
- Choice: **Which rule would you break? A) skip berth 72  B) wake him** ("Just type A or B").
- YT title: "The man asleep on my train's top berth had legs that reached the floor | NIGHT SHIFT #shorts".
- Next: Ep 6 (exam hall, 12-03) — no-voice again if still payg (`NV[14]`, `part14.js`, `mix.py part14`). Build it in the 12-01 run.
  12-04 = Ep 7 (mela giant wheel); 12-05 check the tier: voiced if renewed. Ep 8 (wedding family photo) = season finale.

**DONE 2026-11-29 ~11:40 IST (creator run): S2 Ep 4 "The baraat band" QUEUED for 2026-12-01 — NO-VOICE episode, 0 credits.**
ElevenLabs `account_get_usage` still **payg** (0/10,000, 0 overage), so per the owner (ELEVENLABS.md top) no voice. Story told
in one serif sentence at a time over a synth brass band (horns + tuba + dhol + tasha) that thins out as the lamps leave, a lone
trumpet in the dark, the band back at full when the lights return, then the tune slowed and flat under the twist.
- Output: `outputs/night-shift-2-p4.mp4` (56.8 s, 9.9 MB, -14.5 LUFS) + `.jpg` (cover: the whole procession, the groom's pillar
  body above every lamp, "The groom is / {too tall.}", "NIGHT SHIFT · the baraat"); jsDelivr @ `30e99ad` (mp4 + jpg 200, bytes match).
- hookcheck: **V 149 150 149 149 147 147 (PASS), S 139 135 135 135 129 129 (avg 134, PASS)**, so the opening is as bright and
  colourful as the wedding bride's (V 144-173 / S 137-148).
- v5 checks: 1 place = a baraat (PASS, peak wedding season); 2 monster = the groom on the white horse, wrong in outline: a 3 m
  pillar of a sherwani, head + sehra far above the light-carriers' lamps (PASS); 3 trap = the baraat's own ritual, notes circled
  over the groom's head and handed to the band; the broken rule is the viewer doing the normal thing ("Every band player takes
  this money. So you take it.") (PASS); 4 twist "You're the groom now." (4 words, PASS); 5 opening bright + warm, groom whole and
  centred, ~47% of frame height, props = bulb strings, fairy-light curtains, red band uniforms, one italic serif line "The groom is
  too tall." (PASS); 6 setup "The baraat is still dancing at 3 AM. / But the groom sits taller than the lights." (PASS);
  7 56.8 s, 2 rules (PASS).
- Running test (family impersonation, ANALYTICS): NOT applied — no voice. Keep it for the next voiced episode.
- New files: `engine/sets_baraat.js` (lane with fairy-light curtains + bulb catenaries, `carrier` with roshni lamp frame,
  `bandsman` (trumpet/drum/tuba/trombone, `tall` + `noFace` for the end), front-view `horse` with jhool + kalgi + kneel,
  `groom` (pillar sherwani, note garland, long arms, reaching arm), `headSehra`/`sehraClose` (strands part to a blank face),
  `note` (Masterji's 2 rules), `trumpetPOV`, `longHand`, `money`), `engine/part12.js`, `engine/nv_timeline.py` (writes
  `p<n>/timeline.json` for no-voice episodes: one caption at a time, even word times so `Wd()` still works), mix.py
  `part12` + voice now optional (`"novoice": true` in the timeline).
- 22 shots: bright hook (head jerk 0.3 s, cut closer 1.7 s), low-angle scale past the lamps, trumpet POV, note (1.4 s each rule)
  + action, garland of notes close, lamps walking off into the side lanes, lights out on "dark", trumpet POV in the dark, your
  face, his sehra turning (close), strands parting to a blank face, the arm unfolding down, the note circling his turban, the
  long hand offering it (POV), your hand taking it, smash to light + the horse kneeling, POV through the sehra strands, YOU on the
  kneeling horse, the faceless pillar in a band uniform raising your trumpet + A/B, loop cut to frame 1.
- Choice: **Which rule would you break? A) stop playing  B) take the money** ("Just type A or B").
- YT title: "The groom at my 3 AM baraat sat taller than the lights | NIGHT SHIFT #shorts".
- Next: Ep 5 (sleeper coach return, 12-02) — no-voice again if still payg (same nv_timeline.py path: add `NV[13]`, write
  `part13.js`, `mix.py part13`). Build it in the 11-30 run.

**DONE 2026-11-29 01:50 IST (creator run): S2 Ep 3 opening fixed (owner directive v5).** `sets_bus.js` interior got a
`warm` option (all tubes + warm bulbs, amber-cream walls/ceiling, bright blue seats, red pillars); `part11.js` uses it for
the hook/rail/arms shots and drains it to the old mint look between 2.9 and 3.7 s (the dark arrives as a beat), plus a
warm grade and a soft dark band behind the hook title. Same voice (0 credits), same timeline. hookcheck: **V 178 170 169
172 172 172 (PASS, was 37-57), S 130 129 129 103 101 104 (avg 116, PASS)**; 59.9 s, -14.2 LUFS, 10.3 MB. Re-hosted @
`77d6b15` (jsDelivr 200, bytes match); queue `video_url` + fallback updated (still queued for 11-30). Cover unchanged.

**Status 2026-11-29 01:50 IST: Ep 4 (baraat band, 12-01) not built yet.** ElevenLabs still `payg` (0/10,000, 0 overage):
per the owner (ELEVENLABS.md top) 12-01..12-04 are NO-VOICE episodes. Ep 4 is 2 days out; the next run (11-29 midday or
11-30) builds it no-voice: serif captions 1 short sentence at a time, 2-3 s each, 50-60 s, music + SFX, and a hand-written
timeline (no VO words) — the engine's `build_timeline.py` needs words, so write `p12/timeline.json` directly with line
starts and per-word times spread evenly across each caption's on-screen span. Log the 7 v5 checks first.

Workspace: reuses `night-shift/engine` (same v4 engine). Season 2 episode n = engine part 8+n (`night-shift/p9` = S2 Ep 1,
`p10` = Ep 2 ...); outputs are `outputs/night-shift-2-p<n>.mp4/.jpg`. Render: `cd night-shift/engine && node render.js <8+n> ...`,
`python3 mix.py <8+n>`, `bash finalize.sh <8+n> NIGHTSHIFT2`.

**Status 2026-11-28 11:11 IST (creator run): nothing built, by plan.** Queue full to 11-30; D = 12-01 is 3 days out. `account_get_usage` still **payg**, 0/10,000, 0 overage. Waiting for the owner or the 11-30 run (build Ep 4 voiced if `starter` again, else no-voice).

**Status 2026-11-28 01:15 IST (creator run): nothing built, by plan.** Queue is full to 11-30; D = 12-01 (Ep 4, hostel warden).
ElevenLabs `account_get_usage` now says tier **payg**, 0/10,000 used, reset 2026-12-28 (was Starter, 358 left, reset 11-30 17:36).
Owner notified; no paid spend on payg without their OK (ELEVENLABS.md top). Next runs: the 11-29 run waits if D = 12-01 is still
2+ days out; the 11-30 run (or any run where D is <= 1 day out) checks the tier: `starter`/refilled -> voiced Ep 4; still `payg`
-> build Ep 4 as a **no-voice episode** (story in serif on-screen text, library music + SFX, 0 credits) so 12-01 is not empty.
Apply to Ep 4: family-impersonation beat (the thing in the extra bed uses your mother's / brother's voice) + v4 look (S1 Ep 8 =
best IG reel ever: 1,568 plays at 10 h, 27.3 s avg watch).

**Status 2026-11-27 ~02:30 IST (creator run): Episode 3 QUEUED for 2026-11-30.** Real ElevenLabs balance 358 until the
2026-11-30 17:36 IST reset (40,000 then). Ep 4 (12-01) is built on 11-28: 358 < 800, so either wait for a run AFTER the reset
(the 11-28 01:xx run is before it; 12-01's post is still 3 days out) or make Ep 4 a no-voice episode. Recommended: the 11-28
run builds nothing if the queue already reaches 11-30 and D=12-01 can wait; the first run after 11-30 17:36 IST builds Ep 4 with
a full voice. Next: Ep 4 "The hostel night warden". (YouTube Data API quotaExceeded again on 11-27; Analytics API worked.)

## Episode 3 "The last bus" — QUEUED for 2026-11-30
- Output: `outputs/night-shift-2-p3.mp4` + `outputs/night-shift-2-p3.jpg` (cover: his whole hanging silhouette in the aisle,
  "His arms are / {three metres long.}", "NIGHT SHIFT · the last bus"); 59.9 s, 10.3 MB, -14.2 LUFS (stems VO -18.1 dB RMS, SFX -28.0, music -32.2, beds -36.5); jsDelivr @ `6970f96`
  (mp4 + jpg HTTP 200 first try).
- Voice: 834 credits (REAL, account_get_usage 38,808 -> 39,642), transcript 0. 18 lines / 141 words / 7 tags. Raw take 55.8 s,
  gaps widened to 59.9 s.
- Look (v4): own palette = sick mint-white tubes in an old red state bus, blue rexine seats, brass roof rails, amber streetlights
  sweeping the windows, black-green fields, red STOP lamp. New files: `engine/sets_bus.js` (one-point-perspective aisle
  `interior` with sweeping light, `hanger` = him hanging by zigzag double-jointed arms, toes dragging, head below the shoulders,
  `fold` arm, `conductor` with cash bag + ticket machine, `busSide` exterior with door/brakes, `busRear` driving away past the
  green "Kesarpur 12 km" sign with his arm out of the back window, `etm` ticket machine (02:40 = the only clock, taped rules
  note, printed ticket "to: Kesarpur"), `coinHand`, `cord` + STOP lamp, `village` house with one warm window, `hangerFace`),
  `part11.js`, mix.py `part11` (diesel drone + road rumble that stops at the brakes, rail creaks with the sway, joint ticks,
  ding per cord pull, air brakes + pneumatic doors, the bus pulling away).
- Story (clarity test): "A night bus conductor has two rules: every passenger needs a ticket, never ring the bell twice. A man
  hangs from the roof rail by arms three metres long; he pays (rule 1 kept), but his ticket says your village, where your
  mother sleeps. You pull the cord twice to stop the bus (rule 2 broken). He doesn't move: two bells means the CONDUCTOR gets
  off. You're left on the road; the bus drives on to your village with him, his arm waving from the back window."
- 24 shots: bright aisle hook (jerk at 0.3 s, title "Never ring the bell twice." 1.2 s), hands on the rail, dutch tilt down the
  zigzag arm, floor-level toes with rack focus, bus on the highway, you by the door, machine + taped note (2.5 s), over-shoulder
  on him for rule 1 (analytics 11-27: rule said over the monster), along the bell cord, 02:40 screen, POV walk, "Ticket,
  please" low angle, arm folding down, coin into your palm, your face, ticket printing (Kesarpur turns red), village window,
  cord pulled twice + STOP lamp, his head snapping up, air brakes, doors, SCALE (him floor-to-ceiling, you small by the door),
  your face, STOP lamp over him, you put off on the road, doors close, bus driving off past the sign, arm waving out of the back
  window, A/B over the last shot, loop cut to frame 1.
- Choice offered: **Which rule would you break? A) let him ride free  B) ring the bell twice** ("Just type A or B").
- YT title: "His arms were three metres long, hanging from my night bus rail | NIGHT SHIFT #shorts" (silhouette-wrong detail in
  the first 6 words).

## Episode 2 "The ATM booth" — QUEUED for 2026-11-29
- Output: `outputs/night-shift-2-p2.mp4` (59.3 s, 10.2 MB, -14.4 LUFS) + `outputs/night-shift-2-p2.jpg` (cover: her whole arch at
  the machine, "She's bent / {backwards.}", "NIGHT SHIFT · the ATM booth"); jsDelivr @ `de3daae` (mp4 + jpg HTTP 200 first try).
- Voice: 820 credits (REAL, account_get_usage 37,988 -> 38,808), transcript 0. 18 lines / 143 words / 8 tags. Raw take 54.3 s,
  gaps widened to 59.3 s.
- Look (v4): own palette = hard cold-white tube light in a glass booth, cobalt sign band, one sodium streetlight on a wet road,
  green-mono CCTV. New files: `engine/sets_atm.js` (booth world, `arch` = her backbend side silhouette with typing fingers,
  `tall` = her standing, hair over the face, `guard` with cap, note, keypad close with pale upside-down hands, `cctv` feed with
  timestamp (the only clock: 03:10), `mirrorView`), `part10.js`, mix.py `part10` (tube hum, fan, traffic wash, synth key beeps,
  footsteps + running, spine cracks, CCTV hiss, tape-jump clicks). Reuses `X.faceClose` for her upside-down talking face.
- Story (clarity test): "A new ATM guard has two rules: one customer at a time, never look at the mirror. A woman bent backwards
  is using the machine; he stops a man at the door (rule 1 kept), the man looks past him and runs. She asks him to look up; in the
  mirror nobody is at the machine, she is standing behind him. The machine is empty; the CCTV shows she was behind him all night —
  that's why the man ran." Plant: the 03:10 CCTV insert (line 6) already shows her faintly behind you.
- 23 shots: bright booth hook (head jerk at 0.3 s, cut closer at 1.3 s), arch profile (dutch), floor-level heels + upside-down face
  (rack focus), you getting up off the plastic chair, note (1.8 s), door sticker, tilt up to the mirror, CCTV 03:10, the man
  walking up, over-shoulder through glass, arm out at the door, your face, the man's eyes, the man running, keypad with her hands,
  her upside-down face talking, your face, punch-in on the mirror, mirror (empty), SCALE in the mirror (her far taller than you,
  head bent), empty machine with tube stutter, CCTV rolling back through the night, CCTV with the man looking past you, your face
  with her face lowering behind (focus pull), A/B over the last shot (you at the door, her right behind you), loop cut to frame 1.
- Choice offered: **Which rule would you break? A) let the man in  B) look in the mirror** ("Just type A or B").
- Hook title (frame 1, 1.3 s): "Never look at the mirror." YT title: "Bent backwards, a woman used my ATM upside down at 3 AM |
  NIGHT SHIFT #shorts" (silhouette-wrong detail in the first 2 words).
- Measure: vs Ep 1 (crossing) and Season 1 Ep 5/6 at 10 h (IG 751 vs 127 plays); does a silhouette-wrong woman match Ep 5?

## Episode 1 "The railway level crossing" — QUEUED for 2026-11-28
- Output: `outputs/night-shift-2-p1.mp4` (59.7 s, 10.2 MB, −14.3 LUFS; stems VO −18.1 dB RMS, SFX −27.5, music −34.5, beds −44.8)
  + `outputs/night-shift-2-p1.jpg` (cover: the crawler on the rails under the green signal, "He crawls / {bent backwards.}",
  "NIGHT SHIFT · the level crossing"); jsDelivr @ `da372f8` (mp4 + jpg HTTP 200 first try).
- Voice: 845 credits (REAL, account_get_usage 37,143 -> 37,988), transcript 0. 20 lines / 143 words / 8 tags. SPEED 1.00. Raw
  take 54.8 s; gaps widened to 59.7 s (silences before the bell, the stand-up, "Nobody", the twist, "on your side", the A/B).
- Look (v4, 2nd episode in it): own palette = cold LED floodlight (white-mint) over violet night, red-and-white boom barrier, red
  crossing lamps flashing, one warm hut bulb, signal green; serif captions; grain + bloom + handheld; rack focus on the rail and
  the lantern; whip pans on the scare cuts; dutch angles. New files: `engine/sets_crossing.js` (crossing world, `crawlerSide` /
  `crawlerFront` with a crawl->stand morph, barrier, signal, hut, lantern, note, bell+clock (2:40, the only time), winch,
  upside-down face close-up), `part9.js`, mix.py `part9` (synth electric crossing bell at 18 Hz, night wind, knuckle taps on the
  sleepers, barrier motor, winch creak, joint cracks, child whisper).
- Story (clarity test a): "A new gatekeeper at a railway crossing must close the gate when the bell rings and never open it for
  anyone on foot. The bell rings, no train comes; a man crawls up the tracks on all fours, back bent backwards, stands up taller
  than the signal post and calls in the gatekeeper's little brother's voice, so he opens the gate. Nobody is there, only the last
  gatekeeper's lamp: the thing was waiting for the gate to open, and now it's on his side." (b) captions + stills read as:
  something on the tracks / on all fours / back bent wrong / gatekeeper at the level crossing / two rules (note 2.6 s) / bell /
  close the gate / anyone on foot (prints of four limbs on the road) / bell rings / gate closes / rule one kept / no train /
  him crawling toward you / he stands up / taller than the signal / a small voice: Bhaiya, it's me / your little brother / you
  lift the gate / rule two broken / nobody / the last gatekeeper's lamp / waiting for the gate to open / now on your side (his
  face over your shoulder) / him standing behind you at the open gate. A stranger can retell it.
- 25 shots: bright crossing hook (head jerks at 0.3 s, cut closer at 1.75 s), rail-level profile with rack focus, you stepping out
  of the hut with a lantern, note, bell + clock, winch, road with four-limb prints, bell hammering, barrier lowering, your face,
  track POV (empty, then him crawling out of the dark), your face, stand-up behind the barrier, SCALE shot (him > signal post,
  you small by the hut), upside-down face talking, winch trembling, your face, barrier lifting behind you + punch-in, empty
  crossing with floodlight stutter, lantern insert, track POV signal turns red, raised barrier against the sky, your face with his
  face rising over your shoulder (focus pull on "side"), A/B over the last shot (you at the open gate, him standing right behind
  you), loop cut back to frame 1.
- Choice offered: **Which rule would you break? A) leave the gate up (when the bell rings)  B) open it for him** ("Just type A or B").
- Hook title (frame 1, 1.7 s): "Never open the gate." YT title: "Bent backwards on all fours, a man crawled to my railway gate |
  NIGHT SHIFT #shorts" (analytics 2026-11-25: silhouette-wrong detail inside the first 6 words; compare with Ep 5's late detail).
- Measure: YT views at 10 h / 34 h vs Season 1 Ep 4 (704 / 983) and Ep 5 (25 at 10 h); IG skip rate vs 33-35%.
