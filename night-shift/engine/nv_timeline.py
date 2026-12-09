"""No-voice episodes (owner, 2026-11-28: 12-01..12-04 have no ElevenLabs voice). Writes p<n>/timeline.json directly:
one on-screen serif sentence at a time, word times spread evenly across each caption's span, so part<n>.js can key
shots with Wd(line, word) exactly like a voiced episode.   usage: python3 nv_timeline.py <part>

Line = (gap_before_s, "caption one|caption two"). Markup: [accent] {threat}. Each caption is held
max(1.55, 0.6 + 0.27 * words) seconds (reading time for a sentence you only see, never hear).
"""
import json, re, sys, pathlib

NV = {
    24: [  # NIGHT SHIFT S3 Ep 8 (SEASON FINALE) — the wedding video (no-voice: the shell still has no network for a paid take).
        # Keeps the 12-09 setup-leak fix: no stand-alone role line, no note card; the tapes switch on every date word (4-8 s) and
        # the rules ride on action at the edit desk, while he turns / moves on the screen every ~2 s.
        (0.1, "Thirty years of [wedding videos.]|The same man {behind every couple.}"),
        (0.15, "1996. 2004. 2019.|He {never gets older.}"),
        (0.15, "[Rule one:] cut him out of every tape."),
        (0.15, "{Rule two:} never pause on his face."),
        (0.25, "But every time you cut him,|he stands {a little closer.}"),
        (0.25, "Tonight's tape:|[your cousin's wedding.]"),
        (0.25, "Your aunty points:|\"Pause it! [Who is that?]\""),
        (0.25, "Every family does it.|You pause on his face."),
        (0.35, "Everyone freezes.|{He turns to the camera.}"),
        (0.45, "The power goes out."),
        (0.3, "The screen stays on.|He walks {toward the lens.}"),
        (0.25, "His hand {covers the lens.}"),
        (0.45, "The power comes back."),
        (0.25, "On the tape,|[you're behind the couple.]"),
        (0.45, "{You're in the next one.}"),
        (0.3, "He edits the tapes|[in your chair.]"),
        (0.3, "Which rule would you break?"),
    ],
    23: [  # NIGHT SHIFT S3 Ep 7 — the tent house at dawn (no-voice: the shell has no network to fetch a paid take).
        # ANALYTICS 12-09: no stand-alone "You are the ..." line, no note card; the rules ride on action shots (lines 3-4)
        # and his neck grows on every snore from 0.2 s on, so something new happens every ~2 s through 4-12 s.
        (0.1, "The wedding is over.|One uncle is still [asleep.]"),
        (0.15, "And every snore,|his neck {grows a little more.}"),
        (0.15, "[Rule one:] stack every chair."),
        (0.15, "{Rule two:} never wake him."),
        (0.25, "Chair after chair,|he snores {higher.}"),
        (0.25, "By sunrise: 299 chairs.|{One is missing.}"),
        (0.2, "It's the one|{he's sleeping in.}"),
        (0.25, "Every tent man does it.|You pull the chair."),
        (0.35, "Up in the sky,|{his eyes open.}"),
        (0.25, "His neck bends down|{to your face.}"),
        (0.45, "The tent comes down."),
        (0.3, "Under the cloth,|his neck {wraps around you.}"),
        (0.45, "The cloth lifts."),
        (0.25, "You're in the last chair.|And your neck {keeps growing.}"),
        (0.45, "{Now you're the last guest.}"),
        (0.3, "He stacks the chairs|[in your vest.]"),
        (0.3, "Which rule would you break?"),
    ],
    22: [  # NIGHT SHIFT S3 Ep 6 — the vidaai car (no-voice build; the paid voice take could not be downloaded, see PROGRESS)
        (0.1, "Vidaai. Everyone cries [at the gate.]"),
        (0.2, "But the bride is {taller than the car.}"),
        (0.2, "You drive the [doli car.]"),
        (0.2, "Rule one: don't stop|till the lane ends."),
        (0.15, "Rule two: never look|{in the mirror.}"),
        (0.25, "She folds herself|into {the back seat.}"),
        (0.25, "Hands knock on every window.|[Rule one, kept.]"),
        (0.3, "But her veil keeps rising.|{The roof bends up.}"),
        (0.25, "At the lane's end,|her mother taps your window."),
        (0.2, "\"Bhaiya, let her see us [once more.]\""),
        (0.25, "Every driver does it.|You look in the mirror."),
        (0.35, "Her veil is up.|{She has your face.}"),
        (0.45, "The streetlights go out."),
        (0.3, "In the dark, a veil|{drops over your face.}"),
        (0.45, "The lights come back."),
        (0.25, "You're in the back seat.|{She's driving.}"),
        (0.45, "{You're the one leaving.}"),
        (0.3, "Which rule would you break?"),
    ],
    18: [  # NIGHT SHIFT S3 Ep 2 — the haldi morning
        (0.1, "Haldi morning. Every cheek goes [yellow.]"),
        (0.2, "But the cousin on the haldi stool|has her {head upside down.}"),
        (0.2, "You carry the [haldi bowl.]"),
        (0.2, "Rule one: haldi on every cheek."),
        (0.15, "Rule two: never touch|{her face.}"),
        (0.25, "You do every cheek in the family.|[Rule one, kept.]"),
        (0.3, "But her smile hangs|{above her eyes.}"),
        (0.25, "And nobody remembers|{which cousin she is.}"),
        (0.25, "Every cousin does it.|You smear her cheeks."),
        (0.45, "The yellow chadar drops|over you both."),
        (0.3, "Under it, her head|{turns the right way up.}"),
        (0.25, "Her yellow hands|{cover your face.}"),
        (0.25, "And your neck|{starts to turn.}"),
        (0.45, "The chadar lifts."),
        (0.25, "You're sitting on the haldi stool."),
        (0.45, "{It won't wash off you.}"),
        (0.3, "And she carries|[your bowl] now."),
        (0.3, "Which rule would you break?"),
    ],
    17: [  # NIGHT SHIFT S3 Ep 1 — the mehndi night
        (0.1, "Mehndi night. Every [aunty] wants her turn."),
        (0.2, "But one aunty's arm reaches|{across the whole courtyard.}"),
        (0.2, "You are the [mehndi artist.]"),
        (0.2, "Rule one: every hand gets mehndi."),
        (0.15, "Rule two: never write a name|in {her palm.}"),
        (0.25, "You finish every hand.|[Rule one, kept.]"),
        (0.3, "But her palm is still waiting|on {your cushion.}"),
        (0.25, "And nobody knows|{whose aunty she is.}"),
        (0.25, "Every mehndi artist does it.|You hide the groom's name."),
        (0.45, "The lights go out."),
        (0.3, "Your cone keeps drawing|{by itself.}"),
        (0.25, "Her fingers close|{around your wrist.}"),
        (0.25, "The arm pulls you|across the courtyard."),
        (0.45, "The lights come back on."),
        (0.25, "You're sitting beside her|at the back."),
        (0.45, "{Her palm says your name.}"),
        (0.3, "And she won't|[let go of your hand.]"),
        (0.3, "Which rule would you break?"),
    ],
    16: [  # NIGHT SHIFT S2 Ep 8 (season finale) — the wedding family photo
        (0.1, "The last photo: the whole [family] on stage."),
        (0.2, "But the man behind the couple|is {taller than the backdrop.}"),
        (0.2, "You are the [wedding photographer.]"),
        (0.2, "Rule one: fit everyone in the family photo."),
        (0.15, "Rule two: never tell anyone|to {bend down.}"),
        (0.25, "You step back till they all fit.|[Rule one, kept.]"),
        (0.3, "Flash. On your screen,|his head is {cut off.}"),
        (0.25, "And nobody in the family|knows {who he is.}"),
        (0.25, "Every photographer says it.|\"Uncle, bend down a little.\""),
        (0.45, "The lights go out."),
        (0.3, "Your flash fires by itself."),
        (0.25, "Every flash, he bends {closer.}"),
        (0.3, "His face stops at your lens."),
        (0.25, "His long hands take your camera."),
        (0.45, "The lights come back on."),
        (0.25, "You're standing behind the couple."),
        (0.45, "{You're in every photo now.}"),
        (0.3, "He takes the photos|[in your vest.]"),
        (0.3, "Which rule would you break?"),
    ],
    15: [  # NIGHT SHIFT S2 Ep 7 — the mela giant wheel
        (0.1, "The [giant wheel] takes its last round."),
        (0.2, "But the girl in the top cabin|lets her head hang {to the ground.}"),
        (0.2, "You run the [wheel]."),
        (0.2, "Rule one: one ticket, one round."),
        (0.15, "Rule two: never take a ticket|from the {top cabin.}"),
        (0.25, "Everyone gets off.|[Rule one, kept.]"),
        (0.3, "But her cabin stays at the top."),
        (0.2, "Her neck keeps coming down.|Her head stops at {your booth.}"),
        (0.25, "In her teeth: a {ticket.}"),
        (0.25, "Every wheel man takes the ticket.|So you take it."),
        (0.45, "The bulbs go out."),
        (0.3, "The wheel turns by itself.|Her neck {wraps around it.}"),
        (0.3, "It lifts you up to the top."),
        (0.25, "It sits you in her cabin.|[Her seat.]"),
        (0.45, "The bulbs come back on."),
        (0.25, "The wheel turns. Your cabin doesn't."),
        (0.45, "{You never come down.}"),
        (0.3, "She sells tickets|[in your cap.]"),
        (0.3, "Which rule would you break?"),
    ],
    14: [  # NIGHT SHIFT S2 Ep 6 — the exam hall
        (0.1, "Everyone is writing the [board exam.]"),
        (0.2, "But one boy is {too tall}|for his bench."),
        (0.2, "You are the [invigilator.]"),
        (0.2, "Rule one: collect every sheet at the bell."),
        (0.15, "Rule two: never lift the head of {seat 13.}"),
        (0.25, "The bell rings. Pens down.|[Rule one, kept.]"),
        (0.3, "Then you reach seat 13."),
        (0.2, "He is still writing.|His head stays {down.}"),
        (0.25, "His hall ticket has {no photo.}"),
        (0.25, "Every invigilator checks the face.|So you lift his head."),
        (0.45, "The lights go out."),
        (0.3, "His back unfolds.|He is {taller than the hall.}"),
        (0.3, "He puts his pen in your hand."),
        (0.25, "He sticks a photo on his ticket.|[Yours.]"),
        (0.45, "The lights come back on."),
        (0.25, "You're sitting at seat 13."),
        (0.45, "{You can't stop writing.}"),
        (0.3, "He walks the rows|[with your badge.]"),
        (0.3, "Which rule would you break?"),
    ],
    13: [  # NIGHT SHIFT S2 Ep 5 — the sleeper coach, return journey
        (0.1, "The [sleeper coach] is asleep at 3 AM."),
        (0.2, "But his legs hang from the top berth|down to the {floor.}"),
        (0.2, "You are the [TTE] tonight."),
        (0.2, "Rule one: check every berth against the chart."),
        (0.15, "Rule two: never wake berth {72.}"),
        (0.25, "Every ticket matches the chart.|[Rule one, kept.]"),
        (0.3, "Then you reach berth 72."),
        (0.2, "The chart says 72 is {empty.}"),
        (0.25, "Every TTE wakes a ticketless sleeper.|So you tap his foot."),
        (0.45, "The lights go out."),
        (0.3, "The legs slide up into the dark."),
        (0.3, "He climbs down.|He is {taller than the coach.}"),
        (0.3, "He takes the chart from your hand."),
        (0.25, "He writes a name on 72.|[Yours.]"),
        (0.45, "The lights come back on."),
        (0.25, "You're lying on the top berth."),
        (0.45, "{Your legs reach the floor.}"),
        (0.3, "He checks tickets in [your coat.]"),
        (0.3, "Which rule would you break?"),
    ],
    12: [  # NIGHT SHIFT S2 Ep 4 — the baraat band
        (0.1, "The [baraat] is still dancing at 3 AM."),
        (0.2, "But the {groom} sits taller than the lights."),
        (0.2, "You play the [trumpet] in the band."),
        (0.2, "Rule one: play till he gets down."),
        (0.15, "Rule two: never take money waved over {him}."),
        (0.25, "The light-carriers walk away, one by one."),
        (0.35, "The street goes dark."),
        (0.2, "You keep playing.|[Rule one, kept.]"),
        (0.45, "His sehra turns towards you."),
        (0.25, "The flowers part.|There is {no face.}"),
        (0.35, "A long arm comes down from the horse."),
        (0.2, "It circles a note over his head."),
        (0.2, "Then it holds the note out to {you.}"),
        (0.25, "Every band player takes this money.|So you take it."),
        (0.45, "The lights come back on.|The horse kneels."),
        (0.25, "His sehra is on [your] head now."),
        (0.45, "{You're the groom now.}"),
        (0.3, "And he plays [your trumpet.]"),
        (0.3, "Which rule would you break?"),
    ],
}
LAST_HOLD = 3.2   # the A/B question stays up over the last scary shot
TAIL = 0.8        # loop beat back to frame 1


def plain(s):
    return re.sub(r"[\[\]{}]", "", s)


def main(part):
    lines, t = [], 0.0
    spec = NV[part]
    for i, (gap, txt) in enumerate(spec, 1):
        t += gap
        line = {"id": i, "text": plain(txt.replace("|", " ")), "start": round(t, 3), "words": [], "captions": []}
        chunks = txt.split("|")
        for ci, ch in enumerate(chunks):
            ws = plain(ch).split()
            hold = max(1.55, 0.6 + 0.27 * len(ws))
            if i == len(spec) and ci == len(chunks) - 1: hold = LAST_HOLD
            c0 = t
            per = (hold - 0.5) / max(1, len(ws))
            idx = len(line["words"])
            for k, w in enumerate(ws):
                line["words"].append({"text": w, "start": round(c0 + k * per, 3), "end": round(c0 + (k + 1) * per, 3)})
            line["captions"].append({"text": ch, "start": round(c0, 3), "end": round(c0 + hold, 3), "word_idx": idx})
            t = c0 + hold + (0.12 if ci < len(chunks) - 1 else 0)
        line["end"] = round(t, 3); line["src_start"] = line["start"]; line["src_end"] = line["end"]
        lines.append(line)
    dur = round(t + TAIL, 2)
    out = pathlib.Path(__file__).resolve().parent.parent / f"p{part}"
    out.mkdir(exist_ok=True)
    json.dump({"fps": 30, "width": 1080, "height": 1920, "duration": dur, "lines": lines, "novoice": True},
              open(out / "timeline.json", "w"), indent=1)
    print(f"p{part}: {len(lines)} lines, {sum(len(l['words']) for l in lines)} words, {dur:.2f} s")


if __name__ == "__main__":
    main(int(sys.argv[1]))
