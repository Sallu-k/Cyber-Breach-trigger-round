"""Host-side model of a Cyber Breach round (board rules + key pop-up rules).

Mirrors trigger_controller.ino and index.html:
  * 5 wires on D2, D4, D6, D8, D10 (Arduino Uno); a manual names 3 in order,
    the other 2 are that team's fake wires.
  * A fake wire, or a right wire pulled out of turn, costs +30 s the moment it
    comes out (buzzer + alarm on screen); it opens no pop-up.
  * A fake stays out and never counts twice. A right wire pulled out of turn
    must be pushed back in and pulled again when its step comes.
  * The right wire opens the key pop-up. Typing is free; only Enter registers,
    and Enter with fewer than 7 characters does nothing. A wrong 7-character code: +30 s.
Run: python simulate_round.py

This checks a model of the rules. test_page.py drives the real index.html
against a simulated board (needs Playwright).
"""

import json
import re
from pathlib import Path

WIRE_PINS = (2, 4, 6, 8, 10)
PENALTY = 30
KEY_LEN = 7
KEY_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!$%&*?+-_#/\\;:")
LOOKALIKE = ["0O", "1I", "5S", "2Z", "8B", "UV", "MN"]
STAGE_COLOR_NAMES = ("Cyan", "Amber", "Magenta")


def load_teams():
    src = Path(__file__).with_name("teams.js").read_text(encoding="utf-8")
    teams = []
    for m in re.finditer(r"\{\s*manual:\s*(\d+),\s*order:\s*(\[[^\]]*\]),\s*keys:\s*(\[[^\]]*\]),\s*final:\s*'(\w+)'", src):
        teams.append({"manual": int(m[1]), "order": json.loads(m[2]),
                      "keys": json.loads(m[3].replace("'", '"')), "final": m[4]})   # \\ in JS is \\ in JSON
    return teams


class Round:
    def __init__(self, team, stages=3):
        self.team, self.stages = team, stages
        self.t = 0
        self.accepted = 0
        self.waiting = False
        self.counted = set()
        self.out = set()                          # wires physically out of the board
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

    def to_play(self, pin):
        return pin in self.team["order"][self.accepted:self.stages]

    def pull(self, pin):
        """The right wire opens the pop-up. Any other wire is penalised at once."""
        assert pin in WIRE_PINS
        if self.finished or self.stopped or pin in self.out:
            return "IGNORED"
        self.out.add(pin)
        if pin in self.counted:
            return "IGNORED"                      # a fake pushed back in and pulled again
        self.counted.add(pin)
        if not self.waiting and self.accepted < self.stages and pin == self.team["order"][self.accepted]:
            self.waiting = True
            self.queue.append(("ok", pin))
            return f"POPUP:D{pin}"
        self.penalty += PENALTY
        self.wrong_wires += 1
        return f"WRONG:D{pin}:" + ("EARLY" if self.to_play(pin) else "FAKE")

    def push_in(self, pin):
        self.out.discard(pin)
        if self.to_play(pin) and not (self.waiting and pin == self.team["order"][self.accepted]):
            self.counted.discard(pin)             # a wire still to be played counts again

    def enter(self, typed):
        if not self.queue:
            return "NO_POPUP"
        word = typed.upper()
        if len(word) < KEY_LEN:
            return "NEEDS_MORE_LETTERS"          # no penalty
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
            return "BREACH_CONTAINED:" + self.team["final"]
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
    check(re.search(r"KEY_LEN\s*=\s*7\b", src), "teams.js keys are 7 characters long like this model")
    check(all(len(w) == KEY_LEN and set(w) <= KEY_CHARS for w in words), "keys are 7 characters from the allowed set")
    check(all(any(not ch.isalnum() for ch in w) and any(ch.isdigit() for ch in w) and any(ch.isalpha() for ch in w) for w in words),
          "every key mixes letters, digits and at least one symbol")
    both = lambda w: sum(1 for pair in LOOKALIKE if all(ch in w for ch in pair))
    check(all(any(ch in "".join(LOOKALIKE) for ch in w) for w in words), "every key has a look-alike character")
    check(all(sum(1 for w in t["keys"] if both(w)) == 1 for t in teams), "each manual has exactly one key with both of a look-alike pair")
    check(len(set(words)) == len(words), "no key word is shared between manuals")
    for t in teams:
        check(len(set(t["order"])) == 3 and all(p in WIRE_PINS for p in t["order"]), f"manual {t['manual']} order uses 3 different wire pins")

    m1 = teams[0]                               # D4, D2, D8 (fakes D6, D10) / final TURBO
    k1, k2, k3 = m1["keys"]
    r = Round(m1)
    r.tick(10)
    check(r.pull(6) == "WRONG:D6:FAKE" and r.clock() == 40 and not r.queue, "a fake wire costs 30 s at once and opens no pop-up")
    r.push_in(6)
    check(r.pull(6) == "IGNORED" and r.clock() == 40, "a fake wire never counts twice")
    check(r.pull(8) == "WRONG:D8:EARLY" and r.clock() == 70, "the step 3 wire pulled early costs 30 s at once")
    r.tick(5)
    check(r.pull(4) == "POPUP:D4", "the step 1 wire opens the pop-up")
    check(r.enter(k1[:3]) == "NEEDS_MORE_LETTERS" and r.clock() == 75, "short entry is free")
    check(r.pull(2) == "WRONG:D2:EARLY" and r.wrong_wires == 3, "the step 2 wire pulled while step 1's word is owed is wrong")
    check(r.enter("AAAAAAA") == "ACCESS_DENIED" and r.wrong_keys == 1, "wrong 7-character key is penalised")
    check(r.enter(k1.lower()) == "ACCEPTED:Cyan", "stage 1 line killed, cyan")
    check(not r.queue and r.pull(2) == "IGNORED", "D2 is still out: no pop-up until it is pushed back in and pulled again")
    r.push_in(2)
    check(r.pull(2) == "POPUP:D2", "D2 pushed back in and pulled in its turn opens the pop-up")
    check(r.enter(k2) == "ACCEPTED:Amber", "stage 2 key, amber")
    r.push_in(8)
    r.tick(20)
    check(r.pull(8) == "POPUP:D8", "D8 pulled again in its turn")
    check(r.enter(k3) == "BREACH_CONTAINED:TURBO", "final code revealed")
    check(r.clock() == 35 + 4 * PENALTY, "final time keeps elapsed time plus 4 penalties (fake, early D8, early D2, wrong word)")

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

    print("PASS: 7 unique manuals over 5 wires, fake and out-of-order wires penalised at once, early wires pulled again in turn, key rules, short game, whistle")


if __name__ == "__main__":
    main()
