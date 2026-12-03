"""Host-side model of a Cyber Breach round (board rules + key pop-up rules).

Mirrors trigger_controller.ino and index.html:
  * 5 wires on D2, D4, D6, D8, D10 (Arduino Uno); a manual names 3 in order,
    the other 2 are that team's fake wires.
  * Every pull opens the key pop-up. Typing is free; only Enter registers, and
    Enter with fewer than 5 letters does nothing.
  * A fake wire, or a right wire pulled out of turn, is revealed on Enter: +30 s.
    A right wire with a wrong 5-letter word: +30 s. Re-pulling never counts twice.
  * A correct wire pulled early is promoted when its stage comes up.
Run: python simulate_round.py

This checks a model of the rules. test_page.py drives the real index.html
against a simulated board (needs Playwright).
"""

import json
import re
from pathlib import Path

WIRE_PINS = (2, 4, 6, 8, 10)
PENALTY = 30
KEY_LEN = 5
STAGE_COLOR_NAMES = ("Cyan", "Amber", "Magenta")


def load_teams():
    src = Path(__file__).with_name("teams.js").read_text(encoding="utf-8")
    teams = []
    for m in re.finditer(r"\{\s*manual:\s*(\d+),\s*order:\s*(\[[^\]]*\]),\s*keys:\s*(\[[^\]]*\]),\s*final:\s*'(\w+)'", src):
        teams.append({"manual": int(m[1]), "order": json.loads(m[2]),
                      "keys": json.loads(m[3].replace("'", '"')), "final": m[4]})
    return teams


class Round:
    def __init__(self, team, stages=3):
        self.team, self.stages = team, stages
        self.t = 0
        self.accepted = 0
        self.waiting = False
        self.counted = set()
        self.penalty = 0
        self.wrong_wires = self.wrong_keys = 0
        self.clear_times = []
        self.finished = self.stopped = False
        self.queue = []                           # pop-ups waiting for Enter

    def clock(self):
        return self.t + self.penalty

    def tick(self, s):
        if not (self.finished or self.stopped):
            self.t += s

    def pull(self, pin):
        """Every pull opens a pop-up; whether it was right is decided by the board now
        but only revealed (and penalised) when the team presses Enter."""
        assert pin in WIRE_PINS
        if self.finished or self.stopped or pin in self.counted:
            return "IGNORED"
        self.counted.add(pin)
        if not self.waiting and self.accepted < self.stages and pin == self.team["order"][self.accepted]:
            self.waiting = True
            self.queue.append(("ok", pin))
        else:
            self.queue.append(("trap", pin))
        return f"POPUP:D{pin}"

    def enter(self, typed):
        if not self.queue:
            return "NO_POPUP"
        word = typed.upper()
        if len(word) < KEY_LEN:
            return "NEEDS_MORE_LETTERS"          # no penalty
        kind, pin = self.queue[0]
        if kind == "trap":
            self.queue.pop(0)
            self.penalty += PENALTY
            self.wrong_wires += 1
            return f"TRAP:D{pin}"
        if word != self.team["keys"][self.accepted]:
            self.penalty += PENALTY
            self.wrong_keys += 1
            return "ACCESS_DENIED"
        self.queue.pop(0)
        self.waiting = False
        self.accepted += 1
        self.clear_times.append(self.clock())
        if self.accepted >= self.stages:
            self.finished = True
            self.queue.clear()
            return "BREACH_CONTAINED:" + self.team["final"]
        nxt = self.team["order"][self.accepted]
        if nxt in self.counted:                   # pulled early (a trap then), promote now
            self.waiting = True
            self.queue.append(("ok", nxt))
        return f"ACCEPTED:{STAGE_COLOR_NAMES[self.accepted - 1]}"

    def whistle(self):
        self.stopped = True
        self.waiting = False
        self.queue.clear()


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def main():
    teams = load_teams()
    src = Path(__file__).with_name("teams.js").read_text(encoding="utf-8")
    check(re.search(r"WIRE_PINS\s*=\s*\[2,\s*4,\s*6,\s*8,\s*10\]", src), "teams.js wires are D2, D4, D6, D8, D10 like this model")
    check(len(teams) == 7, "teams.js should define 7 manuals")
    check(len({tuple(t["order"]) for t in teams}) == 7, "every manual has its own pull order")
    words = [w for t in teams for w in t["keys"]]
    check(all(len(w) == KEY_LEN and w.isalpha() and w.isupper() for w in words), "keys are 5 capital letters")
    check(len(set(words)) == len(words), "no key word is shared between manuals")
    for t in teams:
        check(len(set(t["order"])) == 3 and all(p in WIRE_PINS for p in t["order"]), f"manual {t['manual']} order uses 3 different wire pins")

    m1 = teams[0]                               # D4, D2, D8 (fakes D6, D10) / MANGO PIXEL GECKO / TURBO
    r = Round(m1)
    r.tick(10)
    check(r.pull(6) == "POPUP:D6" and r.clock() == 10, "a fake wire opens the pop-up too, no penalty yet")
    check(r.enter("MAN") == "NEEDS_MORE_LETTERS" and r.clock() == 10, "short entry is free")
    check(r.enter("MANGO") == "TRAP:D6" and r.clock() == 40, "fake wire revealed and penalised on Enter, even with a right word")
    check(r.pull(8) == "POPUP:D8", "the stage 3 wire pulled early opens the pop-up")
    check(r.enter("ABCDE") == "TRAP:D8" and r.clock() == 70, "out-of-order wire revealed and penalised on Enter")
    r.tick(5)
    check(r.pull(4) == "POPUP:D4", "first manual pin opens the pop-up")
    check(r.pull(2) == "POPUP:D2", "a pull while a pop-up is open is queued")
    check(r.enter("WRONG") == "ACCESS_DENIED" and r.wrong_keys == 1, "wrong 5-letter key is penalised")
    check(r.enter("mango") == "ACCEPTED:Cyan", "stage 1 line killed, cyan")
    check(r.enter("PIXEL") == "TRAP:D2", "D2 pulled out of turn is a trap, even with the right word")
    check(r.queue == [("ok", 2)], "D2 promoted to stage 2 after the trap")
    check(r.pull(2) == "IGNORED", "a wire never counts twice")
    check(r.enter("PIXEL") == "ACCEPTED:Amber", "stage 2 key, amber")
    check(r.queue == [("ok", 8)], "D8, pulled early, is promoted to stage 3")
    r.tick(20)
    check(r.enter("GECKO") == "BREACH_CONTAINED:TURBO", "final code revealed")
    check(r.clock() == 35 + 4 * PENALTY, "final time keeps elapsed time plus 4 penalties (fake, early D8, wrong word, early D2)")

    short = Round(teams[3], stages=2)            # manual 4 short game
    short.pull(teams[3]["order"][0]); short.enter(teams[3]["keys"][0])
    short.pull(teams[3]["order"][1])

    check(short.enter(teams[3]["keys"][1]).startswith("BREACH_CONTAINED"), "short game ends after 2 stages")

    cut = Round(teams[1])
    cut.tick(100)
    cut.pull(teams[1]["order"][0])
    cut.whistle()
    cut.tick(50)
    check(cut.clock() == 100 and cut.accepted == 0, "whistle freezes the clock")

    print("PASS: 7 unique manuals over 5 wires, fake and out-of-order wires penalised on Enter, key rules, early-wire promotion, short game, whistle")


if __name__ == "__main__":
    main()
