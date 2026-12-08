#!/usr/bin/env python3
"""Cues for a music-only UI demo: the film clock lives here (no narrator).

Every beat sits on a tempo grid so the typing, the block drops, the clicks and the score line up.
Edit the words and the beats here; template.html (the scenes) and music/arrangement.js (the score)
read the result from cues.json, so nothing can drift apart.

  python3 cues.py   -> cues.json  {"cues": {...}, "clips": {...}, "sfx": [...], "voice": []}
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "production.json")))
BRAND = json.load(open(os.path.normpath(os.path.join(HERE, CFG["brand"]))))

BPM = 120
B = 60 / BPM


def b(n):  # beat number -> seconds
    return round(n * B, 3)


# ---- words (checked by the qa copy lint against brand.json rules) ----
HOOK1 = "Your week fills up"                     # on screen from frame 0
HOOK2 = "before Monday starts."                  # typed
TURN = f"{BRAND['name']} plans it."              # typed on the dark band; the brand name is bold accent
APPROVE = "You approve it."                      # typed
END_LINE = BRAND["end_line"]
URL = BRAND["url"]
PANEL_TITLE, BUTTON, APPROVE_BTN, CAL_TITLE = "This week", "Plan my week", "Approve", "Your week"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
# meetings: label, day, start, length -> planned day, planned start (half hour slots from 9:00, 16 slots)
MEETINGS = [
    ("Standup", 0, 0, 1, 0, 0), ("Sync", 0, 4, 2, 0, 10), ("1:1", 0, 9, 2, 0, 12),
    ("Review", 1, 1, 2, 1, 9), ("Planning", 1, 6, 3, 1, 11), ("Catch up", 1, 12, 2, 1, 14),
    ("Interview", 2, 3, 2, 2, 10), ("Demo", 2, 8, 2, 2, 12), ("Support", 2, 13, 2, 2, 14),
    ("All hands", 3, 0, 2, 3, 0), ("Budget", 3, 6, 2, 3, 9), ("Sync", 3, 11, 2, 3, 12),
    ("Retro", 4, 2, 2, 4, 11), ("Status", 4, 7, 1, 4, 13),
]
# focus blocks the plan creates: task label, day, start, length
TASKS = [("Write the Q1 plan", 0, 2, 6), ("Hiring brief", 2, 1, 6), ("Onboarding update", 4, 1, 7)]
CPS_HOOK, CPS_TURN, CPS_APPROVE = 22.0, 20.0, 22.0

BEATS = {
    "hookType": b(0.5), "drop0": b(1), "dropStep": B * 0.75,
    "open": b(7), "turn": b(12), "turnType": b(12.5),
    "plan": b(16), "cursorIn": b(16.5), "click": b(19), "fly": b(19.25),
    "approve": b(22), "approveType": b(22.25), "click2": b(24.5),
    "end": b(26.5), "duration": b(33.5),
}


def main():
    r = lambda x: round(x, 3)
    c = {"bpm": BPM, "beat": B, "duration": BEATS["duration"], **BEATS}
    c.update({"hook1": HOOK1, "hook2": HOOK2, "turnText": TURN, "brandName": BRAND["name"], "approveText": APPROVE,
              "endLine": END_LINE, "url": URL, "panelTitle": PANEL_TITLE, "button": BUTTON, "approveBtn": APPROVE_BTN,
              "calTitle": CAL_TITLE, "days": DAYS, "cpsHook": CPS_HOOK, "cpsTurn": CPS_TURN, "cpsApprove": CPS_APPROVE})
    c["meetings"] = [{"label": l, "d": d, "s": s, "n": n, "d2": d2, "s2": s2, "t": r(BEATS["drop0"] + i * BEATS["dropStep"])}
                     for i, (l, d, s, n, d2, s2) in enumerate(MEETINGS)]
    c["tasks"] = [{"label": l, "d": d, "s": s, "n": n, "t": r(BEATS["fly"] + 0.18 * i)} for i, (l, d, s, n) in enumerate(TASKS)]
    c["hookEnd"] = r(c["hookType"] + len(HOOK2) / CPS_HOOK)
    c["turnEnd"] = r(c["turnType"] + len(TURN) / CPS_TURN)
    c["approveEnd"] = r(c["approveType"] + len(APPROVE) / CPS_APPROVE)
    c["approved"] = r(c["click2"] + 0.06)
    c["endLogo"] = r(c["end"] + 0.05)
    c["endLineT"], c["endUrlT"] = b(28.5), b(30)

    # sanity: holds long enough to read
    assert c["hookEnd"] + 1.5 <= c["open"], "hook must hold 1.5 s"
    assert c["meetings"][-1]["t"] < c["turn"] - 0.3, "every block lands before the turn"
    assert c["turnEnd"] + 0.8 <= c["plan"], "turn line must hold"
    assert c["approveEnd"] + 0.3 <= c["click2"] and c["approved"] + 0.9 <= c["end"]
    assert all(m["s2"] + m["n"] <= 16 for m in c["meetings"]) and all(t["s"] + t["n"] <= 16 for t in c["tasks"])

    # sound effect files placed by mix.py (none here: the score synthesises its UI sounds; see arrangement.js)
    sfx = []
    clips = {"__C_main__": 0, "__D_main__": r(c["end"] + 0.4), "__C_end__": r(c["end"] - 0.2), "__D_end__": r(c["duration"] - c["end"] + 0.2)}
    json.dump({"cues": c, "clips": clips, "sfx": sfx, "voice": []}, open(os.path.join(HERE, "cues.json"), "w"), indent=1, ensure_ascii=False)
    print(f"cues.json: {c['duration']}s at {BPM} BPM; hook typed by {c['hookEnd']}s, click {c['click']}s, end card {c['end']}s")


if __name__ == "__main__":
    main()
