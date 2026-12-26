# IN THIS TOWN (package P1 of the v6 experiment lab; RESEARCH.md v6, v6.1, v6.5-v6.8)

**UPDATE 2026-12-11 (owner v8, top of `series/RESEARCH.md`): the show is now the AI-illustrated global version: red-hoodie kid, the tall copy, Adam sped up (or the free Kokoro fallback), fast chopped huss, `in-this-town/ep1/` = the reference episode, `in-this-town/ep<n>/` = each episode's sources, outputs `outputs/in-this-town-p<n>.mp4`. The blocky-chowkidar notes below describe the retired creator build of #1.**
Episodes: #1 "Replaced" (12-12), #2 "The Better Son" = Part 2, told by the copy (12-14), #3 "Fire Watch" (Christmas: the thing that comes down the chimney replaces Dad; 12-15; first episode with pictures made locally at 0 credits, `in-this-town/ep3/`), #4 "Snow Day" (never build a snowman taller than you; 12-16; our own painted snowman blended by img2img, bright frame 1 after #1 died on a dark one, `in-this-town/ep4/`). #5 "Half" (a snowman that wants half; Part 2 of #4 but standalone; 12-17; first ~40 s episode, first with real layers and depth motion, `in-this-town/ep5/`). #6 "Don't Move It Back" (the shelf doll that was holding the basement door shut; 12-18; first episode with a moving puppet and a live face, `in-this-town/ep6/`). #7 "Forty-One Has Legs" (a live stream from a Christmas tree lot; 12-19; first P9 IRL STREAM episode, a talking character, chat and donation robot, `in-this-town/ep7/`). #8 "Forty-Two Has a Hat" (12-20; Part 2 of #7, a re-cut, `in-this-town/ep8/`). #9 "The Last Present" (a gift-wrapped somebody that was wrapped so it can't see us; 12-21; `in-this-town/ep9/`). #10 "Sing Back" (carolers after ten: a caroler taller than the porch, and everyone who opened the door is in the choir; 12-22; `in-this-town/ep10/`). #11 "Still Hungry" (P9 IRL STREAM #3: Pip's Christmas Eve cookie cam; she goes to bed and leaves the stream on; THE SWEEP comes down the chimney, will not eat the cookies, and the viewer count falls to 1; 12-23; `in-this-town/ep11/`). #12 "Somewhere to Stand" (P9 IRL STREAM #4: Dex's Christmas Eve prank stream; he unplugs the yard inflatables, one does not go down: THE STANDER, which then finds somewhere else to stand, next to his tree; 12-24; `in-this-town/ep12/`). #13 "Say Cheese" (narrated; Christmas Day: four of us, all four in the Christmas photo, so who took it? THE ONE WHO TAKES THE PHOTO, a knitted thing with a face of scraps cut from the family's photos; 12-25; `in-this-town/ep13/`). #14 "Out by the Curb" (narrated; the day after Christmas: you never put your tree out by the curb; twelve houses, thirteen trees, by morning one: THE ONE ON THE CURB, a thing made of everybody's put-out trees that wears them like a coat; 12-26; `in-this-town/ep14/`). #15 "Just in Case" (narrated; the week after Christmas: you never keep the empty boxes, empty boxes get filled; four boxes, then five: THE FIFTH BOX, a moving box taller than Dad on paper-tube legs, flaps that open into a mouth of packing peanuts, Dad's eyes in its hand-hold slots at the end; 12-27; `in-this-town/ep15/`). #16 "Seconds" (narrated; leftovers week: you never eat the leftovers after midnight; four of us, but Mom always sets five plates: THE FIFTH PLATE, a too-tall dinner guest whose head is a silver platter under a dome lid, served full of eyes; the kid takes one slice at 12:01 and it sets a place for him, so now six plates; 12-28; `in-this-town/ep16/`). #17 "The Thirty-Second" (narrated; the week between Christmas and New Year: you never ask what day it is; December has 31 days, our calendar has 32: THE THIRTY-SECOND, a coat of calendar pages with a tear-off desk calendar for a head, turns its page to the kid's face, so now he is the 32nd and Mom asks what day it is; 12-29; `in-this-town/ep17/`). #18 "Just Air" (the day before New Year's Eve: you never blow up a balloon by mouth, it keeps your breath; four named balloons and then five, two say ME: THE FIFTH BALLOON, a too-tall figure twisted out of black balloons with a silver-marker grin, breathes in the rest of his breath, takes his place in the family and keeps him as the balloon on its string; 12-30; `in-this-town/ep18/`). Next: #19 (PROGRESS.md, NEXT). **P9 IRL STREAM retired 2026-12-25 (#11, #12 below the control).**

Slug: `in-this-town` · Workspace: `night-shift/engine` (shared engine). In This Town #n = engine part 100+n (`night-shift/p101` = #1).
Render: `cd night-shift/engine && node render.js <100+n> ...`, `python3 mix.py <100+n>`, `bash finalize.sh <100+n> INTHISTOWN`.
Outputs: `outputs/in-this-town-p<n>.mp4/.jpg` (English) and `outputs/in-this-town-p<n>-hi.mp4/.jpg` (Hindi cut, v6.6).

## Format
- One town (our mohalla), one recurring hero: the night **chowkidar** (khaki uniform, cap, lathi, whistle, big moustache). One new
  impossible town fact/rule per episode, said in the first words: "In this town, ..." (Hindi cut: "Is shehar mein ...").
- 30-45 s, ~75-90 words, deadpan delivery, "huss, huss, huss" breathing written into the script (it is also the beat's hook).
- Twist <= 6 words. The threat is in frame 1 (bright, game-night toy palette that passes `hookcheck.py`); dramatic irony is fine
  (the viewer sees it, the chowkidar doesn't).
- A or B question as on-screen text over the last shot, then a loop cut to frame 1. Numbered: "In This Town #n".

## Look: BLOCKY TOY-TOWN (new; `night-shift/engine/box3d.js` + `sets_town.js`)
- Our own small software-3D renderer: every house, person, prop is a shaded box (3 visible faces, flat Lambert light + coloured
  point lights from lamps and windows, dark toon outline, hard moon shadows on the road, distance fog).
- Square heads with simple painted faces (decals), candy-pastel houses (mint, pink, yellow, sky, lilac, orange), black water
  tanks, balconies, shop shutters, signboards, street lamps, overhead wires, game-light flicker in every window.
- Game camera: third-person follow, orbit, snap zooms (FOV jumps), drone top-downs, whip pans. Meme edit on top (P5): a cut or
  punch-in every 0.5-1.5 s, bold white captions with a thick black outline (1-3 words, yellow key word), drawn stickers, freeze
  frames with a record scratch.
- NOT allowed: any real game's name on screen except as the topic words, logos, UI, maps, characters or default avatars.

## Sound (v6.7/v6.8)
- Original phonk / Jersey-club beat built in `mix.py` (808 kick pattern, cowbell riff, sub bass) with OUR "huss" breaths chopped
  in as the hook; the beat cuts out on the freeze and DROPS on the reveal. Alternate with an own sped-up ElevenLabs track later.

## Episodes
1. **Everyone got GTA 6** (12-12, P1 x P5): everyone stays in gaming; the chowkidar jogs his round alone, whistling at every
   door; at the last house he stops to breathe and the "huss, huss, huss" keeps going behind him: a giant faceless chowkidar,
   jogging in his rhythm. Every window pauses. "They weren't playing. They were hiding." "And I just stopped running."
   Hindi cut (v6.5): 12-15, voice Raunak M `oHxj8sUpVpscBK7Mmroq`, same 12-line structure so `part101.js` re-times by K.
2. Next (12-17): pick from the Hindi-first seeds in RESEARCH.md v6.6 (the extra baraati who is served first; never answer a
   whistle at night; one extra shoe outside every house; the power-cut count that always has one voice too many).
