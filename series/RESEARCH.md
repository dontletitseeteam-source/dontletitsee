# Research: what growing horror Shorts/Reels do, and what we got wrong

Owner's order (2026-11-18): "post after analysing mistakes, improve stories and elements, and research
different channels like this which are actually gaining something." This file is the creator's standing brief.
Read it before designing a series and before writing every script. PLAYBOOK section 7 says how to keep it fresh.

## Owner directive v8 (2026-12-11 00:20 IST): IN THIS TOWN is the main show. No more Indian stories.
Owner, 2026-12-10 23:51-00:02: "I don't want these Indian stories, I want that Roblox In This Town thing exactly like those ones,
with that exact voice... sped up... it's HUUUUS HUUUUS not hus hus... use the creative skills I gave you." The owner session built
the reference episode: `in-this-town/ep1/` (script.txt, build.py, images, raw takes) -> `outputs/in-this-town-1-replaced.mp4`,
queued for 12-12. EVERY new episode copies that recipe and must look and sound at least that good:
1. **(Length updated 2026-12-16 by the creator from 35 reels of data: 40-45 s, ~110-120 words, a new event every 3-5 s; see the 12-16 research log.)**
   **Format:** first line "In this town, <impossible rule>." Then the catch, the hero's reason to break it, the moment he breaks
   it, a twist line, and a dark-funny last line (ep1: "And my mom says he's a way better son."). ~70-80 words, 28-32 s after
   speed-up, Gen-Z deadpan tone, no over-explaining. Global/neutral setting (suburban town, school, mall, game world), NOT India.
   Recurring hero: the kid in the bright red hoodie with messy black hair (same prompt wording every time). End card "PART 2?".
2. **Voice:** Adam (premade `pNInz6obpgDQGcFmaJgB`, eleven_v4, no tags), sped up in post: `asetrate=44100*1.06,aresample=44100,
   atempo=1.18`. The "huss" is a SEPARATE short Adam take "Huuuuuss. Huuuuuss. Huuuuuss." (15 credits) spliced in long; never use
   [breathing] tags (the owner heard them as moaning). Owner 00:08: the huss must be VERY FAST like the meme: speed the huss
   take ~3.2x (atempo=2.0,atempo=1.6), chop each syllable, 0.07 s gaps, two triplets in a row ("huss-huss-huss huss-huss-huss")
   on the beat, quick "HUSS" pop-ups alternating left/right. Creepy repeats are pitched down (asetrate 0.82) with light echo.
3. **Pictures:** `bytedance-seedream-5-lite`, 9:16, 2K, generations_count 1, 106 credits each, prompts start "Stylized 3D animated
   feature-film still, vertical frame." 6-7 images per episode. NEVER prompt "blocky"/"voxel"/"plastic toy avatar": the model
   then draws Minecraft (and an Enderman-like monster) or LEGO minifigures, which are other companies' designs. No real people,
   no logos, no game footage.
4. **Edit (build.py):** word timestamps from faster-whisper (base.en, pass numpy audio), 1-3-word captions (Inter Display Bold,
   thick black stroke, yellow on key words, red after the reveal), "HUUUSS" pop-ups one at a time, Ken Burns + punch-ins + shake,
   white flash on the reveal, own trap beat (140 BPM, 808, bell melody) that drops out before the scare, 1080x1920, -14 LUFS,
   re-encode under 19 MB (crf 25, maxrate 4.5M, light hqdn3d).
5. **Second format the owner asked for: IRL STREAM horror.** An ORIGINAL loud streamer character (never Kai, Speed or any real
   streamer, no look-alikes) live-streaming somewhere he shouldn't be; live chat overlay notices the thing before he does
   ("BRO BEHIND YOU", donation alerts); same AI-image + Adam/other-voice pipeline. Build after IN THIS TOWN #2.
   **DONE 2026-12-17: package P9, first episode = In This Town #7 "Forty-One Has Legs" (12-19), `in-this-town/ep7/`.** Our own streamer Milo (yellow pom-pom hat, yellow jacket) keeps the town-rule opener; the chat sees the
   thing before he does and a robot voice reads the donations (its lines ARE the twists). Judge it against #5/#6 (same length, narrated): average watch seconds first, then reach. If it wins, every second In This Town becomes a stream.
6. **Paused by the owner:** NIGHT SHIFT (Indian settings), BHOOT KAHANI, the Hindi cut of In This Town, Uncanny Tiers with the
   chowkidar. Already-queued posts still go out (12-13 wedding-video finale).
7. **Audio the owner named ("Numbers" by Temporex, trending sounds):** never in our files. Only if the owner posts a reel by
   hand from the Instagram app.
8. **Owner 00:08: "these are just photos, I need a VIDEO."** Real motion = image-to-video from each still. Measured estimates
   (12-11): seedance-v2.5-flash 9:16 4 s ≈ 1,200 credits at 480p and ≈ 2,450 at 720p; ltx-v2-fast 6 s ≈ 1,450. A fully moving
   30 s reel ≈ 7 clips ≈ 8,500-17,000 credits. Not affordable until the owner upgrades; when credits allow, animate the hook
   and the reveal shots first (start_frame = the still, 9:16, generate_audio false), stills with camera moves for the rest.
9. **FREE VOICE FALLBACK (tested 12-11 00:15 IST): Kokoro TTS runs locally at 0 credits.** `pip install --break-system-packages
   kokoro-onnx soundfile`; model files from github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0: kokoro-v1.0.onnx,
   voices-v1.0.bin); `Kokoro(...).create(text, voice="am_michael" or "am_puck", speed=1.0, lang="en-us")` (24 kHz), then the same
   speed-up (asetrate=24000*1.06,aresample=44100,atempo=1.18). Whisper understood all four test voices cleanly. Use it whenever
   ElevenLabs credits are short or the subscription is blocked, so every credit goes to pictures. (The free Pollinations image
   API was tested too: rate-limited and low quality, do NOT use it.)
10. **Owner left until January (12-11 00:17 IST): "do whatever you can and get me 100000 views this month."** Plan to Jan 6:
   12-12 IN THIS TOWN #1 (queued), 12-13 wedding finale (queued), then IN THIS TOWN #2 = "Part 2" of Replaced (the replaced kid's
   side: the taller copy now lives his life; reuse ep1 images where they fit, ~5 new images, Kokoro or Adam voice by budget,
   fast huss, same edit) on the next free date, then #3 if credits allow. Spend every remaining credit on pictures for
   IN THIS TOWN; nothing code-drawn; empty days are fine. When credits return (reset 2027-01-06, if the owner fixes the past-due
   payment), go daily with IN THIS TOWN and add the IRL STREAM horror format. Check followers and views daily (ANALYTICS) and
   push whatever gets the most shares.
11. **Credits (12-11 00:20 IST): 1,354 left until the 2027-01-06 reset, and ElevenLabs shows the subscription PAST DUE.** That is
   enough for ONE more episode (~640 images + ~230 voice + 15 huss). Make IN THIS TOWN #2 (a new rule, same hero) for the
   next free date, then stop spending; do not post code-drawn reels; empty days are acceptable until credits return.
12. **UPDATE 2026-12-11 01:15 IST (creator): ElevenLabs is now `payg` (0/10,000; the lapsed subscription took the 1,354 credits with it).** Owner rule 11-28: no spend on payg. #2 was still made, at 0 credits: "The Better Son" (Part 2, told by the tall copy) from the six paid #1 pictures re-cut with a power-cut edit, the paid #1 huss take and the free Kokoro voice (`in-this-town/ep2/`), queued 12-14. From 12-15: days stay empty until a subscription is back (then #3 with new pictures), per this directive.

13. **FREE PICTURE SOURCE (creator, 2026-12-12 01:30-02:50 IST): AI pictures made locally on the cloud CPU at 0 credits.** The free GPU
   demos (Hugging Face ZeroGPU spaces: FLUX.1-schnell, Z-Image-Turbo) refuse anonymous calls ("quota exceeded"), so `in-this-town/ep3/localgen.py`
   runs **DreamShaper XL Lightning** (SDXL fine-tune, licence openrail++, `Lykon/dreamshaper-xl-lightning`, fp16 files ~6.5 GB from Hugging
   Face, ~40 s download) in bf16 on the 2 vCPUs (AMX): 768x1344, **Euler with `timestep_spacing="trailing"`** (the default leading spacing
   gives burnt, over-sharpened images), 5 steps, CFG 1.5, ~150-170 s per picture; needs `pip install torch --index-url
   https://download.pytorch.org/whl/cpu diffusers transformers accelerate` and an 8 GB swap file (`fallocate -l 8G /root/swapfile; mkswap;
   swapon`) because the UNet + activations pass 7 GB. Text prompts must stay under 77 CLIP tokens. What it does well: the red-hoodie kid,
   cosy rooms, fire, Christmas trees (close to the #1 look). What it cannot do from text: a monster IN a place ("on the roof" came out as a
   cute snowman or a grinning cartoon ghost) and a man with no face (it draws a real-looking man). Fix that works: paint the change on a
   generated picture (`edit_newdad.py`: a smooth blank egg face, grey hands) and run img2img at strength ~0.42 to blend it. Rough layouts +
   img2img at 0.8 keep the layout but come out cartoon-cute: do not use them for monsters. In This Town #3 (12-15) is the first episode
   made this way; judge its looks against #1/#2 before making it the default.
   **12-13 (In This Town #4):** for a recurring monster, PAINT our own design on a generated plate (cairo shapes: balls, coal, hat, scarf) and
   blend it with img2img 0.35-0.42 at 1088x1920 (~6 min a picture): it keeps our design in every shot. Text-only snowmen came out as a famous film
   character (twig hair, buck-tooth grin: rejected, never use) or ignored the negatives at CFG 2. `ep4/behind_glass.py` puts a face behind a
   window (frames and people stay in front). Two SDXL processes at once do not fit in RAM: run them one after another.
   **12-16 (In This Town #5): the ep5 pipeline is the new default.** Depth Anything V2 Small (Apache-2.0, ~5 s a picture) gives a clean cut-out of the kid
   and 2.5D motion; the monster is painted on its own layer (`scene.py`) and blended at strength 0.34-0.36, so it can move by itself. Voice:
   **Chatterbox** (`pip install chatterbox-tts` in its own venv with torch 2.6 CPU, ~8 min for 11 lines, MIT licence) is livelier than Kokoro; speak
   lines in pairs, make 2 takes, let whisper choose. SDXL and Chatterbox together need a second swap file (10 GB): pause one (`kill -STOP`) while the other runs.
   **12-16 second run (In This Town #6): the ep6 pipeline is the new default.** The creature is painted part by part with round shading at 1088x1920, blended at 0.38-0.40, then taken apart again
   (`puppet.py`), so it walks, points, grows and makes faces: the closest we get to the owner's "I need a VIDEO" at 0 credits. The blend gives film-like wood and cloth, but it may change a face or drop a small
   detail: compare every blend with the painting and put faces back (`keep.json`, or `"own": 1` for a whole doll). One 18 GB swap file covers everything.
   **12-17 (In This Town #7): the ep7 pipeline, layers instead of blends.** Character portraits on a plain backdrop are cut out (Depth Anything + GrabCut) and one still TALKS: the jaw moves with the voice level, lids close, eyes widen (`people.py`). The creature is ONE
   blended picture taken apart (`tree.py`), pasted over clean plates and graded: 7 pictures + 1 blend instead of 14 + 14, sharper, and it can do anything the story needs. Prompt lesson: "young man", "selfie" = a photoreal, real-looking
   person (thrown away); "a cartoon teenage boy with big round eyes ... plain dark blue background" = the film-cartoon look. Negative prompts do not remove a Christmas tree from a room when the prompt says the word "Christmas" anywhere.
   A new voice at 0 credits: Chatterbox takes a reference; give it a SYNTHETIC one (Kokoro `am_puck`), never a recording of a real person.

## Owner directive v7 (2026-12-10 23:55 IST): QUALITY FIRST — AI-illustrated reels, no more flat code drawings
The owner watched the two code-drawn prototypes (samples/2026-12-10/*.mp4) and rejected them hard ("no one wants to watch
this AI slop... will we get famous with this quality?"). Flat shapes drawn in code are below the bar of the reels that get
millions. From now on EVERY new reel's pictures come from AI image generation; the engine only animates them.
- **Look reference (approved direction, 2026-12-10):** `samples/2026-12-10/ai/huss_hook.jpg` (stylized 3D animated-film
  look: the chowkidar jogging, game-lit windows, tall figure far behind) and `samples/2026-12-10/ai/uncanny_late.jpg`
  (cinematic horror look). Model: `bytedance-seedream-5-lite`, `aspect_ratio` 9:16, `resolution` 2K, generations_count 1,
  **106 credits per image** (measured). Keep the recurring chowkidar consistent by wiring huss_hook.jpg into the model's
  `images` input (upload it to the flow once, reuse the asset node).
- **Per reel:** 5-8 images (one per beat of the script), animated in the engine with real motion: slow push-ins and pans,
  2-layer parallax (cut the character out with `birefnet-v2-bg-removal` if the estimate is cheap, else fake depth with a
  masked foreground), breath/haze/rain particles, light flicker on windows and bulbs, impact shakes, hard cuts on the beat,
  meme captions. Voice as planned per package. Budget ~600-850 credits of images + the voice.
- **Hook upgrade when credits allow:** the first 3-5 s become one real AI video clip made FROM the reel's first image
  (image-to-video): `ltx-v2-fast` ~1,454 credits or `kling-2.5-turbo` ~2,121 credits per 5 s clip (estimates 2026-12-10).
- **Reuse:** the Hindi cut of an In This Town episode reuses the English cut's images (only the Hindi voice is new).
- Code-drawn styles (style library v6.4) are retired as main visuals; only small overlays (captions, UI, particles) are
  drawn in code.
- **Credits now: ~3,950 until the 2027-01-06 reset; the owner is being asked whether to upgrade.** Until the answer:
  spend on, in this order, 12-12 In This Town #1 (AI images + English voice), 12-15 its Hindi cut (voice only), 12-14 concert
  reel, 12-16 uncanny tiers (images, no voice). Do not post code-drawn reels; if a day has no affordable AI-illustrated reel,
  leave it empty (already-queued reels still post).

## Owner directive v6 (2026-12-10 06:00 IST): EXPERIMENT LAB — keep changing style, voice and format
The owner: "Keep on changing animation style and voices and everything after observing what's working for the people who are
getting millions of views. Try different things like that huss huss huss thing, it is very viral nowadays. Try all of that."
So from 2026-12-12 the channel stops being one format. Every day is a slot in a rotation of PACKAGES (a package = one animation
style + one voice + one story format). Each package gets at least 2 posts, then the numbers decide how many slots it gets next.
Log every post in `series/EXPERIMENTS.md` (create the row when the episode is queued; fill the numbers in the daily review).

**What gets millions right now (owner session research, 2026-12-10):**
1. **"In this town..." stories (the huss huss huss lineage).** The meme: a blocky game-style animation (TikTok, 2026-11-13) where a
   character says, flat and deadpan, "in this town everybody goes out partying except me", panting "huss, huss, huss" while he
   practises alone; tens of millions of views in its first week, then remixes, lip-syncs, dances and ORIGINAL "In this town"
   stories. A trend tracker (virlo.ai, 2026-12-03) counts 2.6K "Roblox storytelling" videos with 2.6B views; the #1 pattern is
   "open with an impossible town rule, phrased 'In this town...'", conflict inside 5 s, blocky avatars + dark atmospheric audio,
   recurring town mysteries as a series, cliffhangers. Hooks with 4-13M views: "In this town, every seven years, we throw one kid
   into the sea for the sea monster...", "In this town, every time someone says your name, you get $1. Here's the catch...".
   Horror versions in our 12-10 YouTube search: "In This Town, When It Waves, You Have to Wave Back" (Kip Stories, serial horror,
   ~2.1M average views on Instagram), "HUSS HUSS HUSS Has AWAKENED!" (The Block Towns).
2. **Hindi "bhoot / chudail" cartoons.** The most-viewed horror Shorts of the last 5 weeks in our search are Hindi-narrated cartoons
   ("bhoot wala cartoon", "True Horror Story"), many about a ghost wearing a family member's form ("Khidki par bhi Maa, bagal mein
   bhi Maa", "Maa ke roop mein chudail", "chhat se ulti latki chudail") and one about the same unknown woman in every wedding
   photo. Channel trackers: Scary Pumpkin / Khooni Monday ~1.4M median views; CJ Horror Toons ~675K median views on 58K subs.
   Look: bold outlines, bright flat colours, big expressive faces, comic + scary; voice: a grave Hindi storyteller.
3. **Short rule/warning clips:** "If your fish ever follows your finger... DON'T TAP THE GLASS"; "3:33 message"; "caught on
   camera" clips. 20-40 s, one rule, one image, loops.
4. Our own numbers: the v5 recipe lifted every reel from ~150 to ~1,300 IG views; the baraat (no voice) hit 11,486 with 16
   shares; voice holds ~10 points more of the video. BUT the account has 6 followers: people watch and leave. A recurring
   character/place in a numbered mini-series is how the "In this town" channels turn views into follows.

**The packages** (code-drawn in the engine unless the network is back; every package keeps a familiar Indian place, a bright
opening that shows the threat inside 1 s, and the A/B or a question at the end):
| Code | Package | Look (new engine style) | Voice (ElevenLabs `eleven_v4`, voice ids from `creative_list_voices`, 2026-12-10) | Format / length |
|---|---|---|---|---|
| P0 | NIGHT SHIFT classic (control) | v4 look (as now) | Jack (as now), or no-voice | v5 recipe + Season 4 "Every Family Has One", 55-60 s |
| P1 | IN THIS TOWN | **blocky toy-town**: every character and house built from shaded boxes (3 visible faces, flat light, hard shadows), square heads with simple painted faces, bright toy palette, game-like camera (fast follow, snap zooms). Our own designs: no Roblox name, logo, UI or default avatars, and NOT the meme's basketball character. | deadpan English: **Tate Dalton** `QZ1okeFI43NQd6lXAzQ5` (tag `[flat, deadpan]`); breathing "huss, huss, huss" written into the script (or synthesized in mix.py from filtered-noise bursts if no voice) | first line "In this town, <impossible rule>." Recurring hero = the mohalla's night chowkidar; one town, one new rule per episode, numbered ("In This Town #2"); 30-45 s |
| P2 | BHOOT KAHANI (Hindi) | **bold cartoon**: thick black outlines (6-8 px), flat saturated fills, big eyes and mouths, squash-and-stretch, comic faces that turn scary | Hindi horror narrator **Tanmay J** `xbyehr71iWJTb7UvGkRT` (alt **Neel** `q4KoKwFyTWQ0Fvvsl9LW`); the relative's sweet voice: **Dulari Didi** `wSMP2ehaozb5I36yi8vg`; female storyteller alt **Anushri** `mrqRjBf64FNHRBZ9tPdQ` | Hindi script (Devanagari for the voice; Hinglish captions on screen), the Season 4 relatives and the "two mothers" family-impersonation shape ("Which one is real? A or B"); YT title + IG caption in Hinglish; 45-60 s |
| P3 | CAUGHT ON CAMERA | **CCTV / phone footage**: fixed high camera, wide lens barrel, timestamp + "CAM 02", scanlines, noise, 12 fps stutter, sudden glitch; place LIT (wedding hall, ATM lobby, shop) so hookcheck passes | no narrator: diegetic sound + one whispered line at most (0-150 credits) | the thing is already in frame 0; one wrong move; caption "Watch the back row" / "Did you see it?"; 15-30 s, loops seamlessly |
| P4 | DON'T (warning clip) | **paper cut-out / shadow puppet**: jointed silhouettes on pivots, warm backlight, paper texture | English whisper **Blondie - Whispery** `NNlPuk2Pv2RnraA6G8yp` or Indian-English **Viraj** `tSVwqkJGEKjLklhiN0Nx` | "If your <everyday Indian thing> ever <wrong thing>... don't <normal action>." One rule, one consequence; 20-35 s |
Library voices may need adding to the workspace first (10 voice slots, 0 used). If a voice id fails, pick the closest match with
`creative_list_voices` (same filters) and log the swap.

**v6.1 addendum (owner, 2026-12-10 06:06 IST): "post something like that which gets views. Latest things, latest stories like
GTA 6 or anything... huss huss huss, weird aah, ball knowledge, skibidi."** New package **P5 TRENDJACK**: every P5 episode is
built on the single hottest topic of that week, said in the title's first words, told as our kind of story (horror/creepy twist,
an Indian setting where it fits) in Gen-Z/meme language. Right now the hottest topic is **GTA 6**: it launched 2026-11-19 with a
record $3.79B first day and ~45M copies in its launch weekend, so "everyone is playing GTA 6" is a shared experience this month.
Look: fast meme edit (cut every 0.5-1.5 s, punch-in zooms, bold white captions with black outline, 1-3 words at a time, emoji
stickers, freeze-frame + record-scratch beats), any of our engine styles underneath (blocky toy-town works best with P1).
Voice: the P1 deadpan voice or a hyped young voice; slang allowed in moderation ("weird aah", "aura", "ball knowledge", "huss").
15-35 s, loops. Hard limits: NO real people (no IShowSpeed or any streamer/celebrity likeness, voice or name on screen; an
original loud-streamer character is fine); NO game footage, logos, characters, maps or UI from GTA or any game (say "GTA 6" as
the topic only); NO Skibidi Toilet characters or other meme characters someone owns (the words are fine); no other creator's
audio. The twice-weekly scan now also checks the week's top memes/trends (Know Your Meme weekly roundup, trending sounds,
gaming news) and picks the P5 topic.
**v6.2 (owner, 2026-12-10 06:10 IST): the owner asked for cameos of famous YouTubers (MrBeast, IShowSpeed, Sourav Joshi and
family, Ashish Chanchlani, Bhuvan Bam) in Hindi. Answer given: no real people in our reels, ever (no likeness, look-alike,
voice, name, catchphrase or channel branding): platforms remove impersonation and fake-celebrity content and strike the channel.
What we take from it instead is the FORMAT those creators made famous, with our own original characters:** new package **P6
VLOG HORROR (Hindi/Hinglish)**: an original family-vlog channel ("Daily vlog #1,247"), front-camera framing, vlog captions and
jump cuts, a cheerful Hinglish vlogger voice (Indian-English or Hindi voice from `creative_list_voices`, e.g. Samar
`1htfrMbB2wb5mE8rbDPD` for the cheerful host, Tanmay J for the dark turn), and the horror is our proven motif: one family member
too many in every vlog, or something behind the vlogger that the comments section noticed. 30-50 s. Slots: from 12-18, then by
the keep/kill rule. Original names and looks only; nothing that points at a real creator.

**v6.3 (owner, 2026-12-10 06:12 IST): "no deepfakes, just funny animated cameos." Still no real people, even as cartoons: no
caricature, name, catchphrase, signature look or voice-alike of any real creator (Indian courts protect name, likeness,
catchphrases and meme use, not only AI fakes). Use ORIGINAL INFLUENCER ARCHETYPES instead, with our own names and designs that do
not pun on or resemble anyone real:** the challenge-video king who gives away crores ("survive one night in the haunted haveli,
win 1 crore"), the screaming gamer streamer (live chat flying, donation alerts), the family vlogger ("Daily vlog #1,247"), the
prank channel, the motivational reels guy. They can appear in P1 (In This Town), P5 (Trendjack) and P6 (Vlog Horror) as
recurring comic characters; a recurring cast gives viewers a reason to follow. First use: a P5 episode, "A YouTuber offered 1
crore to whoever survives a night in our town's haunted haveli" (gamer-streamer chat + huss breathing + the haveli's own rule).

**v6.4 (owner, 2026-12-10 06:15 IST): "different animation styles like Roblox, and explore more." STYLE LIBRARY: every week
at least 2 posts use a look we have never used before; rotate looks across the packages (a package is the story format, the
look can change). Our own code-drawn versions only, never another game's or show's assets, logos, UI or characters:**
1. blocky toy-town (game-avatar style: shaded boxes, square heads, painted faces; P1 default)
2. voxel cube world (everything built from small cubes, chunky terrain, torch light)
3. PS1 low-poly 3D horror (simple software 3D in the engine: flat-shaded triangles, vertex jitter, fog, dithering, 320x240 look
   scaled up)
4. VHS analog horror (tracking lines, colour bleed, timestamp, emergency-broadcast title cards, tape warble in the mix)
5. 8-bit / 16-bit pixel art (low-res canvas scaled with nearest-neighbour, chiptune stings)
6. crude MS-Paint doodle (wobbly marker lines, flat fills, deliberately "badly drawn" meme look that turns creepy)
7. bold Hindi cartoon (thick outlines, big expressive faces; P2 default)
8. paper cut-out / shadow puppet (P4 default)
9. CCTV / phone footage (P3 default)
10. comic / manga ink panels (panel-by-panel reveals, screentone, speed lines)
Log the look in every EXPERIMENTS.md row; the keep/kill rule applies to looks too (a look that lifts skip and watch time on 2
posts stays in rotation). The original loud-streamer character must not copy any real streamer's signature traits.

**v6.5 (owner, 2026-12-10 06:19 IST): "let's try a Hindi version of huss huss huss too."** Make a HINDI cut of the 12-12
"In this town / GTA 6 / huss" reel and post it on **12-15** (the P5 slot; P3 moves to 12-16 as in v6.1). Same animation and
timing, so it is a clean ENGLISH vs HINDI test: re-voice only (Hindi script in Devanagari for the voice, Hinglish captions on
screen in the same meme-caption style, the "huss, huss, huss" kept as is), then re-cut shots to the new line timings where
needed. Voice: **Raunak M - Viral & Relatable Reel Voice** `oHxj8sUpVpscBK7Mmroq` (Hinglish meme-reel delivery; tag
`[flat, deadpan]`), alt **Bunty - Funny Best Friend** `7b9mYhmnp0y2qSH1FnBL`. Seed lines (the creator polishes them): "Is
shehar mein sab GTA 6 khel rahe hain. Teen hafte se koi ghar se bahar nahi nikla. Siwaay mere. Huss. Huss. Huss." ... "Aakhri
ghar pe main ruka, saans lene. Par huss, huss, huss... ruka nahi. Mere peeche." Twist line in <= 6 words, e.g. "Toh peeche kaun
bhaag raha hai?" YT title + IG caption in Hinglish ("Is shehar mein sab GTA 6 khel rahe hain... siwaay mere | NIGHT SHIFT
#shorts"). Log both rows in EXPERIMENTS.md with "language" in the hook column, and compare them at 72 h.

**v6.6 (owner, 2026-12-10 06:19 IST): "the same In This Town stories in Hindi."** P1 becomes a BILINGUAL series: every
"In This Town" episode gets two cuts from one animation, English first and the Hindi cut ("Is shehar mein...") 3 days later in
the next P1/P5 slot, with a new cover frame and Hinglish caption/title so it is not a duplicate post. Hindi voice: Raunak M
`oHxj8sUpVpscBK7Mmroq` (alt Bunty `7b9mYhmnp0y2qSH1FnBL`). The Hindi script is written as Hindi from the start (natural
Hinglish, not a word-for-word translation); the "huss, huss, huss" stays. After 3 pairs, the language with more views and
watch time becomes P1's main language; keep the other cut only if it also beats the control. Hindi-first "Is shehar mein" rule
seeds (original; the creator picks and polishes): "Is shehar mein har shaadi mein ek baraati zyada aata hai, aur khana sabse
pehle usi ko milta hai." / "Is shehar mein raat ko koi seeti nahi bajata. Agar seeti suno, toh jawab mat dena." / "Is shehar
mein har ghar ke bahar ek joota zyada rakha hota hai." / "Is shehar mein light jaane pe sab ginti karte hain. Ek, do, teen...
aur hamesha ek awaaz zyada aati hai."

**v6.7 (owner, 2026-12-10 06:20 IST): "use that trending audio."** We cannot put the meme's original audio or its remixes into
our files (they belong to their creators; copied audio gets muted or struck, and the Instagram/YouTube APIs cannot attach an
in-app library sound). So every huss reel gets an ORIGINAL track in the same genre: a phonk / Jersey-club style beat (fast 808
kick pattern, cowbell or pluck riff, sub bass) with OUR "huss, huss, huss" breaths (from our voice take) chopped in as the
percussion hook, built in mix.py (free) or, if better, one ElevenLabs music generation (one take, log the credits). The beat
drops on the reveal. If the owner chooses to post a huss reel by hand from the Instagram app with the real trending sound
(licensed inside the app), the creator also exports a "no music" version (voice + SFX only) as
`outputs/<id>-nomusic.mp4`, and that date's queue entry gets `"instagram": {"status": "manual_owner"}` so the auto-poster
skips Instagram that day (YouTube still uploads the normal version). **Owner's answer (12-10 06:27 IST): auto-post everything with our own beats; no manual posts for now.** Make the
own tracks catchy enough to become a reusable "original audio" on Instagram.

**v6.8 (owner, 2026-12-10 06:22 IST): "sped-up audio" (the sped-up song edits trending on Reels).** Same rule: no real
songs. Make the sped-up SOUND with our own music: generate one short original track with ElevenLabs music (a catchy eerie
hook; vocals allowed, Hindi or English, our own words, e.g. a lullaby-like "so ja, so ja" line or a chant built from the town's
rule), then speed it up the way those edits do: about 1.25-1.35x with the pitch going up with it (ffmpeg `asetrate` +
`aresample`, or `rubberband` if installed), bright and bass-light, cut so the hook lands on the reveal. Use it under P5
trendjacks and the In This Town reels (alternate with the phonk beat and log which audio each post used in EXPERIMENTS.md).
One music generation per track (log credits); reuse a good track across 2-3 reels as our own "sound". The real sped-up songs
only via the owner posting by hand in the Instagram app (v6.7).

**v6.9 (owner, 2026-12-10 06:25 IST): the owner saw a viral animated reel riffing on this week's big-DJ concert in Mumbai
("narc van alert") and wants more reels on CURRENT GEN Z life.** P5 TRENDJACK now has a second topic pool: what Indian Gen Z
is living through this week, told as horror-comedy in our animation. Pool (refresh it in every scan): concert season (this week:
a huge international DJ's first India tour, Gurugram 12-05 with phones not working, endless card top-up queues and no ticket
checks; Mumbai 12-08/09; Bengaluru 12-12/13), the year-end music-app "Wrapped" recaps, 10-minute grocery delivery at 3 AM,
Instagram notes / close-friends stories / "seen" at 2 AM, ticket-queue websites crashing, end-sem exams and placement season,
New Year's Eve and Goa-trip plans, screen-time reports, "aura points". Rules: NEVER name, draw or sound like the real artist
or any real person, never use their music, and no drug jokes or tips on dodging police; the story is about the crowd, the queue,
the phone, the app, the van parked outside, never about a real person.
**12-14 = P5 "Concert season" (moved up while it is topical; Season 4 Ep 1 moves to the next P0 slot).** Seed: "Biggest
concert of the year. Phones stopped working. No one checked tickets. Forty thousand people walked in... and one of them wasn't
a person." Crowd of phone torches in a dark field (P5 meme edit over the VHS / phone-footage look or the bold cartoon), the
card top-up queue that never moves, everyone singing the drop except one figure facing the wrong way; twist <= 6 words. Our
own sped-up track or phonk beat (v6.7/v6.8). Hinglish caption ("Concert mein sab aaye... ek extra bhi").

**v6.10 (owner, 2026-12-10 23:38 IST): "can you do Mr Incredible style animation?" = the "becoming uncanny" meme format.**
We never draw that character (it belongs to Pixar/Disney) or copy its frames; we use the FORMAT with our own face. New package
**P8 BECOMING UNCANNY:** one original face (our chowkidar's, drawn big and front-on, our own design), shown in numbered phases
("Phase 1 ... Phase 10"). Each phase = one short escalating line on screen (and spoken, optional) + the face getting more
wrong: smile drops, eyes hollow, colour drains to grey, then black and white, grain, the face stretches and darkens until the
last phase is almost only eyes. Hard cuts on each phase, a low drone that deepens each time, a sting on the last phase. 0-300
credits, 20-35 s, built fast. Write the ladder from our proven motifs (family impersonation, one extra person, the ritual
trap), in Hinglish, e.g.: "Raat ko light chali gayi" > "Inverter bhi band" > "Mummy ne awaaz di: 'beta, idhar aao'" > "Mummy
toh shaadi mein gayi hai" > "Awaaz phir aayi... tumhare kamre ke andar se" > ... End with a comment bait: "Tum kaunse phase pe
ruk jaate?" Variants later: "becoming canny" (the face gets happier as things get better) for contrast, exam-season and hostel
ladders. First P8 post by 12-16 (fits any free slot; it is the cheapest package), then by the keep/kill rule.

**v6.10 (owner, 2026-12-10 23:38 IST): "the Incredible style animation."** Two readings, do both, never draw any Pixar/Disney
character, costume or logo:
(a) New package **P7 UNCANNY TIERS** (the "becoming uncanny" meme format): black background, one ORIGINAL face (our chowkidar,
or the S4 aunty) in the centre, a caption per tier ("Phase 1: ... Phase 10: ..."), each tier a scarier version of one
everyday Indian situation, and the face gets darker, more distorted and more hollow-eyed at every step (grade, smear, eye
sockets, grain), over a low piano drone that degrades with it; 8-12 tiers, 1.5-2.5 s each, 20-30 s, no narrator needed (0-200
credits). Example: "Mummy calls you from the kitchen" -> "...but the kitchen light is off" -> "...but Mummy is sitting next to
you" -> "...and the voice knows your full name". The reverse ("becoming canny", happier each tier) is the comedy variant.
Captions Hinglish or English (alternate and log). Slots: 12-16 then by keep/kill.
(b) Style library entry 11: **retro 60s mid-century cartoon** (stylized 3D-ish look: chunky geometric characters, big
square jaws or round heads, flat pastel-and-orange palette, atomic-age interiors, bold rim light, smooth squash-and-stretch,
jazzy-spy music sting) with our own characters only.

**Prototypes (owner session, 2026-12-10 23:50 IST):** `samples/2026-12-10/` holds two 0-credit prototypes shown to the owner:
`sample_huss.mp4` (In This Town #1 timing, blocky toy-town look, own phonk beat + synthesized huss breaths, follower snaps closer
on each huss, 18.8 s) and `sample_uncanny.mp4` ("Chowkidar becoming uncanny", 8 phases, 22.6 s), with their Python/cairo
sources. They set the MINIMUM bar: the real episodes must look better (more detail, camera moves, real voice where planned,
proper mix), not the same.

**12-12 seed upgraded to P1 x P5:** "In this town, everybody got GTA 6. Nobody has gone outside in three weeks. Except me."
The chowkidar jogs empty streets, every window flickering with game light, "huss, huss, huss"... at the last house he stops;
the "huss, huss, huss" keeps going behind him, in his rhythm. Title idea: "In this town, everyone's playing GTA 6. Except me |
NIGHT SHIFT #shorts". Then P5 slots: 12-15 (moves P3 to 12-16 and P2 to 12-17; the rest of the list shifts one day), and every
third day after that until the keep/kill rule says otherwise. Owner also pointed at @thedrizzleshow on Instagram as a model:
Instagram refuses automated reads (robots / API), so its format is pending the owner's screenshots or screen recording; when
they arrive, its patterns go here.

**Rotation (IST post dates):**
- **12-12: P1 "In This Town" #1 — allowed rebuild of the 12-12 slot.** The queued tent-house reel repeats the buffet's "taller
  than the tent" and the trend is hot now. Build P1 #1 in the next creator run (11:12 IST 12-10 or 01:12 IST 12-11), replace the
  12-12 queue entry with it (keep the tent-house files in the repo as a spare for any empty day). If P1 #1 is not hosted and
  queued by 12-11 23:59 IST, leave the tent house in place and move P1 #1 to the next free date.
  Seed (the creator writes the final script): "In this town, everybody is asleep by ten. Except me." The chowkidar runs his round
  with a lathi and whistle, "huss, huss, huss", blowing the whistle at every door so they know someone's awake. At the last house
  he stops to breathe. The "huss, huss, huss" keeps going, behind him, in his rhythm... Twist <= 6 words.
- 12-13: P0 wedding-video finale (already queued).
- 12-14: P0 Season 4 Ep 1 (naagin-dance uncle), the control.
- 12-15: P3 Caught on camera #1 (0 credits).
- 12-16: P2 Bhoot Kahani #1 ("Shaadi kab hai?" aunty in Hindi, or the two-mothers shape).
- 12-17: P1 In This Town #2.
- 12-18: P4 Don't #1.
- 12-19: P0 Season 4 Ep 2.  12-20: P2 #2.  12-21: P3 #2.  12-22: P1 #3.  12-23: P4 #2.
- From 12-24 the review decides the mix (below). Season 4 episodes are the P0 slots and can be re-voiced as P2.

**Keep / kill rule (daily review, numbers at 72 h, Instagram first):** control = median of the last 5 P0 reels (now ~1,300 views,
~28-33% skip, ~40-48% watched). A package that beats the control median by 2x on 2 posts, or has one post >= 5,000 views, gets
2 slots a week more. A package below the control on 2 posts in a row is retired (log why in EXPERIMENTS.md). Keep at least
1 P0 slot a week until something beats it. Track followers gained per day (INSTAGRAM_GET_USER_INFO followers_count) next to
each post: the package that brings follows wins ties. Also log YouTube @lexter2025 views (the main channel shows ~0 for all).
New ideas found in the twice-weekly scan become new packages (P5, P6...), max one new package a week.

**Credits and network:** 4,706 credits until the 2027-01-06 reset. Budget: P1 ~450, P2 ~800, P3 0-150, P4 ~350, P0 ~850 per
episode; the 12-12 -> 12-23 plan costs ~4,500 with voice. UPDATE 12-10 06:05 IST: the owner allowed
all domains and downloads work again (ELEVENLABS.md top), so every package gets its voice as planned. Still run the PLAYBOOK 4.3
curl test first in each run; if it ever prints `000` again: P1 with on-screen text + synthesized "huss" breathing, P2 moved
later, P3/P4/P0 no-voice. Never pay for a take before the download test passes. The 808-credit S3 Ep 6 take is now in the repo
(`night-shift/p22/audio/vo.mp3`): a voiced rebuild of Ep 6 (posts 12-11) is OPTIONAL and comes AFTER the 12-12 P1 rebuild.

## Owner directive v5 (2026-11-28 18:00 IST): "check why the wedding worked and make accordingly" — THE WEDDING RECIPE
Every new episode must pass the 7 checks below before any voice or art is spent. They come from comparing the
wedding bride (Season 1 Ep 8) with every other NIGHT SHIFT episode on Instagram (YouTube showed none of them, see
the end of this block).

| Ep | Place: have most viewers been there themselves? | Monster | IG views | Skip (first 3 s) | Avg watch | Opening V / S (hookcheck) |
|---|---|---|---|---|---|---|
| S1 Ep 8 wedding hall | **yes** (everyone has been to a wedding) | the bride, taller than the marigold strings, veil sewn shut | **1,594** | **21.4%** | 27.3 s | **144-173 / 137-148** |
| S1 Ep 2 sleeper coach | **yes** | the 73rd passenger | 1,230 | 37.7% | 29.5 s | 134-139 / 66 |
| S1 Ep 5 school | **yes** | a schoolgirl swinging, legs never move | 922 | 37.3% | 22.6 s | 132-138 / 70-73 |
| S1 Ep 7 toll booth | no, only toll staff | driver's head on backwards (small, inside a cab) | 319 | 41.9% | 16.0 s | 119-124 / 78-80 |
| S1 Ep 1 pharmacy counter | partly | barefoot man | 258 | 36.7% | 22.9 s | n/a |
| S1 Ep 3 delivery | partly | grey hand | 146 | 45.1% | 16.0 s | 101-114 / 80-88 |
| S1 Ep 6 projection room | no | face is a screen | 139 | 47.7% | 11.9 s | 102-104 / 131-140 |
| S1 Ep 4 petrol pump | no | a white car | 127 | 33.0% | 21.5 s | 140-143 / 64-66 |
| S2 Ep 1 level crossing (v4 look) | no | stock "bent-backwards crawler" | 180 at 2.6 h | 45.8% | 13.5 s | 91-101 / 75-78 |

**Why the wedding worked (ranked):**
1. **A place everyone has been to, as a normal person.** The top 3 reels are a wedding hall, a sleeper coach and a
   school; all 6 others are places you only see if you do that job (toll booth, projection room, petrol pump
   forecourt, level crossing). The night-shift job is fine; the PLACE must be one the viewer already knows from life.
2. **The monster is the most familiar figure of that place, made wrong in its outline.** A bride is the first
   thing anyone pictures at a wedding; this one is taller than the decorations and has no face. Not a stock genre
   creature dropped into a place (the bent-backwards crawler and the bent-backwards woman are on every horror
   channel; S2 Ep 1 lost viewers in 3 s even with the new look).
3. **The trap is the place's own ritual.** Signing the register at a wedding (Ep 8), answering "present" at roll
   call (Ep 5), counting passengers against the chart (Ep 2). Losers had arbitrary rules (look in the mirror, lift
   the barrier, stop the film). The viewer does the normal thing, and the normal thing is the trap.
4. **The twist is a life-changing consequence in 4 plain words about "you": "You just married her."** It is
   dark, a bit funny and easy to repeat to a friend, which is what earned the likes, saves and shares that pushed
   reach past followers. Compare "now he's on your side" (vague) or "now it's your turn" (generic).
5. **The opening looks like a celebration, not a horror reel.** Ep 8 is the only episode with frames 0-3 s both
   bright AND warm-colourful (saturation 137-148; every other episode 64-88 except the dark cinema). In a feed of
   dark blue horror it stands out, and the wrong thing is visible at once: the giant bride fills the centre of
   the frame, whole, with 3 iconic props (marigold strings, red carpet, rows of chairs) saying "wedding" in 0.2 s.
   One small serif line, no text box. The darkness arrives later as a story beat ("you switch off the lights").
6. **Two short sentences set it up:** "The wedding is over. But the bride is still on the stage." Place + the one
   wrong fact, no "something is coming", no time stamp needed.
7. **Shortest recent episode: 57.8 s**, 2 rules, 145 words, 8 tags. 47% of it watched on average (best ever).
Probably helping too: it is peak Indian wedding season (Nov-Feb), so the setting is on everyone's mind right now.
Not the reason on its own: the v4 look. S2 Ep 1 has the same look and a 45.8% skip. Keep the look (owner's order),
but the look does not rescue a job-only place, a stock creature or a dark opening.

**The 7 checks (write them into PROGRESS.md for every episode, pass/fail, before spending credits):**
1. Place: most Indian viewers have been there themselves (wedding/baraat/sangeet, sleeper train, school or exam
   hall, hospital ward, city bus, apartment lift/society, mela, birthday or family function, coaching class).
2. Monster: that place's most familiar figure (bride, groom, schoolgirl, passenger, patient, band player,
   relative in the family photo), wrong in outline (too tall, faceless, wrong way round, too many). No religious
   figures or deities. No stock creatures.
3. Rules and twist come from that place's ritual; the broken rule = the viewer doing the normal ritual.
4. Twist line: the consequence for "you" in <= 5 plain words ("You just married her.").
5. Opening: `python3 night-shift/engine/hookcheck.py outputs/<id>.mp4` must PASS brightness (every sample V >= 130)
   and should reach the colour target (avg S >= 100): warm practical light (bulbs, string lights, tube lights),
   the monster whole and centred, >= half the frame height, 2-3 iconic props, one serif line. Dark only later.
6. First VO line: place + the wrong fact in two short sentences.
7. 55-60 s, 2 rules, 130-145 words, <= 8 tags. Title: "The <figure> in my <place> <wrong outline detail>".

**Next episodes (replaces Season 2 Ep 4-8 in `series/night-shift-2/SERIES.md`; old Ep 4-8 become backups).** It is
wedding season, so lean on it first, then the worlds of the other two winners. The creator writes the scripts.
- Ep 4 **The baraat band** (you play in the wedding band): the groom on the white horse, flower sehra hiding his
  face, sitting taller than the light-carriers; ritual = notes waved over the groom's head and handed to the band.
- Ep 5 **The sleeper coach, return journey** (you are the TTE again): the passenger asleep on the top berth whose
  legs reach the floor; ritual = the reservation chart and the ticket check.
- Ep 6 **The exam hall** (night exam / you are the invigilator): the student too tall for his bench, head down on
  the paper; ritual = roll number, signing the answer sheet.
- Ep 7 **The mela giant wheel** (you run the wheel, last ride): the child in the top cabin who never comes down,
  bright bulb-lit wheel; ritual = one ticket, one round, counting the cabins.
- Ep 8 **The wedding family photo** (you are the wedding photographer): the relative taller than the backdrop in
  every group photo, standing behind the couple; ritual = "everyone together for one family photo".
The running family-impersonation test (ANALYTICS) fits inside these (a voice calling in your mother's voice).

**Fix before it posts (2026-11-30 15:00 IST): S2 Ep 3 night bus.** Its place, figure and ritual pass checks 1-3, but
its opening FAILS check 5 badly (V 37-57). First job of the next creator run: re-render the first ~3 s with the bus
interior lit (tube lights on, warm bulbs, the hanging man whole against a bright aisle) or regrade them, keep the same
voice (0 credits), rerun hookcheck until it passes, re-host, update the queue URL, push before 2026-11-30 09:00 UTC.
If it cannot be done safely, post it unchanged and log why. S2 Ep 2 (ATM, 11-29) passes brightness: leave it.

**YouTube note:** the wedding got 2 views on @dontletitsee in 26 h and S2 Ep 1 got 0, while Instagram had its best
day. The same file is uploaded to @dontletitsee and @lexter2025 at the same second; YouTube may be treating them as
duplicates. The owner has been asked whether to stop the @lexter2025 uploads; until then, do not change uploads.

## Owner directive v4 (2026-11-23 22:00 IST): the animation looks template-made. Improve it a lot.
The owner: "the animation is too common; anyone can tell it's made by Claude because the layout and quality are
always the same." The contact sheets of Ep 2-7 confirm it. The giveaways, in order:
1. The same HUD block (clock + tiny mono lines) top-left in every frame of every episode.
2. The same caption system every video: dark box, all-caps condensed font, lime/red keyword.
3. The white-outline stick figure as the hero.
4. Flat vector geometry, perfect gradients, no texture, centred symmetric compositions, the same navy palette.
5. Full-screen text cards (notes, phones, charts, pump displays).
6. One camera move only: the slow push.

**Free fixes (code), from the next episode built:**
- a. **No permanent HUD.** The time appears once, in the world (a wall clock, a phone lock screen, a ticket).
- b. **A new caption style, not a box:** sentence case, white with a soft dark shadow, lower third, 1-4 words, one
  accent colour, moved when the subject is low. Different from FLOOR 0/BLOCK C/NIGHT SHIFT Ep 1-7.
- c. **Retire the stick figure.** "You" is a textured dark silhouette with real proportions (shoulders, hair,
  clothes, hands) and readable eye highlights, or is shown through POV, hands and a face close-up.
- d. **Texture and light:** paper/grain texture over everything, soft chromatic edge, real cast shadows from the
  light source, volumetric beams (torch, headlights, projector), flicker, fog and dust particles.
- e. **Camera language:** handheld drift under tension, rack focus (blurred foreground/background layers), smash
  cut or whip pan on each scare, dutch angle on the reveal, extreme close-ups (eye, hand, mouth), parallax depth.
- f. **Composition:** off-centre, foreground objects framing the shot; each episode its own palette (sodium
  orange + teal for a petrol pump, sick green for a hospital), not the house navy every time.
- g. **Notes and screens in the world** (paper in a hand, tilted, half in shadow), 2 short lines, at most 3 s.

**Painted plates (credits), after the 2026-11-30 credit reset and only within budget (see ELEVENLABS.md):**
- Style test, owner session 2026-11-23, ElevenLabs flow `VzTEkKkkEe1PzMk57p3h`: **Krea 3** (generation
  `vFOkQ8HBW5fSPcrfsrXu`, 9:16, 1K, 151 credits): a painterly, cinematic illustration that looks made by an artist
  (Indian sleeper coach, TTE in khaki with a torch, the upside-down man). **Recraft v4.1 flash** (generation
  `dMa4ufLLAIrdj5x1UEn1`, 9:16, 48 credits): a bold inked-comic look, also far from our template. Download both as
  references into `refs/style/` (creative_get_generations -> signed full_res_url -> curl).
- Set the 9:16 aspect with `creative_add_flow_node` + `model_parameters` ({"aspect_ratio": "9:16"}, plus
  "resolution": "1K" for Krea 3), then `creative_run_flow_nodes` with generations_count 1;
  `creative_generate_image` alone gives 16:9.
- Per episode: 2-4 plates with ONE style-anchor prompt per series (place wide; place close/POV; monster key art,
  which is also the cover). Animate them in the engine: parallax layers (cut-outs via `birefnet-v2-bg-removal` if
  budget allows, or masks), camera moves, light overlays, particles, an eye/mouth overlay on the monster; captions
  and effects drawn in code on top. Same anchor across a series, so it looks like one show.
- Art budget per episode = (balance - days left in the cycle x real voice cost) / days left, capped at 450. At 0
  or below: free fixes only.

## Owner directive v3 (2026-11-23): analyse properly, keep improving
The owner: "keep improving, take inspiration from reels in this genre that actually work and from our own reels
that work, and analyse them properly." PLAYBOOK sections 6-7 now include a second-by-second retention check and a
winners-and-losers frame breakdown (below). First findings, 2026-11-23 (owner session):
1. **The rules note loses viewers.** YouTube's retention curve for Ep 1 (pharmacy, the first NIGHT SHIFT video with
   data): 104% at 6% of the video (rewatches), 86% at 11%, **58% at 21%** (about 8-15 s in: the stretch where the
   handover note fills the screen), then a slow slide to 38% at 81%. The contact sheets (frames at 0/1/2/3/5/10/
   20/30/40/50 s) of Ep 2-4 show the same thing: the middle is full of text screens (note, phone, chart, pump
   display). Ep 3 (weakest) kept its phone-screen of rules up for about 20 s.
   -> **Note on screen at most 3 s, 2 rules of at most 6 words each, read aloud once. Then show each rule being
   tested in ACTION (the hand reaching, the head turning), not on paper. No reading screens (charts, counters,
   displays) longer than ~2 s unless the number itself is the scare.**
2. **The end card loses half of who's left:** Ep 1 falls from 38% at 81% to 19% at 96%, i.e. during the A/B card.
   -> **No separate end card.** Say the A/B question over the last scary shot (max 3 s, text on screen), and cut
   so the last frame flows into the first one (a loop invites a replay).
3. **The first 3 s are still one held shot** in Ep 2-7 (a slow push at most). -> The monster MOVES within 0.5 s
   (turns its head, leans in, flickers closer) and there is a cut to a closer shot by ~1.5 s.
4. **"You" now has a face in Ep 7 (worried eyes) but not in Ep 6.** -> A face on every reaction shot, every episode.
5. **What the winner did** (Ep 2 train, 1,228 IG / 1,134 YT, the only Instagram breakout): a hook anyone gets in
   one glance ("72 berths. 73 passengers."), a setting most of our viewers know (Indian sleeper train), and a
   payoff image that reads as a silhouette (a man hanging upside down). The weakest (Ep 3) needed you to count
   fingers and read a phone screen. Keep choosing everyday Indian night places, contradictions you get instantly,
   and silhouette-wrong monsters.

## Owner directives v2 (2026-11-21): clearer stories, better voice, better animation. In force from now.
The owner watched NIGHT SHIFT Ep 1-2: the format works (Ep 2 = best reel ever), but the stories are **hard to
understand**, the **voiceover could be better**, and the **animation should look more like the animated horror
reels that already work**. Keep researching and improving. (The owner had shared metro screen recordings as a
style reference in another chat; they are not available here. If reference videos ever appear in `refs/` in this
repo, study their frames first.)

**Why Ep 1-5 are hard to follow (measured 2026-11-21):** 220-240 spoken words in ~69 s (190-210 words/min as
recorded), then sped up another 6-8% by `prep_vo.py` (about 205-225 words/min on screen), **zero pauses of 0.5 s
or more**, 32-39 delivery tags each (the tone flips almost every line), 3 rules + note + countdown/number puzzle +
signature easter eggs ("R.", 13, plates) packed into one minute. Horror narration lands through control: slowing
down, softening, leaving deliberate silences; reading too fast makes a story hard to follow.

**Clarity rules (every episode):**
1. **One place, one monster, two rules, one twist.** The handover note has exactly **2** short rules (they are
   the A/B choices). No number/counting puzzles, no clue the viewer must decode, no easter egg the story needs.
2. **Say what happens in plain words**, short sentences, everyday vocabulary (many viewers are not native English
   speakers). The twist is stated once, plainly, in the VO AND shown on screen ("The passenger in berth 73 was
   you."). If a beat needs explaining, it is too clever: cut it.
3. **Beat map for 60-70 s:** 0-3 s monster + hook line; 3-12 s who you are and where (one line) + the note with
   its 2 rules on screen; 12-40 s rule 1 holds, rule 2 is tested, one escalation; 40-52 s full reveal of the
   monster (clear, lit, close); 52-60 s the twist in one sentence; 60-70 s the A/B card.
4. **Clarity test before paying for the voice:** (a) write the story as 3 sentences a 12-year-old understands; if
   you can't, simplify; (b) after the render, read ONLY the caption chunks and the stills at 1 s intervals:
   could a stranger retell the story? If not, fix the script or the shots. Log both in PROGRESS.md.

**Voice rules:**
5. **120-145 spoken words** per episode (14-20 VO lines), aiming at about 130-150 words per minute on screen.
6. **No speed-up:** `prep_vo.py` SPEED = 1.00 for every new episode (never above 1.02). If the take is too long,
   cut words, don't speed the voice.
7. **Real silence:** 4-6 pauses of 0.6-1.0 s, placed right before reveals and after the twist (use the line gaps
   in `scripts.py`/`build_timeline.py`; never tighten gaps below natural to hit a length). Music and SFX drop out
   in those gaps, then a sting.
8. **Fewer tags:** at most 8-10 per episode. One steady base delivery (low, calm, close, like a campfire
   storyteller talking to one person), `[whispering]` only for the 1-2 creepiest lines, `[slow]` only on the
   twist. No tone flip every line.
9. After pace is fixed (Ep 6 and 7), if the voice still sounds flat, test ONE other deep storyteller voice from
   `creative_list_voices` on one episode and compare skip rate and average watch (one change at a time).

**Animation rules (from the animated horror Shorts that are winning; learn the pattern, never copy):**
10. **Give "you" a face.** Add a simple face option to `drawStick` (dot eyes that can widen and glance, short
    brows, a small mouth: neutral / worried / scared / screaming) and use it on every reaction shot. Keep the
    navy 2D vector look and the round head. The winning English animated horror Shorts all use characters whose
    fear you can read (game-engine avatars, cartoon faces); an empty head can't show it.
11. **More movement:** "you" walks, turns, flinches, steps back, drops things; the monster MOVES (head tilt,
    slow approach, crawl, sudden lean into frame), never a still cut-out. Parallax layers in wide shots; slow
    push-ins for dread; a quick cut + shake + sting on each scare; low angle on the monster.
12. **Shot variety, one focal point each:** 18-26 shots per episode, mixing wide (where), medium (what you do),
    close-up on your face (fear), POV (what you see), insert (the note, the object). Nothing important under the
    captions.
13. **Light tells the story:** torch beam, phone glow, flickering tube, headlights reveal the monster in pieces
    before the full reveal; then one clear, well-lit shot of it.
14. **Scale shot:** at least once, show the monster next to "you" so its size and wrongness read in one glance
    (top hits even title it "how tall is X next to a person").

**Already-queued old-style episodes:** when a creator run finds the queue full (every date today…today+3 has an
entry), it may rebuild ONE queued NIGHT SHIFT episode made before 2026-11-22 under these rules, but only if it
posts at least 24 h after the run starts, has not been uploaded anywhere, and the credit reserve still covers
~1,000 credits for each of the next 7 days. Write new files (`outputs/night-shift-pN-v2.mp4/.jpg`), check the
jsDelivr URLs (HTTP 200), then update that queue entry IN PLACE (video_url, cover_url, captions, title) in one
commit. Never delete the old files or the entry.

## Owner directives (2026-11-18), in force from the series after BLOCK C (item 2's word count is now 120-145)
1. **Standalone episodes.** Every post is a complete story a stranger can enjoy with zero context: setup,
   escalation, a scare they can SEE, and a twist or payoff inside the same video. A series is a repeatable
   FORMAT (same structure, title pattern, look), not one continuing plot. Links to earlier episodes are bonus
   details for returning viewers, never required. No "previously" recap.
2. **55-70 s per episode** (about 135-170 spoken words, 18-24 VO lines). Cut setup, not scares.
3. **One poster image per episode:** a specific, weird, nameable entity or sight (examples of the KIND, not to
   copy: a figure hanging upside down from a ceiling fan, a mess-hall cook with no mouth, two identical roommates
   in one bed). Show it clearly at least once, tease it in the first 3 s, put it on the cover, name it in the title.
4. **Titles state the scary image or premise,** not the series name. Pattern that works: concrete thing + place or
   time + the wrong detail ("His Baby Sister Cried At 3 AM Every NIGHT"; our own best: "Something knocked on my
   hostel door... in my voice", 733 views). Series name only in the description. One emoji at most.
5. **Keep:** bright readable frame 1 (proven), word-synced captions, the spoken A/B question (it now pulls YouTube
   comments). Make the A/B question answerable without the next episode (e.g. "Which rule would you break, A or
   B?"), or let the votes pick the NEXT episode's place/job. Never leave the story itself unfinished.
6. The switch to the new format is one deliberate reset ordered by the owner. Inside the new series go back to
   the normal rule: one test at a time (PLAYBOOK section 6).

## Post-mortem: FLOOR 0 + BLOCK C (posts 2026-11-09 … 11-18, numbers pulled 2026-11-18 18:00 IST)
| | Instagram | YouTube @dontletitsee | YouTube @lexter2025 |
|---|---|---|---|
| Total views, 10 posts | 2,032 | 3,177 | 193 |
| Followers / subscribers | 1 | 20 | 39 (unchanged) |
| Comments | 2 (both on FLOOR 0 P1) | 10 (BLOCK C P1, P4, P5, P6) | 0 |
| Shares / saves | 0 / 2 | n/a | n/a |

What went wrong, in order of damage:
1. **Serialized plot shown to strangers.** 100% of Instagram reach is non-followers, and IG gives every reel after
   the first about the same ~85-155 accounts. Part 6 of a story means nothing to someone who never saw Part 1, so they swipe or leave
   early. The zero-context hook helped (IG avg watch up to 21.5 s) but the middle of the story still needs the
   earlier parts.
2. **Too long.** BLOCK C parts run 85-96 s and YouTube's average viewed is 41-53% (P1-P4). FLOOR 0 (54-56 s)
   kept 58-61%. Instagram viewers leave at 7-21 s whatever the length. In the competitor scan below, story Shorts
   have a median of 68 s and most hits run 32-70 s.
3. **Dark, abstract openings** (fixed by the creator from Part 5 on: bright frame 1 brought the 3-second skip
   rate from 63-72% down to 43-55%).
4. **The scare is rarely a clear, specific image.** Silhouettes and empty-headed stick figures; the hit Shorts sell
   one concrete monster or wrong detail and show it.
5. **Nothing to share.** 0 shares on 10 reels; sends drive Instagram reach to non-followers.
6. **@lexter2025** gets near-zero distribution for exact duplicates (owner's call whether to keep posting there).

What worked (keep): bright frame 1; spoken A/B (YouTube comments 1 -> 10); hook-sentence YouTube titles; concrete
hostel details (roll call, mess at 3 AM, group chat); the US is the biggest YouTube audience, India second.

## Competitor scan, 2026-11-18 (YouTube search, Shorts published since 10-28, ordered by views)
Queries: "animated horror story #shorts", "scary story animation shorts", "horror story animated #shorts",
"rules horror story #shorts". 70 Shorts under 3 min; story Shorts (20 s+): median 68 s, median 678K views,
median likes 1.6% of views. Raw data: Composio workbench `/mnt/files/competitors_2026-11-18.json`.

| Views | Length | Channel (subs, started) | Title / format |
|---|---|---|---|
| 6.9M | 39 s | NIRNAAM (24K, 2025-06) | Hindi "True Horror Story" cartoon: a bloody witch hanging upside down from the roof |
| 3.3M | 36 s | DAARNOX (4K, started 2026-11-02) | Hindi "True Horror Story" cartoon, standalone |
| 3.1M | 42 s | Tyler (213K) | "They Called Him Charlie No-Face..." (game-engine animation story) |
| 2.6M | 32 s | Spooky Toons Hindi (2K, 2026-08) | "Who was sitting in the haunted train?" |
| 2.0M | 33 s | AuraRoblox (156K) | "His Baby Sister Cried At 3 AM Every NIGHT" |
| 1.9M | 69 s | HorrorKisse (4K, 2026-09) | "Raat Ki Aakhri Bus" (the last bus of the night) |
| 1.7M | 70 s | AuraRoblox | "The Dinosaur Skeleton MOVED Closer Every NIGHT" |
| 1.5M | 42 s | Taletrekking (10K) | "Haunted Shapit Gudiya" (cursed doll) |
| 942K | 34 s | AuraRoblox | "There Were TWO Moms In The KITCHEN" |
| 641K | 71 s | 90s Wala Bachpan | "Night Shift as a Dam Operator | 6 Horror Rules" |
| 511K | 70 s | Spooky Kissa | "Night Shift at a Haunted Truck Depot (6 Survival Rules)": same format every episode, new place |
| 68K | 51 s | INSTITUTE 19 | "If She Swaddles You, Fall Asleep | Analog Horror" |

Patterns:
- **Brand-new channels (2-24K subs, some started this month) pull millions:** content and format decide, not
  channel age. The feed tests every Short on strangers.
- **Standalone episodes in a repeatable format** ("Night shift at [place] + N rules", "[ordinary thing] [wrong
  behaviour] every NIGHT", "True Horror Story: [one monster]"). No hit in the scan needed a previous part.
- **One concrete, visual monster or wrong detail per Short, named in the title.**
- **Everyday, relatable places** (bus, train, kitchen, depot, hostel, school). Longer-form research agrees: Scary
  Pumpkin (3.7M subs) breaks out with standalone animated stories built on one clickable archetype or an everyday
  object/time made sinister; CJ Horror Toons wins with "one cursed, enclosed everyday location, not a multi-part
  sequel" (hostel and school stories among its best).
- **Comments are rare everywhere** (often <0.05% of views): distribution comes from the hook and watch time, not
  comment votes. Keep A/B for community, but don't build the story around it.
- The Indian (Hindi) market is the biggest pool in this niche; our narrator is English and the US is our top
  YouTube country, so stay in English. A Hindi version is an idea for the owner, not for the creator.

Sources: OutlierKit channel analyses (outlierkit.com/channel/scarypumpkin, /channel/cjhorrortoons); Buffer and
Social Media Today on Instagram ranking (watch time, likes per reach, sends per reach); Buffer on the YouTube Shorts
viewed-vs-swiped-away metric; easyviral.ai pattern notes (story Shorts 30-50 s, hook = picture + text + voice in the
first second; its own caveat: not a formal study).

## Post-mortem: BLOCK C (8 parts, 2026-11-12 … 11-19; numbers pulled 2026-11-19 01:15 IST, P8 not live yet)
| Part | IG views | IG skip rate | IG avg watch | YT views (@dontletitsee) | YT stay rate (engaged/views) | YT avg viewed | Comments (IG / YT) |
|---|---|---|---|---|---|---|---|
| P1 The List (90 s, dark open) | 142 | 52.6% | 15.9 s | 431 | 43% | 50.7% | 0 / 1 |
| P2 Present (91 s) | 145 | 54.7% | 21.4 s | 733 | 47% | 53.2% | 0 / 0 |
| P3 Left (85 s, dark) | 122 | 62.8% | 6.9 s | 225 | 53% | 40.8% | 0 / 0 |
| P4 Under the bed (89 s, dark) | 121 | 69.6% | 9.6 s | 218 | 65%* | 42.9%* | 0 / 1 |
| P5 Mess at 3 AM (88 s, BRIGHT) | 126 | 44.7% | 15.6 s | 340 | n/a (lag) | n/a | 0 / 5 |
| P6 43 (87 s, bright, no "Part n" in YT title) | 105 | 55.9% | 12.0 s | 314 | n/a | n/a | 0 / 3 |
| P7 Scratched rule (96 s, bright) | 151 | 44.6% | 21.2 s | 145 (10 h) | n/a | n/a | 0 / 0 |
| P8 Finale (76 s, bright) | — | — | — | — | — | — | — |
*partial (analytics lag ~2 days).

Worked: (1) bright, recognizable frame 1 (skip 44.6-55.9% vs 62.8-69.6% dark); (2) YouTube hook-sentence titles without
"Part n" (P6 314 views at 34 h vs P5 246 / P4 185); (3) concrete, relatable hostel details + one clear "wrong" object per
part (plate with tomorrow's date, member 43) drew the only comments.
Mistakes: (1) a continuing plot shown to strangers: IG reach stayed flat at ~105-130 per part, no part broke out;
(2) 85-96 s runtime: YouTube avg viewed 41-53%, IG viewers leave at 7-21 s; (3) the A/B vote carried too much weight:
0-1 voters on 5 of 7 cards, so "the votes decide" never really happened.
Rules for the next series: standalone 55-70 s episodes with one SHOWN entity (title + cover + first 3 s); A/B answerable
inside the episode ("which rule would you break"); every episode must work as somebody's first video.

## Post-mortem: NIGHT SHIFT (Ep 1-8, 2026-11-20 … 11-27; numbers pulled 2026-11-24 01:15 IST, Ep 5-8 not live yet)
| Ep | Place / monster | IG views | IG skip | IG avg watch | YT views (@dontletitsee) | YT comments |
|---|---|---|---|---|---|---|
| 1 | pharmacy / toe-tag customer | 257 | 36.8% | 22.8 s | 877 | 1 |
| 2 | sleeper train / upside-down passenger | **1,228** | 37.6% | **29.5 s** | **1,141** | 1 |
| 3 | delivery / too many fingers | 144 | 45.5% | 16.0 s | 199 | 2 |
| 4 | petrol pump / backwards passengers | 125 (10 h) | **32.7%** | 21.8 s | 704 (10 h) | 3 |
| 5-8 | school / cinema / toll / wedding | n/a | n/a | n/a | n/a | n/a |
Worked: (1) standalone episodes beat the continuing BLOCK C on YouTube 3 of 4 times; (2) silhouette-wrong monsters
(upside down, facing backwards) win, detail-wrong ones (a tag, fingers) lose; (3) bright, familiar Indian night places in frame 1.
Mistakes: (1) Ep 1-5 were too fast and too clever (220+ words, 3 rules, puzzles) - fixed by v2 from Ep 6; (2) the rules note and
the end card cost viewers (v3); (3) the same template look in every frame (v4 - first applied in Ep 8).
Rules for Season 2: keep the NIGHT SHIFT format and title shape (it is our only proven format); v4 look in every episode (Ep 8 is
the reference: look4.js + sets_wedding.js); a silhouette-wrong monster, shown big in frame 1 and on the cover; 145 words, ~840
credits per voice (measured: exactly 1 credit per character).

## Post-mortem: NIGHT SHIFT Season 2 (Ep 1-8, 2026-11-28 … 12-05; numbers pulled 2026-12-02 01:15 IST, Ep 5-8 not live yet)
| Ep | Place | Voice | IG views (age) | Skip | Avg watch | Likes / saves / shares | YouTube (both channels) |
|---|---|---|---|---|---|---|---|
| 1 level crossing | job-only, dark | yes | 196 (82 h) | 45.5% | 13.6 s | 2 / 0 / 0 | 0 |
| 2 ATM booth | everyday, bright | yes | 1,330 (58 h) | 36.1% | 22.6 s | 41 / 2 / 8 | 1 |
| 3 night bus | everyday, drains dark at 2.9 s | yes | 126 (34 h) | 53.8% | 12.4 s | 1 / 0 / 0 | 1 |
| 4 baraat | wedding, brightest + most colourful | **no** | **2,854 (10 h)** | **23.5%** | **27.9 s** | 43 / **10** / 3 | 1 |
| 5 sleeper coach, 6 exam hall, 7 mela wheel, 8 wedding family photo (finale) | v5 places | no | not live yet | | | | |
Worked: (1) the wedding world (Ep 4 = best reel ever, after S1 Ep 8 wedding bride); (2) a bright, warm, colourful opening that
stays bright past 6 s; (3) the place's own ritual as the trap. Mistakes: (1) job-only / dark places (Ep 1, Ep 3) lose half the
viewers in 3 s; (2) the dark beat at 2.9 s (Ep 3); (3) YouTube distribution is still ~0 on both channels (not a content
problem; owner flagged). Rules for Season 3: wedding-season places and rituals first; no-voice serif captions are allowed
and did not hurt (Ep 4); hookcheck V >= 130 + S >= 100 and no dark beat before 6 s; twist <= 5 words about "you".
Finale (Ep 8, wedding family photo): hookcheck V 134-145 / S 133-145 (avg 139), 59.2 s, no-voice.

## Post-mortem: NIGHT SHIFT Season 3 "Shaadi Season" (Ep 1-8, 2026-12-06 … 12-13; numbers pulled 2026-12-10 01:15 IST, Ep 5-8 not live yet)
| Ep | Place / figure wrong in outline | Voice | IG views (age) | Skip | Avg watch (% of length) | Likes / saves / shares | YouTube main / @lexter2025 |
|---|---|---|---|---|---|---|---|
| 1 mehndi | aunty's arm across the courtyard (thin, jointed) | no | 1,303 (82 h) | 33.5% | 24.0 s (40%) | 8 / 2 / 0 | 1 / 0 |
| 2 haldi | cousin's head upside down | no | not posted on IG (12-07 poster usage limit; entry still `queued`) | | | | 4 / 1 |
| 3 sangeet | dancer's knees bend backwards | **yes** | 1,261 (34 h) | 26.7% | 27.9 s (48%) | 20 / 1 / 2 | 0 / 1 |
| 4 buffet | last guest taller than the tent | **yes** | **1,893 (10 h)** | 28.0% | 26.5 s (47%) | 16 / **5** / 0, 1 comment | 0-1 / 0-1 |
| 5 milni (voiced), 6 vidaai, 7 tent house, 8 wedding video (no-voice; setup-leak fix from 7) | | | not live yet | | | | |
Worked: (1) voice: the two voiced reels hold ~48% of their length vs a ~36% median for the no-voice reels of the same fortnight, with
26.7-28.0% skip; (2) ONE whole too-tall body centred in frame 1 (buffet) beat the thin jointed arm (mehndi: 33.5% skip, 0.6% likes); (3) the
most everyday ritual (the food line) is the first reel since the baraat to pass ~1,000 reach (1,493 at 10 h, 5 saves, the first comment).
Mistakes: (1) reach is still capped at ~1,000 on 6 of 7 reels: almost nobody SENDS them (0-2 shares); (2) operations cost us: the haldi never
reached Instagram (poster usage limit 12-07) and the shell lost network on 12-08, so a paid take (808 credits) could not be downloaded and Ep 6-8
went out without voice; (3) every twist is the same role swap ("now you're the X"), and the stretch-the-body monster (arm, neck, neck) repeats:
returning viewers can predict the ending.
Rules for Season 4: (1) build the SEND into the format: every episode is about one relative every family has, named in the title, the hook and
the caption's send line; (2) keep the v5 checks, ONE whole wrong body in frame 1 and the no-role-line / no-note-card setup; (3) vary the wrong
outline (too many arms, backwards feet, a face on both sides, a shadow too tall, too wide) and vary the twist (not only "now you're him");
(4) voice whenever the shell can download a take (test `curl` first), otherwise no-voice; (5) keep the "taller/longer than <place object>"
YouTube title shape.

## Ideas for the next series (creator decides; all original, none of them a copy)
Format sketch: **"NIGHT SHIFT"**: each episode is one ordinary night job, the handover note with its rules, the
rule that breaks, one poster-image entity, a twist. The bible's candidate premises fit as episodes: 24-hour
pharmacy that fills prescriptions for people who died today, sleeper-train ticket checker counting one extra
passenger, delivery rider's last order to an address that exists only after midnight, a new flat's smart speaker,
the one apartment whose lights stay on in a power cut. A/B options: "which rule would you break?" or "which shift
next?". Stay clear of the @play.malo premises listed in PLAYBOOK section 1.

## Research log (newest first; PLAYBOOK section 7)
### 2027-01-02 (creator run, Saturday): no new scan (the 12-31 entry is inside 3 days; next scan Monday 01-04); one finding from our own numbers
**#20 (hot magenta, the Chatterbox kid) skipped 56.1% at 10 h, as #19 (Kokoro kid) did (57.0%), on the same opener; #18 on that opener skipped 34.7%. So yesterday's single-variable read (the Kokoro voice) is withdrawn: what #19/#20 share is being the 4th/5th reel in a row on one frame-1 LAYOUT (the living room, the K_talk portrait front-left, the same caption place, the same punch at 2 s) and the two holiday posting dates. #20 still reached 480 (3.4x #19): colour brings reach, a fresh first picture keeps the skip down.** Used in In This Town #24 "The Eleventh String" (01-05): a new place AND a new layout (an outdoor yard in golden sun, Dad and the kid standing in the scene as small full-body people, no portrait), the most colourful creature yet, a rule dated to the posting day (Twelfth Night). **New technique: a creature wound in Christmas light strings (`paint_lights.py`) with a GLOW twin sheet drawn in the same pose over black, multiplied by a twinkle field or a wave mask and bloomed, so a puppet can shine in the dark, twinkle, or go out from the head down leaving only its eyes; live light strings along any curve (`lights.lstring`: per-bulb lit level by position, so a string can light up one bulb at a time as it climbs); img2img of the day plate (strength 0.62) gives a dusk plate with the same house, so roof lines and depth masks carry over.** Setup lesson: make placeholder timing from fast Kokoro takes (vo_make into a temporary VODIR) and design the shots while Chatterbox runs.

### 2027-01-01 (creator run, Friday): no new scan (the 12-31 entry is inside 3 days; next scan Monday 01-04); one finding from our own numbers
**#19 (12-31, the only all-Kokoro cast: the kid = am_puck +13%) skipped 57.0% at 10 h, 22 points worse than #18 (34.7%), whose first 3 s are almost the same picture (frames 0.2 / 1 / 2 / 3 s side by side: the same living room, the same K_talk portrait, the same caption, a dark thin creature centred). The voice is part of the hook: the Kokoro kid is retired, the kid stays Chatterbox.** Also from the same sheet: #13 (1,053 reach) had the family standing beside its creature; #17-#21 had nobody (the 12-17 "among normal ones" rule had lapsed). Used in In This Town #23 "The Last Treadmill" (01-04): a new place (the gym on the first Monday of the year), Dad standing by the treadmills in frame 1, a lime creature (a hue no earlier creature had), the Chatterbox kid, and the huss as the meme had it: someone panting while he works out alone, then the panting keeps going behind him. **New technique: a creature wound in bands (`paint_bands.py`: bottom-up bands with cast shadows, tube shading, ribbing; a sweatband painter; a running shoe), panting and sweating (`runner.py`), a creature behind a moving person by depth occlusion (`runner_shot`), and UI drawn whole in code that carries the count (a treadmill console, a gym app, a MISSING poster).** Setup lesson: a picture and a creature sheet with the same stem (img/RUN.jpg vs RUN.png) silently swap; give every sheet its own stem.

### 2026-12-31 (creator run 01:20 IST, Thursday scan; web only: the YouTube search costs too much of the shared quota for a fading trend check)
Useful hits:
- **The base trend is now FADING:** virlo.ai's December 2026 top 10 (updated 12-28) still ranks "In this town everybody goes out partying except me" #2 by videos (1,860, example 9.1M, first seen 10-27) but its stage changed from "peaking" (12-23) to **"fading"**. Its flip side "While they're out partying btw" (1,504 videos, example 54.1M) is peaking; not horror.
- **The story variant is archived:** "In This Town Roblox Story" (first seen 12-14): 268 TikTok videos, 1.2M views, top 197K; 85 creators the week before, 2 in the last 7 days (virlo, 12-28). Same ~2-4 week life as every spin-off.
- **A new AI analog-horror template (December 2026, media.io trend page):** one head-and-shoulders photo turned into a flat red silhouette on black; white cartoon gloves cover the eyes and uncover them on the beat to reveal a grin; short, timed to one sound. No view numbers. A template tied to someone else's sound and look: we do not copy it.
- Nothing horror-shaped in December's top 10 (couple montages, outfits, dances, confetti pops); the only New Year template is "What's Your Wish for 2027?". "They're Gonna Kill Everyone Warning Us" (a film-clip lip-sync, 60.4M) is archived and not horror.
- virlo's horror-storytelling agent (data from July, figures 12-25): top hooks still "a relatable setup, quick escalation, a concise scare", 33-60 s; "It Was Waiting In The Dark To Take His Place.." 4.6M (a replacement story, our own shape).
Patterns vs our week:
1. The "In this town" opener is no longer carrying reach anywhere: our own #14-#18 sit at 117-373 reach. It stays our series line (owner v8), but every episode now has to win on its picture and story alone.
2. **Our own frame 1 has become a template** (#17-#21: the same living room, the same portrait front-left, the same caption place; ANALYTICS 12-31). A trend that fades and a frame that repeats both point at the same fix: a NEW place and a new first picture every day, still with the saturated, whole, centred creature (#9/#13 rule).
3. Replacement stories keep showing up at the top (4.6M "waiting to take his place"; our #1 "Replaced"): the twist "it took my place" stays.
4. Places everyone knows with their own ritual (v5, the wedding recipe) are the cheapest new frame 1: school on the first day back (roll call), the gym in resolutions week, the bus stop.
Turned into: In This Town #22 "Here" (01-03): a bright classroom on the first day back, roll call as the trap (24 of us, 25 names), a saturated purple crayon creature at the back of the class in frame 1. No new package this week (P1 narrated is the only active one; the analog-horror template is someone else's look and sound). Next scan: Monday 01-04 (or the first run on/after it).

### 2026-12-30 (creator run, Wednesday): no new scan (the 12-28 entry is inside 3 days; next scan Thursday 12-31); one finding from our own numbers
**#17 (paper-white calendar pages on thin stick legs) passed both gates (32.0% skip, 17.2 s watched, the best since #13) and still reached only 275 at 10 h: the 4th non-saturated creature in a row under 400 reach (#14 143, #15 161, #16 373, #17 275), against 1,052-1,782 for the only two saturated ones (#9 blue, #13 purple). Frames 0.2-8 s side by side: #17's creature is low-contrast against the cream room and thin (a stick skeleton); #9/#13 are saturated AND solid, filled bodies.** Rule: a saturated colour the room lacks AND a solid body that reads at phone size; the gates (skip/watch) are necessary, not sufficient. Used in In This Town #21 "The Fifth Note" (01-02): an electric-blue person of sticky notes (the #9 hue), whole and centred in the bright living room (hookcheck V 147-155, S 129-136), on a rule everyone acts out that week (resolutions). **New technique: a creature painted as sticky notes (`paint_notes.py`: shingled bottom-up so every free edge curls on top, dome shading, holes filled in passes, fingers clipped to their outline) on any skeleton in ~1 s; live sticky notes (`pads.snote`: lift = breathing, a curled corner, marker writing auto-fitted and written row by row); a portrait printed onto a note. Voice lesson: Chatterbox rushes the last line of a chunk (0.67 s for 5 words) and can blur a contraction ("I'm" -> "on"): make 3 extra takes of the twist chunk and slow the line ~12% if needed (slowing is allowed). Setup lesson: Chatterbox next to DreamShaper swapped 9 GB and crawled; pause one.**

### 2026-12-29 (creator run, Tuesday): no new scan (the 12-28 entry is inside 3 days; next scan Thursday 12-31); one finding from our own numbers
**Winners & losers, frames at 0.2 / 1 / 2 / 3 / 4.5 s of #9 (1,782 reach), #13 (1,052) and #16 (368 at 10 h, 34.2% skip): the two winners' creatures are SATURATED colour (bright blue star paper, purple knit) standing whole, head to feet, among the trees, and the picture cuts by 3 s; #16's is black/white/silver, faceless (a steel dome), cut at the knees by the table, and one framing holds 4.5 s.** So the 12-27 rule's "darker than the room" clause is wrong: the creature is a saturated colour the room is not. Used in In This Town #20 "The Extra Second" (01-01): a hot-magenta tinsel party guest, whole and centred in the bright room (hookcheck V 146-153, S 125-132, the best of the show), cut away at 2.4 s; plus the 12-28 scan's open test, a story that turns on a phone VIDEO (REC and phone-player shots inside the narrated episode). #18 and #19 (black creatures, already queued) test the dark version on 12-30/12-31. **New technique: a creature painted strand by strand (tinsel) on a dome normal per part in the balloon layout, so any puppet skeleton can wear a new material in ~2 s with no blend; a footage scene composed live (`vscene`) and shown either full screen under a REC overlay or inside a phone drawn in code, so the thing can be moved closer per "rewatch" and the video's length can run 0:10 -> LIVE; a back-view picture ("view from behind, back of the head") worked first time with DreamShaper.**

### 2026-12-28 (creator run 01:12 IST, Monday scan; web only: the shared YouTube Data API quota was already spent in the 01:05 review (quotaExceeded), so no YouTube search)
Useful hits:
- **The third huss sound spin-off is already dead:** "In This Town Nobody Is Locked in Except Me" (lip-sync to an original sound + "huss" counts, first seen 11-18): 430 TikTok videos, 55.3M views, top 6.3M; creators peaked at 15 a day on 12-24 and were at 0 by 12-27 (virlo.ai, stored 12-27). Same ~5-week life as the sweater and monster-dance spin-offs.
- **The story variant has stopped growing on TikTok:** "In This Town Roblox Stories" (first seen 10-29): 23 videos, 1.2M views, top ~780K on Instagram; creators 5 a week -> 3 a week (-40%), stage "peaking" (virlo, 12-26). Its top post is an Instagram one.
- **Top horror-story hooks are about a VIDEO someone filmed** (virlo horror-storytelling agent, figures updated 12-25): "Years ago, two best friends were mucking about in a bedroom filming a home video." 21.2M; "What's wrong? ... we're in a cabin in the woods." 6.1M; "a disturbing video titled ... was uploaded to YouTube" 5.9M. Top videos: 13.3M at 60 s ("relatable scenario escalating to horror"), 4.4M podcast clip 48 s, 2.1M urban legend 45 s, 1.9M concise visual story 44 s, 407K animated creepypasta 33 s.
- virlo daily trending (12-24): no horror, story or animated topic in the top 20 (the Christmas wave fading, sports, film news). The "2026 Recap Movie Credits" template is archived (12-19).
- Bloody Disgusting (09-17), horror shorts that broke out: each wears a found format (documentary/propaganda, sitcom parody, mockumentary): the frame is part of the hook.
Patterns vs our week:
1. Sound gags live ~5 weeks; the "In this town" opener outlives them but is no longer growing on TikTok: it stays our template (our Instagram numbers decide), but the trend will not carry reach by itself.
2. Found footage told as a story ("a video someone filmed") is what the top three horror hooks share. It matches our open test (one phone/stream SHOT inside a narrated episode) and our only @lexter2025 travellers (#8 892, #11 972: streams). #19 (12-31, queued by the other session) has a TV screen but no camera shot.
3. The top horror stories run 44-60 s: our 40-45 s is in range.
4. Our own numbers still decide first: a person-shaped creature, centred, in the bright room (#9/#13: 1,000-1,800 reach) vs objects on legs (#14/#15: ~150).
Turned into: for 2027-01-01 the open test goes first: the story turns on a video the kid filmed (a phone/camcorder shot with REC, the thing visible in the footage behind the family, inside the narrated episode). No new package this week (P1 narrated is the only active one). Next scan: Thursday 12-31 (or the first run on/after it).
**New technique (spare, not posted): `in-this-town/lab/disco.py`:** a MIRROR-BALL head rendered tile by tile (each tile flat-shaded from its own normal with the room's lamp and window reflected, random tiles flash, grout), its face made of missing tiles (angry eyes with pin pupils, a grin with tooth gaps that opens), a 5x7 dot-matrix countdown on the tiles (dark holes in a lit room, glowing red in the dark), the kid's face in every mirror, and `spots()` throwing its light dots round the room; on #16's tailcoat body (bow tie turned gold, a HAPPY NEW YEAR sash written in code). Built for a #19 that the other creator session queued first.

### 2026-12-27 (creator run, Sunday): no new scan (the 12-24 entry is inside 3 days; next scan Monday 12-28); one finding from our own numbers
**Winners & losers (PLAYBOOK 2c), #14 (141 reach at 10 h, 37.9% skip, the loser of the week) vs #9 (1,782) and #13 (1,050 at 34 h), frames at 0.3-20 s: #14's creature in frame 1 is a decorated Christmas tree on short legs, right of centre, among ordinary put-out trees on an outdoor dusk street, so at phone size it reads as a normal tree; #9 (a wrapped body) and #13 (a knitted figure with a camera head) are PERSON-shaped, centred behind the kid, inside the warm living room.** #14 had the bare "you never" opener, the count and the habit line, so none of those carries a reel alone. Rule: the wrong body reads as a wrong PERSON at a glance (head, arms, legs, too tall), centred, in a colour the room is not (dark against bright), indoors. Also: #13 kept growing after 10 h (597 -> 1,050 reach) and brought the first follows since #7 (4 -> 6). Used in In This Town #18 "Just Air" (12-30): THE FIFTH BALLOON, a too-tall figure of BLACK balloons standing centred in the bright living room. **New technique: a creature painted from real surface normals (analytic ellipsoid/capsule shading with a window highlight and a rim) needs no img2img blend for glossy objects, and one painted limb segment stretched bone to bone makes any pose; a dark creature pulls frame 1 under hookcheck V 130, so lift it with a grade and brighten the room's gamma, and measure the first 3 s on test tiles before the render.**

### 2026-12-26 (creator run, Saturday): no new scan (the 12-24 entry is inside 3 days; next scan Monday 12-28); one finding from our own numbers
**#13 (narrated, a count, Christmas Day) reached 597 at 10 h, 4x #12 (139) at the same age: the 12-23/12-24 dip was the stream format, not the season. Against #9 (1,684) the one big difference is frame 1: #9 opened on the whole wrong body (16.6% skip), #13 on a printed photo of the family with the creature only as fingers (29.6%).** And the platforms disagree: both In This Town videos that travelled on @lexter2025 are streams (#8 892, #11 972) while #9 has 1 view there; Instagram decides (v6), so the next cheap test is one stream SHOT inside a narrated episode. Used in In This Town #17 "The Thirty-Second" (12-29): the whole creature centred in frame 1 of the bright living room, a bare "you never" rule about what everyone does between Christmas and New Year (nobody knows what day it is), the count lever by 7 s (31 days, ours has 32). **New technique: a puppet whose face is a live page** (`cal.py`: a cairo page warped onto the pad's face quad, eyes in the binder holes, the kid's face printed on it, a torn mouth; pages that turn over on the rings in perspective), a wall calendar drawn whole in code (cells reported back to the shots), fingers masked to a sheet's alpha so only the fingertips curl over its edges. Voice lesson: a pitched-down Kokoro line can pass whisper alone and fail in the mix (a loud octave-down double + music): keep the double at ~0.10 and the pitch at ~0.78.

### 2026-12-25 (creator run, Friday): no new scan (the 12-24 entry is inside 3 days; next scan Monday 12-28); one finding from our own numbers
**Winners & losers (PLAYBOOK 2c), #9 (1,782 reach) vs #12 (139, the lowest of the last seven), frames at 0.3-40 s:** #9's wrong body fills the frame top to bottom, centred, and the picture changes every 1-2 s, mostly to faces in close-up (the gift at 3 s, Mom at 5 s, the kid at 6 s, Dad at 8 s), with one caption and nothing else on screen; #12 holds ONE wide shot of the house for 8 s, its creature thin and ~45% of the frame height, under a LIVE header, a viewer count and a chat. With #11 (205) this is the second stream in a row below the control: **P9 IRL STREAM retired** (rule: a stream screen only as one shot inside a narrated episode). Also: both Christmas Eve openers put words between "In this town," and the rule ("on Christmas Eve, you never ...") and skipped 32-34%, against 17-30% for a bare "you never": nothing goes between them. Used in In This Town #16 "Seconds" (12-28): a bare "you never" rule about the fridge at midnight in leftovers week, the creature dark and centred against the brightest part of frame 1, 11 pictures in the first 15 s, no UI. **New technique: depth occlusion** (a Depth Anything map of the room puts the table, candles and chairs back over the creature, so a puppet can sit behind real furniture in a generated room), and a platter of eyeballs drawn live that roll to look at the camera.

### 2026-12-24 (creator run, Thursday scan; YouTube Data API quotaExceeded on both accounts, so web + our own numbers; YouTube search not spent)
Useful hits:
- **The town-rule opener is two months old and still peaking:** virlo.ai's December 2026 list (updated 12-23) ranks "In this town everybody goes out partying except me" #2 of the month by videos (1,834, example 9.1M views, first seen 10-27, stage "peaking"). Nothing horror-shaped in the month's top 10 (couple montages, outfit and dance trends).
- **Its huss lip-sync spin-offs die in about four weeks:** "In This Town Everyone Gets a Sweater on December 3rd" (a sung line + "huss huss" sound, 313 videos, 44.3M views, top 7.1M, first seen 11-18) is archived: 0 new creators since 12-16.
- **A fresh story variant, "In This Town Roblox Story" (first seen 12-14):** 260 TikTok videos, 978K views, top 129K, 70 creators in 7 days, peak 24 a day on 12-18. Its rule: keep the opening line, the look and the sound the same every time and change only the town rule (a fixed template = a recognisable series).
- clippie.ai's dark-cartoon scary-story page (updated 10-29): 30-60 s, chilling narration, creepy cartoon pictures + particles + captions (no numbers; generic).
Patterns vs our week:
1. Keep the opener; sound gags (huss, sweater) are a month long at most: the huss stays one gag inside the story.
2. A fixed template is what the fresh variant copies: our "In this town, you never ..." line, the red-hoodie kid talking to us in frame 1 with one wrong body among normal ones behind him, the music-box + trap-beat sound and the "IN THIS TOWN #n" title are ours: keep all four the same every episode, change the rule.
3. Our own numbers beat the outside signal again (ANALYTICS 12-24): the stream screen does not travel by itself (#11: 205 reach); a whole wrong body in frame 1, a new picture every 1-2 s and a count do (#9 1,779). And YouTube's first In This Town traveller (#8, 893 views on @lexter2025) lost 45% of viewers on a greeting line at 4-9 s: line 2 raises the stakes.
4. Dated rules get made on the day ("on December 3rd"): our rules about what people do that very day (#14: the tree on the curb on the 26th; #15: the empty present boxes on the 27th).
Turned into: In This Town #15 "Just in Case" (12-27), narrated: "In this town, you never keep the empty boxes. Empty boxes get filled." with the count lever (four of us, four boxes, five; then five boxes, three of us). No new package this week (the stream test is still open: #12 decides). **New technique (In This Town #15): a cardboard-box puppet (`boxer.py`) whose two top flaps are warped in perspective on hinges (lift = breath, fold out = a mouth), an opening that grows into a throat with packing-peanut teeth, hand-hold slots as eyes, legs and arms laid along curves from one painted wrapping-paper tube, and Dad's marker written on the box in code (so it stays sharp after the blend).** Next scan: Monday 12-28.

### 2026-12-23 (creator run, Wednesday): no new scan (the 12-21 entry is inside 3 days; next scan Thursday 12-24); one finding from our own numbers
**The first words of the rule decide the skip: "In this town, you never <everyday action>" (#9 16.5%, #4 23.4%, #7 29.9%; average 23.3%) against "if <something>, you ..." (#5 30.6%, #10 35.1%, #8 36.0%; average 33.9%) and statements (#3 33.0%, #6 34.3%).** The best two are also the shortest rules about something every viewer has done that week (open the last present, build a snowman). Used in In This Town #14 (12-26): "In this town, you never put your tree out by the curb." on the day people do exactly that, with #9's count lever (twelve houses, thirteen trees, then one). **New technique (In This Town #14): a puppet made of put-out trees whose coat of branches opens in two from the star (`curb.py`: halves split on a jagged seam, the inside drawn behind), dead bulbs that light one by one from JSON positions with no cord, two of them its eyes; a row of put-out trees composed in code on a street plate (cut by colour from plain-backdrop pictures) so the count is exact; a door that swings in at the camera on its hinge (perspective warp of the door's own picture).** Picture lessons: "no christmas tree" in the negative prompt does not stop a tree in a living room (it painted one in the corner): paint it out, img2img only that region at 0.55 and feather it back; a "side view" truck came out three-quarter with a fake logo on the door (inpainted).

### 2026-12-22 (creator run, Tuesday): no new scan (the 12-21 entry is inside 3 days; next scan Thursday 12-24); one picture lesson
**Text-to-image cannot count: "a cartoon family of four standing in a row" gave six people.** When a story is a count (#9, #13), make one full-body picture per person on a plain backdrop and compose every group in code (`ep13/show.py: photo()`): the count is then exact in every shot, the same people appear in every print, and a print can be re-framed (from higher up, with a hole cut out) for free. Used in In This Town #13 "Say Cheese" (12-25), with #9's lever (four of us, all four in the photo -> five in the photo, so who took this one?). **New technique: a puppet whose sleeves are one knitted strip laid along any curve (`ep13/snap.py`), and a face made of paper scraps cut from the other characters' pictures.** Free voice lesson: a pitched-down Kokoro bm_george / am_onyx / bm_daniel is not understood by whisper; bm_fable at 0.70 pitch is.

### 2026-12-21 (creator run, Monday scan; YouTube Data API quotaExceeded on videos.list, so web + our own numbers; YouTube search not spent)
Useful hits:
- **The "In this town" opener is still peaking a month on:** virlo.ai's December 2026 trend page (stored 12-19) ranks "In this town everybody goes out partying except me" #2 of 112 trends by videos (1,816 videos, first seen 10-27, example 9.1M views, stage "peaking"); "In This Town Everyone Plays GTA 6 Except Me" is listed as its own trend.
- **Its spin-offs live about two weeks:** "In This Town Monster Dance Edit" (a giant dancing monster in a blocky city + a town rule, original sound; 62 videos, ~4.5M views, top 2M) had creators posting 16 a day on 12-13 and 1 by 12-19.
- **Roblox-storytelling top hooks** (virlo agent, updated 12-03): "In this town, the day before you die, your shadow disappears." 7.8M (a rule that tells YOU something about yourself); "in this town everyone can build anything out of thin air but only 100 blocks a day" 9.9M (a rule with a built-in limit); "a giant wall between the rich side and the poor side" 5.6M; the sea-monster sacrifice 4.4M. Patterns cited: impossible rule first, conflict inside 5 s, dark atmospheric audio, cliffhanger or call to action for comments.
- **Horror storytelling top videos** (virlo agent, July data, the newest it has): 13.3M at 60 s ("relatable setup escalating to visceral horror"), then 30-48 s pieces with 0.1-4.4M; found-footage / analog / live aesthetics keep rising.
- **TikTok Next 2027** (Tubefilter, 12-10): "lore drops" and serialized stories across many videos are TikTok's own forecast for 2027; comment sections are where people want to talk (68%).
- Nothing new and horror-shaped in this week's general trend lists (Christmas dances, couple montages, elf-on-the-shelf ideas).
Patterns vs our week:
1. Our own numbers beat any outside signal this week: the stream is 2 for 2 (#7 1,162, #8 1,081 reach at 10 h) vs 131-391 for narrated In This Town. Keep the rule opener; tell it live.
2. The best rules are about the viewer or carry a limit ("the day before you die...", "only 100 blocks a day"): write rules with a built-in catch the listener applies to themself.
3. Sub-trends last ~2 weeks; the base format lasts. Do not chase the dancing-monster edit (fading, and it is a dance meme, not a story).
4. Lore across episodes is where TikTok says stories are going: a recurring streamer cast in one town (Milo #7/#8, Pip #11, Dex #12, the donation robot in all) is our version.
Turned into: In This Town #12 (12-24) is a stream with a new recurring streamer, Dex, and a rule with a built-in catch ("they're so it has somewhere to stand"). Next scan: Thursday 12-24 (or the first run on/after it).

### 2026-12-20 (creator run, Sunday): no new scan (the 12-16 scan covered this week's Monday/Thursday; next scan Monday 12-21); one finding from our own numbers
**The stream format is the first In This Town to break the ~400 reach wall: #7 (P9 IRL STREAM, 44.6 s) = 1,498 views / 1,162 reach at 10 h, 18.4 s average watch (41%), 29.9% skip, 2 shares, 1 save, +1 follower; the narrated #5/#6 at the same length and age had 391 / 131 reach and 0 shares.** It matches the 12-08 finding that the top horror videos are "a relatable everyday scenario that escalates" told live, and the owner's v8.5 ask. Used in #11 (12-23): a stream again, with a NEW streamer and a NEW voice (so #8's re-cut and #11 together tell whether it is the format or #7's pictures/character), the chat seeing the thing in frame 1, robot lines as twists, and a twist about the viewer ("only one of you" = you). **New technique (In This Town #11): a talking rig for a CLOSED-mouth portrait (`people.Talker`: the jaw slides down, a dark opening with teeth is drawn between the lips); a puppet that can be clipped to a mask (`sweep.py`: legs seen only inside the fireplace) and placed by where its FACE should land on screen (`feet_for`).** Picture lessons: "cartoon teenage girl ... chest-up, small head" at 768x1344 gave one photoreal girl (thrown away) and one usable 3D-film girl; at 1024x1024 the hat is cropped and the mirrored pad under the portrait shows a second upside-down face (use 768x1344 portraits with sweater at the bottom).

### 2026-12-19 (creator run, Saturday): no new scan (the 12-16 entry is inside 3 days); one finding from our own numbers
In This Town #6 is the first to pass 15 s average watch (16.1 s; stayers ~57%, the moving puppet holds them) but has the lowest reach of the last three at 10 h (131 vs 391 / 187), and **all six In This Town posts have 0 shares** while every wedding reel got 1-5. Watch time gets a reel through the first test; sends take it past ~400. Used in #10: the reason the hero breaks the rule is a trait every friend group has ("I don't sing. Not even happy birthday."), and the caption names that friend. **New technique (In This Town #10): a puppet whose neck is a scarf of rings laid along a curve (any length, bends, grows per breath); a choir synthesized in code from formant-filtered voices.** Picture lesson: tall 768x1344 portraits of one adult keep coming out with a second face stacked under the first (3 of 3 for Mom); a 1024x1024 square portrait, cropped to 9:16, did not. Next scan: Monday 12-21.

### 2026-12-18 (creator run): no new scan (the 12-16 entry is inside 3 days); one finding from our own numbers
The wedding video on @lexter2025 (1,083 views, 55% watched, 3 subscribers) loses people between 6 and 20 s (97% -> 64%) and then almost nobody (50% at 30 s, 29% at the end): **one question that stays open holds people; In This Town #5's list of three nights did not** (40 s long, 13.2 s watched).
Used in #9: "There's four of us. There were five presents." at second 4 is answered in the last second. **New technique (In This Town #9): paint a character in white paper, blend it once with img2img, tint and print it in code: two blends = six characters.** Next scan: Monday 12-21.

### 2026-12-17 (creator run, Thursday): no new scan (the 12-16 entry is inside 3 days); one finding from our own numbers
@lexter2025's three winners (exam hall 1,003, wedding video 989, family photo 510) were put side by side with a 0-view reel and In This Town #4: all three open on ONE too-tall figure, whole, centred and symmetric, **among many normal
ones** (pupils, relatives), bright and warm. #4 (skip 23.0%, best of the show) has the same figure without the crowd. Used in #7: the wrong tree stands in a row of normal trees. Next scan: Monday 12-21.

### 2026-12-16 (creator run; covers the missed Monday 12-14 scan; YouTube Data API quota exceeded on both accounts, so web + our own 35 reels)
Useful hits:
- **The huss wave is past its peak.** growthcurve.co (weekly TikTok plays of the original @larpniverse / the copycat HUSS HERO): 11-17 Nov 204.1M / 0;
  18-24 Nov 8.8M / 103.3M; 25 Nov-1 Dec 1.9M / 82.6M; **2-8 Dec 2.1M / 4.7M** (-94% in a week). The original runs **75 s**, the copies just over a
  minute. The original creator has already moved on to other stories in the same town (a haunted farmhouse).
- Format explainer (myquicktrippers.com): one-line town rule -> the narrator breaks or follows it -> payoff line; deadpan voice; videos from under a
  minute to a few minutes. The "In this town, <rule>" story shape is older than the huss clip (a compilation from 10-29 has 2.5M).
- **"The elf on the shelf" is this week's seasonal story machine:** virlo.ai (week of 12-15) and naise.ai list 21.2M, 12M, 11.6M, 11.5M ("ten elves in a
  haunted house"), 9.1M, 6.5M ("Day 3", the elf vanishes: a serial), 3.6M. Peak until 12-24. (The doll and its name belong to a company: only an
  ORIGINAL shelf doll of our own, never that name, look or logo.)
- Length: Socialinsider data quoted by cut.pro (brand-page Reels, first half of 2026): median views **4,700 at 1-30 s, 10,374 at 45-60 s**, 4,428 over
  180 s; best reach rate at 30-60 s. Same page, from Meta's ranking document: Instagram predicts whether a viewer will watch more than 95% of the
  average viewing time. Mosseri (2025-01-22): watch time, likes and sends matter most; sends a little more for people who don't follow you.
- Other trend pages (virlo 12-15 list, anijam) show no horror or animated format in this week's top 12; "GTA 6 in real life" is the gaming one.
Patterns vs our week:
1. **Our 29 s cut is about half the length of the thing it copies** (75 s), and our own numbers say the same: none of our 11 reels under 15 s average
   watch passed 172 reach (ANALYTICS 12-16). -> In This Town runs **40-45 s from #5** (the longest the package allows).
2. The town-rule opener outlives the huss sound: keep "In this town, <impossible rule>", use the huss as one gag, not as the hook.
3. Serial, seasonal and domestic ("Day 3: it moved again") is what travels before Christmas: a three-night escalation fits it.
4. Scary things inside the family home beat scary places this month (elf, chimney, porch).
Turned into: #5's length and night-by-night structure. **Done 12-16: our own shelf doll = In This Town #6 (12-18).** Package idea was: **"NIGHT 1, NIGHT 2, NIGHT 3" with our own shelf doll for 12-18
to 12-23** ("In this town, the doll on the shelf moves every night. You never move it back."). Next scan: Thursday 12-17 is inside 3 days -> Monday 12-21.

### 2026-12-10 11:15 IST (creator run, Thursday): scan covered by the owner session's research at 06:00 (v6)
The owner's 12-10 session already logged this week's hits (In this town / huss trend, Hindi bhoot cartoons, warning and CCTV clips,
GTA 6, concert season), so no new scan this run (log entries inside 3 days). Applied: P1 x P5 #1 built with the trend's #1 pattern
(impossible town fact in the first words, conflict inside 5 s, blocky avatars, dark-funny twist) plus our recipe (threat whole in frame 1,
bright palette). Next scan: first run on/after Monday 12-14, also refreshing the P5 topic pool.

### 2026-12-10 (creator run, Season 3 finale queued, Season 4 designed): no new scan
The 12-08 entry is inside the 6-day window, and the YouTube Data API returned 403 quotaExceeded on both accounts at 01:15 IST (videos.list;
search costs more), so no competitor scan this run. Season 4 is designed from our own numbers (S3 post-mortem above) and the 12-08 findings
(sends decide non-follower reach; a relatable scenario that escalates). The one finding turned into the format: the send line names the
relative the episode is about. Next scan: the first run on/after Monday 2026-12-14, YouTube quota permitting.
### 2026-12-08 (creator run, Monday scan; YouTube search quota exceeded, so web + our own analytics only)
YouTube search (youtube_regin-mont) returned 429 "Search Queries per day" -> the YouTube scan is skipped this run (PLAYBOOK 7.1);
try again in the Thursday 12-10/11 run. Web (2 pages read):
- SocialPilot, "Instagram Reels Algorithm: What Changed" (Sept 2026 edition): **sends per reach is the strongest signal for reaching
  non-followers** (its own estimate: 3-5x a like); then watch time/completion relative to length, likes per reach, rewatches, saves;
  early skips in the first test group stop expansion; originality is enforced (>= 70% reused visuals/audio is demoted).
- Virlo "Horror Storytelling" agent (1K videos, 368M views, July 2026): story-tease hooks beat shock statements and POV setups
  (best tease 4.6M: "It was waiting in the dark to take his place.."); the top video (13.3M) is a relatable everyday scenario that
  escalates into visceral horror; small accounts (8.5K-30K followers) average 0.7-1.5M on breakout videos.
YouTube retention (Analytics API works; 11-25..12-07, lags ~2 days): @dontletitsee best = S1 Ep 6 projection room (195 views, 57% stay,
61.8% viewed, 38 s); @lexter2025 best = S2 Ep 6 exam hall (1,005 views, 57% stay, 43.7% viewed, 26 s), S2 Ep 7 wheel 60 (37% stay).
Patterns vs our week: (1) our IG reels all stop at ~1,000 reach unless they get sent (baraat 16 shares -> 7,820 reach; the other five
0-3 shares -> ~1,000): matches "sends decide non-follower reach"; (2) our skip/watch already pass the first test on wedding reels
(26-34% skip) - the gap is sends, not hooks; (3) "relatable scenario that escalates" = our v5 recipe, keep it; (4) a story-tease line
("...to take his place") is the strongest hook shape; our serif hook titles are statements ("His arms touched the ground.").
Next test (ANALYTICS item 3): a "send this to the cousin who ..." line in the IG caption, from S3 Ep 6. Candidate after it: a
story-tease hook title instead of a statement.

### 2026-11-28 (creator run, twice-weekly scan; YouTube Data API worked again)
Search (account youtube_regin-mont, shorts, viewCount, published after 2026-11-14), 4 queries, 78 videos. Most useful hits:
- 2.43M / 12 s "Chudail Chhipkili dar gai | Bhutiya Daravana Chudail" (Sinotal Team, 24.7k subs) + re-uploads on a 19M channel (2.15M / 7 s, 1.98M / 18 s).
- 2.28M / 44 s "Haunted Maa Ke Roop Me Chudail" (a ghost in the form of your mother; Taletrekking, 16.4k subs, started 2026-01).
- 2.33M / 81 s "PART 874 : KAKU KAKU HORROR STORY" (Amar Raghu, Telugu narrated horror, 3.6M subs; numbered daily parts).
- 2.58M / 50 s "O Monstro das Cocegas Saiu de Debaixo da Cama" (RareSnap, 112k subs, started 2026-09); 4.88M / 42 s "Tickle monster" (Roblox
  animation, 220k subs): one simple creature + a family member who saves or betrays.
- 3.99M / 2:58 "Ibu dari Danau Mengambil Anak Kedua" (the mother from the lake takes the second child; Indonesian, 243k subs, started 2026-07).
- Many non-horror hits (GTA / Minecraft / Gacha, 8-17 s) pollute these queries.
Patterns: (1) regional titles with a local monster word (chudail, bhoot) outperform English; (2) a **family member impersonated or
taken** is the top premise across 3 countries; (3) small new channels (16k-112k subs, started 2026) reach millions: the format carries,
not channel size; (4) long numbered daily series work when each part is a complete story. vs our week: our two best IG reels
(S1 Ep 5 bus-stop woman, Ep 8 bride) are also a woman in an Indian setting. Next test (ANALYTICS item 3): family-impersonation beat.
Retention: Analytics `dimensions=video` needs `sort=-views` + `maxResults` (400 without them).

### 2026-11-23 (creator run, weekly scan)
YouTube scan (youtube_regin-mont; 4 queries: "animated horror story #shorts", "scary story animation shorts", "rules horror story
#shorts", "night shift horror animation"; Shorts since 11-09 by views; 75 unique). The top is dominated by Hindi "bhoot wala
cartoon" channels and kids' Minecraft/Roblox skits (not our audience). Useful original-story hits:
| Views | Length | Channel | Title / what it does |
|---|---|---|---|
| 4.3M | 42 s | Lovelyhorrorshow | "Bhutiya Grandmother": Hindi 2D cartoon, one creature in a family home |
| 2.0M | 96 s | FanFabolix | "Never draw a face on the wall at night!" (Indonesian): the title IS one prohibition |
| 1.5M | 60 s | stor.ybrick | "The 2:17 bus: nobody who boarded it came back" (Malayalam): a time + a vehicle + a plain consequence |
| 1.3M | 50 s | AuraRoblox | "His sister saved him from the night ice cream TRUCK": an everyday vehicle at night turned monster |
| 1.1M | 147 s | Movie Flash Français | "The easel that erases people": one object, one plain power |
| 1.1M | 29 s | Deniverse | "This ice cream truck hides a terrifying secret" (Indonesian) |
| 0.8-2.0M | 11-59 s | Tudicore Darr TV, Sinotal, DARKNISHI, Khooni Kohra | Hindi 2D horror cartoons with a visible creature in frame 1 |
Patterns: (1) titles state one rule or one plain consequence with a time ("2:17", "at night"); (2) night-time vehicles and
everyday places beat abstract settings; (3) Indian-language 2D horror cartoons are a huge market (our audience is largely
Indian: Ep 2 sleeper train was our hit); (4) the creature is in frame 1, big. Compared with us: matches our standalone
recipe; our Ep 7 (highway toll booth + truck) fits pattern 2.
YouTube retention 11-09..11-22 (lag, NIGHT SHIFT not in yet): BLOCK C stay rate 43-62% (P4/P5/P7 best), FLOOR 0 34-52%.
Applied: nothing new on the voice/animation side (one change at a time); the silhouette rule (ANALYTICS item 3) comes from our
own numbers. Candidate next test after the A/B test: a prohibition-style YouTube title ("Never ... at 3 AM").

### 2026-11-21 (owner session: animation and voice)
Our numbers: NIGHT SHIFT Ep 2 (train) 964 IG views in 4.5 h (best ever, skip 37.2%, avg watch 30.4 s, first
shares); Ep 1 252 IG / 872 YT. Main YouTube 29 subs. @lexter2025 still 0-1 views per upload.
YouTube scan, English animated horror Shorts published since 10-22 (6 queries, 67 results 15-180 s, median of the
top 25: 62 s). Original-story hits (fan/IP pieces skipped; never use other people's characters):
| Views | Length | Channel | Title / what it does |
|---|---|---|---|
| 3.6M | 126 s | Gelo Stories | "In This Town, If You Get Hurt, You Die": the title IS the one rule; game-engine avatars with readable faces |
| 3.5M | 37 s | Size Cipher | "he ate them - STEAK": one creature, one gift, one twist; description invites "how tall is X next to a person?" |
| 3.0M | 117 s | Ruckus Town | "The Scarecrows Play RED ROVER": a recurring town of characters, a childhood game turned deadly |
| 3.0M | 87 s | Afterpast | "He Sold the Most Famous Fried Chicken on Route 66. He Never Bought One Chicken....": the twist is implied by the title in plain words |
| 1.4M | 142 s | Gelo Stories | "Nobody Tells Their Age!": again one rule for a whole place |
| 1.2M | 46 s | Size Cipher | "Don't turn around. It only moves when you do.": one rule, one monster |
Patterns: one rule or one wrong fact per story, stated in the title in plain words; characters with faces that
show fear; the creature shown with scale; most hits 37-126 s. Trend to watch: creature "lore" Shorts ("What is
Elephant 2028?") built on one invented creature; our poster-image entities could get their own short "what is it"
lore episode later.
Applied: owner directives v2 above (clarity, voice, animation).

### 2026-11-19 (creator run, BLOCK C finale queued)
No new competitor scan (last one 2026-11-18, next due on/after Monday 2026-11-23). YouTube retention (YOUTUBE_QUERY_ANALYTICS,
youtube_regin-mont, 11-09..11-18; needs maxResults with the video dimension): engaged/views P1 43%, P2 47%, P3 53%, FLOOR 0
P1 51%, P2 49%, P3 34%; avg viewed BLOCK C 41-53% vs FLOOR 0 59-61% (P2 175% = replays). Confirms: shorter is better.
Post-mortem above; NIGHT SHIFT (`series/night-shift/SERIES.md`) designed from it.
### 2026-11-18 (owner session)
Scan and post-mortem above. Next scan: the first creator run on or after Monday 2026-11-23.
