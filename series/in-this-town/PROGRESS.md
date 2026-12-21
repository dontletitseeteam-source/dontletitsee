# IN THIS TOWN — progress log

**2026-12-22 02:55 IST (creator run, second session of the night): #13 "Say Cheese" BUILT and QUEUED for 2026-12-25 (narrated, 39.1 s, 0 credits). This session's network reached Hugging Face (13 MB/s), PyTorch and the GitHub release files again, so the 01:10 block was per-session. The queue is full to 12-25; the next free date is 12-26.** (Earlier note, resolved: 2026-12-22 01:10 IST (creator run): NO BUILD, #13 (12-25) NOT MADE. This session's network policy blocks huggingface.co, download.pytorch.org and github.com release files (403 from the proxy), so DreamShaper, Depth Anything, Chatterbox, the Kokoro model files and faster-whisper could not be installed; only pypi, npm, jsDelivr and raw.githubusercontent answer. ElevenLabs is still payg (no spend). The 12-22 11:00 run (or the 12-23 / 12-24 runs) must build #13 for 12-25: check huggingface.co first. 12-22 review: narrated #9 beat both streams (1,684 reach, 26.2 s watched, 16.5% skip): give #13 a one-too-many count stated in the first 5 s and paid off in the last line (see ANALYTICS 12-22); stream or narrated by story.)

**NEXT (creator, updated 2026-12-22 02:55 IST):** queued: 12-22 #10 "Sing Back", 12-23 #11 "Still Hungry" (P9 stream #3), 12-24 #12 "Somewhere to Stand" (P9 stream #4), **12-25 #13 "Say Cheese"** (narrated, below). The next free date is **12-26** (a day-after-Christmas idea is in the ideas line below: the tree put out by the curb). Judge #13 on 12-26 against #9 (reach at 10 h, watch seconds, shares): same lever (a count that does not add up, first 5 s -> last line), new picture idea, shorter (39 s).
**12-21 review: the stream is 2 for 2** (#7 1,162 and #8 1,081 reach at 10 h; #8 re-used #7's pictures with another voice, so it is the format) while narrated In This Town reached 131-391. New slots are streams. Reach stops growing after ~10 h, so the first 15 s decide. Judge #11 on 12-24 and #12 on 12-25 against #7/#8 (reach at 10 h, average watch seconds, shares).
Check `curl -s -o /dev/null -w "%{http_code}" https://huggingface.co` first (it differs per session; it worked on 12-19, 12-20 and 12-21). ElevenLabs is still **payg** (owner rule: no spend); `account_get_usage` first every run. #2 "The Better Son" never went out on Instagram (entry still `queued`).
**Ideas for 12-25 to 12-27:** Christmas Day / the day after (returns, leftovers, the tree going out to the curb: "In this town, the day after Christmas, you put the tree out by the curb. If it's back inside in the morning, you're the one going out."); for 12-30 to 01-01: "In this town, nobody counts down out loud on New Year's Eve. Something counts back." **The recurring streamer cast is now three (Milo #7/#8, Pip #11, Dex #12) + the donation robot in all of them:** a crossover (one streamer watching another's stream, the robot donating to both) is the lore-drop idea from the 12-21 scan.
**Five pipelines now, pick by story:** (A) `ep6/` = narrator + puppet creature, 14 blended pictures, ~2 h 25 min. (B) `ep7/` = LIVE STREAM (package P9), ~1 h 15 min. (C) `ep10/` = narrator + ONE painted puppet blended once + cut-out groups + plates, ~1 h 15 min. **(D) `ep11/` = LIVE STREAM with ONE painted puppet (`paint_sweep.py` -> `localgen.py --hires` -> `sweep.py`), a talking closed-mouth portrait (`people.Talker`), 2 plates; ~1 h 05 min (setup 7 min, pictures ~20 min, voice ~10 min, render 4 min).** **(E) `ep12/` = LIVE STREAM with a painted puppet + painted props that DEFLATE (`paint_stander.py` -> one blend per sheet -> `stander.py`: `Stander` + `Infl`), a real plug yank (`show.plug_parts`: plugs and cords cut by colour, wall inpainted, empty sockets copied); ~1 h 35 min.** Run Chatterbox alone or pause it: next to an SDXL blend both swap (12-21: a 6-min blend took 15 min).
**Setup that worked on 12-20 (~7 min, in the background):** `fallocate -l 18G /root/swapfile; mkswap; swapon`; `pip install --break-system-packages torch torchvision --index-url https://download.pytorch.org/whl/cpu`, then `diffusers transformers accelerate safetensors huggingface_hub faster-whisper cairocffi opencv-python-headless soundfile scipy kokoro-onnx`; DreamShaper: `snapshot_download("Lykon/dreamshaper-xl-lightning", local_dir="/root/models/dsxl", allow_patterns=["*.json","*.txt","tokenizer*/*","*fp16*.safetensors"])`; Chatterbox: `python3 -m venv /root/cbx; /root/cbx/bin/pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu; /root/cbx/bin/pip install chatterbox-tts`; Kokoro files from github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/ into /root/models/kokoro. faster-whisper: pass numpy audio (its file decoder fails with this PyAV).


## #13 "Say Cheese" (narrated; seasonal: Christmas Day; for 2026-12-25; creator run 2026-12-22 01:12-02:55 IST)
Sources: `in-this-town/ep13/` (script.txt, vo_lines.json, vo_kok.py (Mom + the thing), cbx_takes.py, vo_make.py (whisper picks takes, cuts lines), prompts.json + prompts2.json (room, four full-body people, portraits, ornament), localgen.py, depth.py, prep13.py + prep_sleeve.py (cut-outs, studio floor taken out), fix_red.py (the hero's hoodie dyed red), fix_ball.py (the ornament dyed red, its glass = the reflection mask), fix_feet.py,
paintlib.py + paint_snap.py (THE ONE WHO TAKES THE PHOTO in seven parts) + prompts_i2i.json (its one blend) + snap.py (its puppet + paper scraps), people.py (+ `padk`: only cloth below a portrait), engine25.py, tree.py, sweep.py (helpers), show.py = the shots (photo(), card(), reflection()), build.py = timeline + sound, cover.py, render.sh, enc.sh, spots.json, img/ masks/ audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p13.mp4` (39.1 s, 16.4 MB, -14.5 LUFS, peak -0.8 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `5ab1790` (mp4 200 video/mp4 16,432,610 B, jpg 200 image/jpeg 566,831 B, both byte-identical).
- **Why:** the 12-22 review: narrated #9 beat both streams (1,684 reach, 26.2 s watched, 16.5% skip); what #9 and #7 share is a count with one too many, stated in the first 5 s and paid off in the last line. #13 keeps that lever with a new picture idea: the family Christmas photo, posted on Christmas Day, when everybody has just taken one.
- **Story (standalone):** "In this town, you never ask who took the Christmas photo. There's four of us. All four of us are in it." (the print, 1 2 3 4; SO WHO TOOK IT?) "Dad said, it was the timer." (THE TIMER!) "That camera doesn't have a timer." (the camera, held by long pale fingers: NO TIMER) "So I checked the old ones. Every year, it's from a little higher." (2022 / 2023 / 2024, each photo from higher up: 6 / 8 / 11 FT UP; a hole cut out of each: Mom's eye, Dad's eye, the kid's smile, never mentioned) "This year, I zoomed in on the ornament." (ZOOM, ZOOOOM: in the red glass ball, behind the backs of their heads, the thing holding the camera; HUSS x3) "It was smiling, too." "Mom said, don't ask." (long fingers land on her shoulder) Mom: "Just say cheese." "So I asked." (everybody freezes; the camera comes down: no face, just MOM'S EYE, DAD'S EYE, MY SMILE taped on) HUSS x6 with three flashes in the dark, closer each time. "It wasn't even mad. It's just never been in one." (NOT IN IT x3) "So now, it's in the photo. There's four of us. There's five in the photo. So, who took this one?" (a much bigger shadow with a camera comes up over all five; its paper smile falls off) From below, a far bigger camera: "Say cheese." FLASH -> the print, its smile gone: IS EVERYONE IN YOUR PHOTO? YES / NO.
- **Applied from the 12-22 review:** one count that does not add up from second 3 to the last line (four of us, all four in it -> five in it, so who took this one?); frame 1 bright and saturated (hookcheck V 130-168, S avg 126 PASS: it was V 122 before lifting the hook grade); shots mostly 0.5-2 s (the longest picture is the end card); a habit send line in the caption ("the one who takes every photo and is never in it"); narrated, because the count lives in a photo, not in a chat.
- **v8 recipe check:** rule in the first words / catch (four of us, all four in it) / reason to break it (the timer lie, the photos from higher up, the ornament) / the break (he asks) / escalation (flashes) / twist (it only wanted to be in one) / last line mirrors the count and opens a worse question (PASS); red-hoodie kid talking to us (PASS); fast chopped huss x6 + a slow set (PASS); AI pictures, code moves the puppet and draws the prints, scraps, reflection, flashes, captions (PASS); global setting; no known character or brand (a plain mint-green camera with no name); voice: free local (payg).
- **Our own creature:** THE ONE WHO TAKES THE PHOTO: far taller than the tree, a knitted purple-and-gold Christmas jumper with a tall rolled collar and sleeves that go on for ever, thin charcoal legs in red tartan slippers, long pale bony fingers, a blank smooth head; the face is scraps cut out of the family's photos (Mom's eye, Dad's eye, the kid's smile) taped on. Not any known character.
- **New in the engine:** (1) `snap.py`: a knitted sleeve laid along a curve in slices (any length, bends round a camera or round somebody's shoulders), hands drawn in front of people while the arms stay behind them, paper scraps cut from portraits with a white edge and tape, which flap on the breath and can fall; (2) `show.photo()`: every family photo composed from one full-body picture per person (the count can't go wrong, unlike text-to-image "a family of four", which drew six), viewed from higher up with a perspective warp, holes cut out of faces, printed on a card with a handwritten year; (3) the reflection: the room behind the camera, the backs of four heads and the thing, warped like a mirror ball and tinted into the ornament, under its glitter; (4) a guilty Dad and a manic Mom from portraits (`padk`: only sweater below the picture, no mirrored neck); (5) sound: Joy to the World (1848, public domain) on our music box, shutter clicks as hi-hats, the flash charging as the riser, print motor, a much deeper second voice.
- **Clarity test:** whisper small.en on the final file returns every line word for word except the last, deep "Say cheese." (heard "Same chees"; the caption says SAY CHEESE; three free voices were tried, bm_fable was the clearest). A stranger gets: the rule, four people all in the photo, the timer lie, the photos from higher up, the thing in the ornament, Mom's warning, he asks, its face is theirs, it only wanted to be in one, now five in the photo, then who took it. PASS.
- QA: contact sheets of test frames, full-size frames and the final file looked at; fixed: six people from one prompt (one picture per person instead), the hero's hoodie blue (dyed red), the sister cut out of the 2025 print by the high angle (row tightened), the ornament outside the photo, a green ornament (dyed red), the thing holding a camera AND hugging them (four hands: no camera in the photo of five, its camera is held by the bigger one), Dad's face under a sleeve (hands in front, arms behind), the reflection's face under the glitter, mirrored necks under the portraits, labels and a bubble cut at the frame edge, HUSS text over its eye, studio floor under the shoes, the sister standing on a gift box, a 4 s single framing of the five (now three framings), captions during SO WHO TOOK IT?, frame 1 too dark (V 122 -> 130), loudness -15.6 LUFS (-> -14.5). The voices have not been heard by a person (whisper only).
- Known flaws: the kid's mouth in "MY SMILE" comes from a portrait that had two stacked faces (only the top smile is used); the deep last line is the least clear; the kneeling thing's short legs show between the family in the photo of five.
- Time: ~1 h 45 min (pictures ~35 min, the blend 8 min, voices ~10 min, render ~5 min per pass, three passes). Cost: **0 credits.**

## #12 "Somewhere to Stand" (P9 IRL STREAM #4; seasonal: Christmas Eve; for 2026-12-24; creator run 2026-12-21 01:12-02:45 IST)
Sources: `in-this-town/ep12/` (script.txt, vo_lines.json, vo_kok.py (robot + synthetic reference voice), cbx_takes.py, vo_make.py, prompts.json (Dex, yard, outlet, living room), prompts2.json (cartoon 1024 portraits, not needed), localgen.py, depth.py, prep12.py (cut-out),
paintlib.py + paint_stander.py (THE STANDER in six parts + four normal inflatables) + prompts_i2i.json (one blend per sheet) + stander.py (`Stander` puppet, `Infl` sprites that deflate), people.py, ui.py (present icon on the donation alert), engine25.py, tree.py, sweep.py (helpers), show.py = the shots, build.py = timeline + sound, cover.py, render.sh, enc.sh, spots.json, img/ masks/ audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p12.mp4` (45.7 s, 17.7 MB, -14.6 LUFS, peak -0.6 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `785f291` (mp4 206 video/mp4 17,732,922 B, jpg 206 image/jpeg 522,092 B, both byte-identical).
- **Why:** the 12-21 review: #8, a re-cut of #7's stream with another voice, reached 1,081 in 10 h with 5 shares, so the stream FORMAT is the winner (2 for 2). #12 keeps the stream screen and the robot and changes the streamer (Dex), the voice and the pictures again.
- **Story (standalone):** Dex, a prank streamer of our own, on Christmas Eve: "In this town, on Christmas Eve, you never unplug the inflatables. They're not for us. They're so it has somewhere to stand." Behind him a row of yard inflatables, one far taller and thinner than the others, whole and centred; it tilts its head at 0.4 s. "Prank stream. I'm unplugging the whole street." Robot: "Bro. Which one is it?" "It's a story, chat. Three, two, one." The plugs fly out of the outlet (UNPLUGGED). "Snowman. Reindeer. Penguin. Gingerbread." each sags flat as he names it, "and one that doesn't go down." It breathes (slow huss x3, the body swells). Robot: "That one doesn't have a cord." (its round feet in the snow, no base). "Plug them back in!" its painted eyes come alive, it steps out of the row, runs at the phone (huss x6, the painted smile opens wider than its face), CONNECTION LOST. Home: "Okay. I'm home. Door's locked. No inflatables here. My mom hates them." It already stands next to the tree behind him (the chat sees it). Robot: "Then where is it going to stand?" "Chat? Why is everybody typing, next to the tree?" The camera finds it, still, cap bent against the ceiling: "It found somewhere to stand." CHRISTMAS MORNING: it wears a big red bow; "Merry Christmas, chat. Mom loves the new decoration." It turns its head to us. DO YOU HAVE INFLATABLES? YES / NO.
- **Applied from the 12-21 review and scan:** a stream again (2 for 2) with new pictures, a new streamer and a new voice; a send line about a habit ("the friend who unplugs everything to save power", after #8's habit line got 5 shares); a rule with a built-in catch the viewer applies to themself ("so it has somewhere to stand" -> do YOU have inflatables?); every picture <= ~2.5 s except the creep-in reveal; a recurring streamer cast (lore).
- **v8 recipe check:** rule in the first words / catch / reason to break it (a prank stream) / the break (he unplugs the street) / escalation / twist (it follows him to wherever it can stand) / dark-funny last line (PASS); fast chopped huss x6 + a slow set (PASS); AI pictures, code moves the puppet and the props and draws the stream, eyes, mouth, bow, cords, captions (PASS); global setting (PASS); no real streamer, platform or brand; no known character (generic inflatables of our own: our reindeer has a BLACK nose) (PASS); voice: free local (payg).
- **Our own creature:** THE STANDER: dressed like a cheap yard inflatable (glossy white vinyl, red candy-cane spiral stripes, a floppy striped stocking cap, painted black oval eyes and a painted red smile, three green buttons), far too tall and thin, very long striped arms with puffy mittens, thin striped legs, round feet; no fan, no cord. Not any known character.
- **New in the engine:** (1) `stander.Infl`: props that deflate (sag, lean, folds darken as the air goes out); (2) `Stander`: painted eyes that come alive (bigger, glossy, a moving glint), a painted smile that opens past the face with rings of vinyl-white teeth, `breath` swells the body, `bow` puts a gift bow on its cap; (3) a real plug yank: plugs and cords cut out of the picture by colour, the wall inpainted, empty sockets copied from the upper pair, the cut-out flies down with motion blur; (4) orange cords laid from each base to the outlet; (5) music: "We Wish You a Merry Christmas" (traditional, public domain) on our music box, blower-fan hum that spins down on the unplug, air hiss + a sliding tuba note per deflation, vinyl squeaks.
- Voices: Dex = Chatterbox led by a synthetic Kokoro am_liam reference (whisper small.en heard every line; "prank stream" is heard as one word, so C2 is one uncut line); robot = Kokoro bm_lewis. Rejected: portrait D_a (realistic skin, long neck); a badge on Dex's jacket cloned out.
- **Frame 1:** bright dusk front yard, the house covered in lights, a snowman, a penguin and a gingerbread man in a row and THE STANDER whole and centred among them (far taller), Dex big in front talking; it tilts its head at 0.4 s, a punch-in on "unplug". hookcheck on the final file: V 134-135 (PASS; 125 before lifting the grade), S 107-111, avg 108 (PASS).
- **Clarity test:** whisper small.en on the final file returns every line word for word except "prank stream" (heard "praint stream"; the caption carries it). A stranger gets: the rule, why (so it has somewhere to stand), the prank, which one is it, the unplug, four go flat, one stays up, it breathes, no cord, it comes at him, home, no inflatables at his house, where will it stand, next to the tree, the new decoration. PASS.
- QA: contact sheets of test frames, full-size frames and the final file looked at; fixed: frame 1 too dark (V 125 -> 135), snowman and reindeer hidden behind Dex (row moved back and re-spaced), flat piles under the chat (row moved up the lawn), arms crossing in front of the body (swing direction), an 8.8 s single framing at home (now four shots), the stander's face under the LIVE header at home (shorter, camera lower), a HUSS pop under the robot banner and then over its face (moved aside), file 19.18 MB (re-encoded at crf 23: 17.7 MB). The voices have not been heard by a person (whisper only).
- Known flaws: Dex has slightly realistic skin (like Pip); the reindeer is only half in frame at the right edge.
- Time: ~1 h 25 min (01:12-02:35 IST). Chatterbox next to an SDXL blend made both swap: run them one after the other.
- Cost: **0 credits.**

## #11 "Still Hungry" (P9 IRL STREAM #3; seasonal: Christmas Eve; for 2026-12-23; creator run 2026-12-20 01:12-02:20 IST)
Sources: `in-this-town/ep11/` (script.txt, vo_lines.json, vo_kok.py (robot + synthetic reference voices), cbx_takes.py, vo_make.py (whisper picks takes, cuts lines, robot words), prompts.json + prompts2.json (portraits), localgen.py, depth.py, prep11.py (cut-out),
paintlib.py + paint_sweep.py (THE SWEEP painted in six parts) + prompts_i2i.json (its one blend) + sweep.py (its puppet), people.py (+ `Talker`), ui.py (stream screen), engine25.py, tree.py (affine/paste), show.py = the shots, build.py = timeline + sound, cover.py, render.sh, enc.sh, spots.json, img/ masks/ audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p11.mp4` (45.1 s, 18.3 MB, -14.4 LUFS, peak -0.5 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `07fa50d` (mp4 200 video/mp4 18,341,932 B, jpg 200 image/jpeg 408,657 B, both byte-identical).
- **Why:** the 12-20 review: #7, the first stream, reached 1,162 people in 10 h (3x #5, 9x #6), 18.4 s watched, 2 shares. #11 keeps the stream screen and the robot and changes the streamer, the voice and the pictures, so it shows whether the FORMAT is what works.
- **Story (standalone):** Pip, a streamer of our own, runs a Christmas Eve cookie cam. "In this town, on Christmas Eve, you leave cookies by the fire. And nobody watches it eat them. If the plate's still full in the morning, it ate something else." Behind her, two long legs in buckled boots
  hang down the chimney over the fire; the chat sees them first. Robot: "Pip. There are legs in your chimney." (the camera goes to the fireplace; the legs yank up). "Those are stockings. Relax. So, I'm not watching. I'm going to bed. You're watching." (her loophole) "Goodnight, chat.
  Don't eat my cookies." 12:00 AM: lights off, soot falls, the fire goes out by itself, the legs come down to the hearth; the camera climbs THE SWEEP from its boots to its face, taller than the fireplace; it bends to the plate and sniffs (slow huss x3). Robot: "It's not eating the cookies."
  It turns to the phone, embers light in its eyes, the viewer count falls (42,000 -> 1) and names leave the chat. Robot: "Why is the viewer count going down?" It walks to the phone; its mouth opens wider than its face (fast huss x6); connection lost. Morning: "Morning, chat! Did it come?
  Aw, the plate's still full." (STILL FULL) "Wait. Why is there only one of you?" (red ring on the count: THAT'S YOU) Robot, from the_chimney, $1: "Still hungry." Behind her the legs drop back down the chimney (the frame-1 picture again: a loop). PART 2?
- **v8 recipe check:** rule in the first words / catch / reason to break it (the stream: "I'm not watching. You are.") / the break (42,000 people watch) / escalation / twist (it ate the viewers) / dark-funny last line + twist about YOU (PASS); fast chopped huss x6 + a slow set (PASS);
  AI pictures, code moves the puppet and draws the stream, embers, mouth, soot, captions (PASS); global setting (PASS); no real streamer, platform or brand; no Santa or any known character (PASS); voice: free local (payg).
- **Frame 1:** bright warm living room, the fire burning, a row of stockings, the plate of cookies on the hearth, two long legs in buckled boots hanging down into the fireplace (they kick at 0.5 s), Pip big in front talking. hookcheck on the final file: V 131-133 (PASS), S 101-105 (PASS) (it was V 110 before lifting the grade).
- **Clarity test:** whisper small.en on the final file returns every line word for word after moving a drum hit off "it ate" (it was heard as "it aches"). A stranger gets: the rule, the catch, legs in the chimney, her loophole, it comes, it won't eat, the count falls, it comes at the phone, the plate is full, one viewer is left = you, still hungry. PASS.
- **Our own creature:** THE SWEEP: a pale porcelain-skull face with deep eye sockets (embers lit in code), a crooked black stovepipe hat with a dull red band, a long soot-black coat with brass buttons and a high collar, long thin charcoal legs in buckled boots, long grey skeletal fingers; no mouth painted. Not any known character.
- **New in the engine:** (1) `people.Talker`: a closed-mouth portrait talks (jaw slides down, a dark opening with teeth between the lips) and blinks; (2) `sweep.py`: six-part puppet rendered into its own layer, clipped to a mask (legs seen only inside the fireplace opening), `feet_for()` places it by where its face should land; ember eyes, a mouth with three rings of teeth and a glowing throat;
  (3) a fire that dies on the picture (inpainted cold version cross-faded), soot falling down the flue, a night grade with only the tree glowing, the plate cut from the close-up and set on the hearth; (4) the stream: a falling viewer count with grey "left" lines, a cookie donation icon, a THAT'S YOU ring; (5) music: Jingle Bells and Silent Night (public domain) on our music box, a fire crackle, creaking joints.
- QA: contact sheets of test frames and the final file looked at; fixed: an upside-down mirrored face under the first portrait (replaced by a 768x1344 portrait), Pip covering the fireplace in frame 1 and in the ending (smaller, further left), the creature falling sideways when it "unfolded" (now a camera climb from boots to face), its head cut off in the wide night shot (lower), its face hidden by the banners (placed by face position), dark unreadable legs at night (brighter grade), overlapping HUSS pops, THAT'S YOU over the title, frame 1 too dark (V 110 -> 131).
  Rejected pictures: two portraits (cropped hat / photoreal girl). The voices have not been heard by a person (whisper only).
- Known flaws: Pip is a 3D-film girl with realistic skin, less cartoon than Milo; the long creature legs read dark blue rather than black in the warm light.
- Time: ~1 h 05 min. Cost: **0 credits.**

## #10 "Sing Back" (seasonal; for 2026-12-22; creator run 2026-12-19 01:14-02:30 IST)
Sources: `in-this-town/ep10/` (script.txt, vo_lines.json, cbx_takes.py, vo_make.py, prompts.json + prompts2-4.json (retries), localgen.py, depth.py, prep10.py, paint_tall.py + prompts_i2i.json = the caroler, tall.py = its puppet, people.py (kid, Mom),
engine25.py, show.py = the shots, build.py = timeline + sound (choir), cover.py, render.sh, enc.sh, fonts/Caveat.ttf, img/ masks/ audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p10.mp4` (41.1 s, 17.3 MB, -13.8 LUFS, peak -0.9 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `e9f8eba` (mp4 200 video/mp4 17,267,109 B, jpg 200 image/jpeg 542,742 B, both byte-identical).
- **Story (standalone):** "In this town, if carolers knock after ten, you don't open the door. You sing back. Every year, there's one more of them." (polaroids: 2023: 3, 2024: 4, 2025: 5) Knock knock knock: "Tonight there were six" (1-6 over their heads). "One of them was taller
  than the porch" (PORCH line; it breathes in: huss x3, its neck grows on each breath). Mom sings back, Dad sings back, even the dog howls back. "I don't sing. Not even happy birthday." He opens the door "just to say, we're good": a wall of green coat, the scarf-neck
  goes up out of the door frame; the song stops dead; its head comes down into the doorway upside down; eyes open; "and opened its mouth. Wider." (huss x6, a mouth bigger than its face). "The others weren't singing. They were crying. In tune." "Now I'm in the choir.
  I don't sing. I just move my mouth." (his mouth moves with the carol, no sound) "Now there's seven." (1-7, 7 = him) "Next stop, your house. Sing back." Peephole fisheye: the seven at YOUR door, its face comes to the glass. WOULD YOU SING BACK? A) SING B) OPEN.
- **Applied from the 12-19 review:** the hero breaks the rule because of a trait people tag friends for ("never sings"); the IG caption: "Send this to the friend who never sings. Not even happy birthday."; one question from second 5 ("one more every year") answered in the last line
  ("now there's seven"); the creature is a puppet (#6's watch time); a row of normal ones with ONE too tall in the middle in frame 1 (the @lexter2025 winner picture).
- **v8 recipe check:** rule in the first words / catch / reason (never sings) / break (opens the door) / escalation / twist (the carolers are everyone who opened the door) / dark-funny last line + twist about YOU that loops to the rule (PASS); red-hoodie kid talking to us (PASS);
  fast chopped huss x6 + a slow set (PASS); AI pictures, code moves the puppet and draws mouth, eyes, tears, notes, polaroid frames, captions (PASS); global setting (PASS); voice: free local (payg).
- **Frame 1:** bright warm house front covered in lights, five normal carolers in a row with the too-tall one whole in the middle, the kid in front talking; it turns its head at 0.4 s. hookcheck V 131-145 (PASS; 122 before lifting the grade), S 117-136, average 122 (PASS).
- **Clarity test:** whisper on the final file returns every line; near-misses all carried by the captions ("dog" heard as "dogs", "in tune" as "and tuned", "next stop" as "next up"). A stranger gets: the rule, one more every year, six tonight, one too tall, the family sings, he never sings,
  he opens the door, it stops, its mouth, the others are crying, he is in the choir now, seven, your house next. PASS.
- **Our own caroler:** pale porcelain round face with rosy cheeks, eyes shut while singing, red knitted hat with white fur and pom-pom, a neck that is only red-and-cream scarf rings, long bottle-green coat with fur collar and gold buttons, black gloves, red songbook. No mouth painted:
  the code draws it. Not any known character.
- **New in the engine:** (1) `tall.py`: a neck of scarf rings laid along a curve (any length, bends, grows per breath, hangs the head upside down); live eyes (shut -> open, tiny pupils) and a mouth that grows past the face with rings of teeth; `thin` narrows the coat, `follow=0` keeps
  the head upright; (2) the door's own picture bent in perspective so it swings open; (3) peephole fisheye; (4) polaroids with handwriting; (5) a choir synthesized in code (saw voices, vibrato, 3 detuned per part + harmony, formant filters: "aah" carolers, "eh" family,
  "oh" for the tall one an octave down, muffled until the door opens); a howl; (6) Mom's mouth sings with the carol (people.py rig on a whole picture).
- QA: contact sheets of test frames and the final file looked at; fixed: carolers too small next to a fat giant (coat narrowed, groups bigger), ground strips in the cut-outs, the music-note glyph missing from the font (drawn as shapes), Mom's stretched eyelids and "fangs" (mouth range lowered),
  the head entering the doorway from the side (kept upside down from the start), the looming head too high, numbers cut at the frame edge, a logo-like badge on the scarf picture (cloned out), the cake sticker on his face. Rejected pictures: three two-faced Moms, a two-faced kid, a dog that
  would not howl (the head is tilted back in code instead). The voices have not been heard by a person.
- Time: ~1 h 15 min. Cost: **0 credits.**

## #9 "The Last Present" (seasonal; for 2026-12-21; creator run 2026-12-18 01:12-02:55 IST)
Sources: `in-this-town/ep9/` (script.txt, vo_lines.json, cbx_takes.py, vo_kok.py, vo_make.py, prompts*.json, wrap_paint.py + mix_wrap.py + wrap.py = the wrapped ones, fix_plates.py / make_table.py / fix_pan.py / fix_dad.py / fix_deo.py / fix_night.py /
cut_boxes.py / prep.py = picture repairs, people.py, engine25.py, show.py = the shots, build.py = timeline + sound, cover.py, render.sh, enc.sh, fonts/Caveat.ttf, img/ masks/ audio/, qa_sheet.jpg).
Output `outputs/in-this-town-p9.mp4` (42.4 s, 17.9 MB, -14.4 LUFS, peak -1.0 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `3ad032b` (mp4 200 video/mp4 17,883,020 B, jpg 200 image/jpeg 522,011 B, both byte-identical).
- **Story (standalone):** "In this town, you never open the last present. Somebody wrapped it for a reason. There's four of us. There were five presents." Socks, a candle, a hamster, deodorant (a countdown: 4 LEFT ... 1 LEFT). The last one is taller than Dad and it breathes
  (the paper sucks in: huss). Dad says leave it, so they have pancakes; it stands behind them. At night he peels off one piece of tape: an eye. Then he reads the tag, from Grandma: "It can't see you through the paper, sweetie." It sees him, it tears itself out (huss x6).
  "So now, we're the ones in paper. Mom did the corners. Every night, it walks around the table. It can't see us. There's four of us. Last night, I counted five." Two identical wrapped dads: WHICH ONE IS DAD? LEFT / RIGHT. The left one breathes and has dark fingers.
- **v8 recipe check:** rule in the first words / catch / reason / break (one piece of tape) / escalation / twist (the paper was for us) / last line mirrors the count from second 5 (PASS); red-hoodie kid, now talking to the camera (PASS); fast chopped huss x6 + two slow sets (PASS);
  AI pictures, code moves the puppets and draws the tag, tape, eye, hands, captions (PASS); global setting (PASS); voice: free local (payg).
- **Frame 1:** bright living room, the whole too-tall wrapped figure standing among small normal presents, the kid in front talking; it tilts its head at 0.4 s. hookcheck V 135-172 (PASS), S 118-170, average 134 (PASS, the highest of the show).
- **Clarity test:** whisper on the final file returns every line ("open" heard as "opened", "did" once as "to"; the captions and pictures carry both). A stranger gets: the rule, 4 people and 5 presents, it is alive, the tag explains the rule, they hide in paper, one too many at the table. PASS.
- **Shot length:** most pictures stay 0.5-1.8 s; the longest is the thing bending over the table, 2.6 s (34.1-36.7 s); the tag scene has four cuts (fix of the 9 s hold in #8).
- **Before building again from these sources:** copy `ep9/fonts/Caveat.ttf` to `~/.fonts` and run `fc-cache -f` (the tag's handwriting), `pip install cairocffi`.
- **Trick worth keeping: paint it WHITE, blend it once, colour it in code.** Two img2img blends (a full-figure pair + a head) give six different characters in any paper; print and ribbon follow the folds. `wrap.py` bends, nods, hops, breathes and tears them.
- QA: contact sheets, dense 10-a-second sheets and full-size frames looked at; fixed: a photoreal Dad (thrown away: a real-looking person), a second face printed on Dad's hoodie, a picture printed on the kid's hoodie, a stranger in the breakfast picture, an unwanted long dining table seen
  end-on (painted a wide one), the creature cut off when it leans, candles in front of the eye and fingers, numbers out of time with the voice, captions over faces. The voices have not been heard by a person.
- Known flaws: Dad has long hair at breakfast and short hair in the living room; the dark hands are drawn, plainer than the pictures (on screen 0.7 s).
- Time: ~1 h 40 min. Keep SDXL alone in memory: with whisper running next to it a picture takes 330 s instead of ~150 s.
- Cost: **0 credits.**

## #8 "Forty-Two Has a Hat" (P9 IRL STREAM #2; standalone + Part 2 of #7; for 2026-12-20; creator run 2026-12-17 11:00-11:30 IST)
Sources: `in-this-town/ep8/` (script.txt, vo_lines.json, vo8.py, audio/L_*.mp3 + lines.json, build.py, show.py, cover8.py, t.sh, qa_sheet.jpg); pictures, masks, spots and puppets are read from `../ep7`.
Output `outputs/in-this-town-p8.mp4` (43.9 s, 17.8 MB, -14.6 LUFS, peak -0.7 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `3f2115a` (mp4 200 video/mp4 17,845,558 B, jpg 200 image/jpeg 613,798 B, both byte-identical).
- **Why a re-cut:** this run's shell got 403 from the proxy for huggingface.co, download.pytorch.org and openaipublic.azureedge.net: no DreamShaper, no Chatterbox, no whisper. GitHub (Kokoro) and PyPI still worked. So, like #2 re-cut #1,
  #8 re-uses the #7 pictures and the #7 tree puppet with new shots and a new story. **If Hugging Face is back next run, #9 goes back to new pictures.**
- **Story:** forty-two (Milo, turned into a small tree in his yellow hat and boots at the end of #7) goes live the next morning. "In this town, if a tree is wearing a hat, you say hello. Because it used to be somebody." (flash of
  last night's Milo). Robot: "Bro. You're a tree." The sign: 40 -> 42. "And it counted me back" (forty-one bends over him). "Good news, I can still stream. Bad news, no hands." (the phone tips into the snow). Somebody walks past
  (shadow, steps); "They didn't say hello. So they took forty-one home." A clip from the chat: forty-one in a living room, its lights go out, two eyes stay on. "Wait. Somebody picked up my phone. Hi. Did you say hello?" Silence, his
  bulbs flicker, the chat spams HELLO, the camera flips by itself: forty-one right behind you (huss x6). Robot (forty_one, $41): "Forty-three has a phone." Needles grow in over the screen. PART 3?
- **v8 recipe check:** rule in the first words / catch / reason / break / escalation / twist about YOU / dark-funny last line that answers the rule (PASS); fast chopped huss (PASS); AI pictures (re-used), code moves the puppets and draws
  the stream (PASS); no real streamer, platform or brand (PASS); voice: free local (payg).
- **Frame 1:** bright morning lot, forty-one whole (taller than the row, red boots), forty-two in the hat in front, talking; hookcheck V 150-154 (PASS), S 77-84 (soft target 100; 65 before the saturation lift).
- **Word times:** no whisper, so every phrase is spoken on its own by Kokoro (exact phrase starts) and words are spread by syllables inside a phrase. The voice has not been heard by a person or by whisper; Kokoro is
  deterministic text-to-speech and was clean in every earlier whisper test (#2-#4).
- QA: contact sheets of test frames and the final file looked at; fixed: the hat cropped in the close shots, the fallen phone zoomed too far (the tree half off screen), "LAST NIGHT" and the clip label under the LIVE header,
  low colour in the morning grade. Engine note: render parts in separate work dirs (`/root/work/w8p0..3`); in one dir the parallel runs overwrite each other's audio files and crash.
- Cost: **0 credits.**

- **Second look by the 11:12 IST run (nothing in the queue or the files changed):**
  - Voice: whisper base.en on the final mix returns every line. Two near-misses, both covered by on-screen text: "chat" heard as "Chad", "has a phone" heard as "as a phone".
  - **Weak spot: 18.8-28.0 s is ONE picture (the fallen phone), 9.2 s without a cut** (PLAYBOOK: never more than 3 s). The rotated plate is too small for the frame, so its edges are mirrored: the fence and the pines fold into a
    kaleidoscope, the hat is cut off at the right edge and the chat sits on forty-one's boot. When the numbers come in, look at the retention curve at 19-28 s first.
  - **For #9:** max 3 s per picture through the middle (cut to the sign, the boots or the chat during a walk-past), and give a rotated shot its own plate, never mirrored edges.
  - Network: at 11:13 IST this run's shell DID reach huggingface.co (DreamShaper file 206, whisper downloaded) and download.pytorch.org (200). The block differs per session: test it every run.
  - Why two runs: the old creator task (11:00 IST) and this one (11:12 IST) both fired. The old one built #8; this one held back. **Always look for a fresh "work in progress" commit on main before building.**

## #7 "Forty-One Has Legs" (package P9 IRL STREAM, first one; seasonal; for 2026-12-19; creator run 2026-12-17 01:12 IST)
Sources: `in-this-town/ep7/` (script.txt, prompts*.json, prep_people.py, people.py, paint_tree.py, split_tree.py, tree.py, fix_plates.py, ui.py, stream.py, cover.py, build.py, spots.json, audio/, img/, masks/, qa_sheet.jpg).
Output `outputs/in-this-town-p7.mp4` (44.6 s, 17.8 MB, -14.5 LUFS, peak -0.9 dBFS, h264 1080x1920 + AAC) + `.jpg` cover; jsDelivr @ `af6d165` (mp4 200 video/mp4 17,813,388 B, jpg 200 image/jpeg 592,414 B, both byte-identical).
- **Why this format:** the owner asked for IRL STREAM horror on 12-11 (v8.5) and it had never been made; #4 fixed the hook (skip 23.0%) but the middle still loses people, and a live chat gives something new every 0.5-1.5 s.
- **Story (standalone):** Milo, a loud streamer of our own (yellow pom-pom hat, yellow jacket, freckles), goes live from a Christmas tree lot. "In this town, you never count the trees after dark. Because if you count one extra, it counts you
  back." The sign says 40 TREES / DON'T COUNT THEM. "I just need one. I don't even own a tree." 38, 39, 40 ... "Forty... one?" The donation robot: "Bro. Forty-one has legs." It tiptoes off behind him while he laughs. "Wait. Where'd it go?"
  Boot prints come towards us, then a tree-shaped shadow grows over them from behind the phone. Robot: "Do not flip the camera." He flips it: the tree is behind him, a mouth full of light bulbs (huss x6, it runs). Home, door locked. "Why is everybody typing tree?" Robot: "You said you don't own a tree."
  The bulbs go out one by one, two stay on. CONNECTION LOST. Morning: the sign says 42. Robot (donation from `forty_one`, $41): "Forty-two has a hat." It is Milo's hat.
- **v8 recipe check:** rule in the first words / catch / reason / break / escalation / twist / dark-funny last line that answers the rule (PASS); fast chopped huss, two triplets + a slow set in the dark (PASS); AI pictures, code only moves them and draws the
  stream screen, bulbs, eyes and captions (PASS); global setting (PASS); hero: NOT the red-hoodie kid, a new character on purpose (v8.5 asks for an original streamer); no real streamer, platform or brand (PASS); voice: free local (payg).
- **Frame 1:** bright dusk, the whole too-tall tree in red rubber boots standing in a row of normal trees (the picture all three @lexter2025 winners share), Milo big in front. At 0.6 s it takes a step closer behind him. hookcheck V 143-146 (PASS), S 108-113, average 110 (PASS).
- **Clarity test:** whisper on the final mix returns every line. A stranger gets: the rule, what happens if you break it, 40 on the sign, 41 counted, legs, it is gone, it is behind him, it followed him home, he was counted. PASS.
- **New in the engine:** (1) **he talks**: the jaw moves with the voice, he blinks, his eyes widen, he holds the phone (people.py); (2) the tree's 71 bulbs are switched in 26 groups, its legs have hips and knees (waddle, tap, run), eyes and a mouth of bulbs drawn
  live (tree.py); (3) the stream screen: LIVE pill, viewer count that ends on 42,000, chat, donation banner that types with the robot's voice (ui.py, our own design); (4) painted sign that gets changed overnight; (5) boot prints that lead to the viewer.
- **Voices:** Milo = Chatterbox led by a SYNTHETIC reference (Kokoro am_puck), so a new character without copying anybody; robot = Kokoro bm_lewis through a small-speaker filter. Music: our trap beat with "O Tannenbaum" (public domain) as a music box.
- QA: contact sheets and full-size frames looked at; fixed: a photoreal first character (thrown away), the model's own letters on the sign, a knee that looked like a copyright sign, cut-off sleeves and pom-pom, captions over his mouth, HUSS over the tree's face,
  the hat floating above the little tree, the chat hiding the yellow boots. The voice has not been heard by a person.
- Cost: **0 credits.**

## #6 "Don't Move It Back" (shelf doll; for 2026-12-18; creator run 2026-12-16 11:12-13:40 IST)
Sources: `in-this-town/ep6/` (script.txt, vo_lines.json, audio/, prompts*.json, fix_plates.py, kid_door.py, paint_doll.py + scenes.json, puppet.py, engine25.py, collect.py,
keep.json, spots.json, build.py, shots.py, img/ masks/ depth/, qa_sheet.jpg). Output `outputs/in-this-town-p6.mp4` (40.6 s, 17.7 MB, -14.2 LUFS, peak -0.7 dBFS, h264 1080x1920
+ AAC) + `.jpg` cover; jsDelivr @ `43351ac` (mp4 200 video/mp4 17,724,566 B, jpg 200 image/jpeg 419,780 B, both byte-identical).
- **Story (standalone, seasonal):** "In this town, the doll on the shelf moves every night. You never move it back." It came with the house. Night 1 the stairs, night 2 the hall "and it was
  taller", night 3 at the basement door, "arms out, like a goalie. It was shaking." He tapes it to the shelf. 3 AM: the basement door opens (huss x6, two eyes in the dark). "It was never
  coming for me. It was holding the door shut. Every single night." He rips off the tape and says sorry, to a doll. It points at the door: "My turn." Last line = the rule again:
  "I hold the door now. Every night. Mom keeps moving me back." Last picture: Mom walks off, the thing stands in front of her with its fingers on her shoulders.
- **v8 recipe check:** rule in the first words / catch / reason ("It's a toy") / break (the tape) / three nights / twist / dark-funny last line that loops (all PASS); same hero (PASS); fast chopped
  huss, two triplets + a slow set at the end (PASS); AI pictures, the painted doll blended in, code only moves it and adds captions, badges, face (PASS); global setting (PASS); voice: free local (payg).
- **Frame 1:** bright living room, the whole doll on the mantel with legs down to the floor; at 0.2 s its arm swings onto his shoulder. hookcheck V 146-159 (PASS), S 110-116 (PASS, target 100; #5 had 94).
- **Clarity test:** whisper on the final file returns every line ("ours" is heard as its homophone "hours"). A stranger gets: rule, three nights, the tape, what comes out, what the doll was doing, his turn, Mom undoes it. PASS.
- **OUR OWN doll:** wooden ball head with a painted hair cap, teal striped romper, mustard scarf, limbs too long. Never the branded elf: no name, red suit, pointed hat or logo, also not in the title or caption.
- **New in the engine:** (1) `puppet.py`: the doll is a puppet, so head, arms and legs turn on their joints, the legs grow in the hall, and its face is drawn live (it looks, blinks, squeezes its eyes shut when
  the door is hit); (2) the generated basement door really swings open; (3) night light by candle; (4) tape strips that slap on and fly off; (5) a "NIGHT 4,016" counter over "every single night".
- QA: contact sheets and full-size frames looked at; fixed: a ghost hand and a left-behind shadow when the doll moves, blotchy wood where its face was cleaned off, tape that the blend turned into pipes, a green hood, printed
  trees and a second face on the hoodie, outdoor stairs, the thing's hand on the wall before the door opened, the kid's worried look lost in the blend, the sitting doll's broken face. The voice has not been heard by a person.
- Cost: **0 credits.**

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
