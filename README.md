# STEMQUEST Round 3 — Cyber Breach

An **Arduino Uno** with five pull wires, named by the pin they sit in: **D2, D4, D6, D8, D10** (a pin apart). Each team's manual uses **3 of them in order**; the other 2 are that team's **fake wires**. Wire colours don't matter, and there are no LEDs. Everything visual is on the screen.

Each team gets a printed manual (1–7) giving the **3 wires to pull, in order** (fakes marked ✕), and the **7-character code** to type after each one. Every manual has its own order and its own fakes.

- **The right wire** severs its light on screen and opens the **key pop-up**.
- Type the code. Typing and Backspace are free; nothing counts until **Enter**. Enter with fewer than 7 characters does nothing.
- **The codes are hard on purpose.** Each is 7 characters mixing capital letters, digits and 1 to 3 symbols from `! $ % & * ? + - _ # / \ ; :`, and none reads as a word. Letters are typed without Shift; some symbols need it. Every code has one look-alike character (`0/O`, `1/I`, `5/S`, `2/Z`, `8/B`, `U/V`, `M/N`) and one code per manual has both of a pair. The manual prints where each symbol is on a **US-layout** keyboard; `#` and `\` sit elsewhere on a UK layout, so check the event PCs.
- Right code: the line is killed and glows in its stage colour (**1 cyan, 2 amber, 3 magenta**), and the next stage starts. After the last code the final code is revealed under **BREACH CONTAINED**.
- **-30 s at once** for a **fake wire** or a right wire pulled **out of order**: the buzzer sounds and the screen flashes **WRONG WIRE** the moment it comes out. There is no pop-up and nothing to type for it.
- **-30 s** on Enter for a wrong 7-character code. The clock counts **down** from 20:00 to the server crash, and each penalty takes 30 s off it. The team with the **most time left** wins.
- **Overtime:** at 00:00 the round does not stop. The clock goes negative (`-01:25`) and keeps counting, so late teams can still be ranked: less overtime ranks higher, and any team with time left ranks above every team in overtime.

### When a wire is wrong

The alarm says which kind it was and what to do, and the big line on the screen keeps saying it until the next pull:

- **D6 is a fake · -30 s**: *"Leave D6 out. You are still on step 1: pull the wire your manual lists for step 1."* The light shows **Fake wire · -30 s**. A fake pushed back in and pulled again is not charged twice.
- **D2 is out of order · -30 s**: *"Push D2 back in; pull it again when its step comes."* The light shows **Too early · push back in** until the wire is back, then it is live again. It only counts when pulled in its turn; pulling it early again costs another 30 s.

A wrong wire pulled while a pop-up is open is charged the same way; the pop-up stays open for its code.

**A touch is not a pull.** Bumping the board can wiggle a jumper in its socket and open the contact for a moment. A wire only counts when it stays out for about 0.35 s: firmware v8 waits on the board; with a v7 board the page waits and then asks the board whether the wire is really out. A wire that is still plugged in is ignored (the Transmission log says "Ignored a flicker on D6"). The alarm and buzzer therefore come about a third of a second after a real pull.

## The board: 6 wires

![Wiring](circuit_diagram.svg)

| # | Wire | From | To |
|---|---|---|---|
| 1–5 | pull | D2, D4, D6, D8, D10 | breadboard GND rail |
| 6 | GND | a GND pin on the Uno's **power header** | breadboard GND rail |
| — | buzzer (no wire) | + leg straight into **D12** | − leg straight into the **GND** beside D13 (top header, two pins along: GND, D13, D12; bend the legs to fit) |

The buzzer sits in the Uno's own sockets so its current goes straight to GND and never through the rail the pull wires are read against (that shared rail caused wires to "pull themselves" while the buzzer sounded). A **passive** buzzer (open green PCB underneath) plays the sound effects properly; an active one (sealed underneath) plays them rougher. The firmware also ignores the wires while a sound plays.

Sense pins use `INPUT_PULLUP`: wire in = LOW, pulled = HIGH. They are never outputs, so a loose wire can't short anything. A fake wire pushed back in and pulled again is not counted twice (unless the coordinator undid that pull). A right wire pulled out of order counts again once it is pushed back in.

## Manuals

All 7 manuals live in **`teams.js`**: pull order, 3 codes and final code for each. The game page and the manuals both read this one file.

- `manuals/Manual_1.pdf` … `Manual_7.pdf`: one A4 page per team.
- `manuals/All_manuals_print.pdf`: all 7 in one file for printing.
- `manuals/Coordinator_answer_key.pdf`: every order, code and final code. **Keep away from teams.**
- After editing `teams.js`, reprint with `python make_manuals.py` (uses the Edge or Chrome already on the PC). Without Python, open `manuals.html` in Chrome/Edge and print it (A4, margins none, background graphics on); `manuals.html?m=3` is one manual, `manuals.html?key` the answer key.

## Any PC: copy the folder, double-click `index.html`

The whole game runs from this folder with nothing installed: no Arduino IDE, no Python, no internet. Open `index.html` in **Microsoft Edge** (right-click → Open with → Microsoft Edge). Edge comes with every Windows PC. Chrome works on most PCs too.

- **Chrome's port list stays empty on "Finding devices…"?** That's a Chrome problem on that PC, not a driver problem. Use Edge (seen on Chrome 158).
- **Brave** has the serial feature switched off, and **Firefox/Safari** don't have it; only the Demo works there.

A genuine Uno needs no driver on Windows 10/11. A clone Uno with a CH340 USB chip gets its driver from Windows Update the first time it's plugged in (give it a minute, with internet).

## Upload the board sketch from the page (once per Uno)

1. Plug in the Uno. Close the Arduino IDE if it's open (it holds the port).
2. Press **Firmware** (top right) → **Pick board & upload** → choose the Uno's port.
3. Wait about 10 s for "Uploaded and verified". The page then links the board on its own.

The page carries the compiled sketch (`firmware/firmware.js`), so this works on any PC. **Bootloader: Auto** tries the Uno's speed (115200) and then the old Nano bootloader (57600), so a Nano works too. You can also upload a `.hex` from the Arduino IDE (Sketch › Export compiled binary). Uploading is blocked while a round is running.

When a board runs an older sketch, the button turns into **Update firmware**, and the link line shows the board's version (`fw v8` is current). **Update every board to v8**: it buzzes by itself the moment a wrong wire comes out, and lets a wire pulled out of order count again once it is pushed back in. A v7 board still plays correctly (the page asks it to buzz and resets the early wire), a little later than v8.

That's the only upload: team orders are sent over USB serial by the page, so the sketch is never edited per team. You can also type an order by hand in any serial monitor at 115200 baud, e.g. `SET:4,2,8`.

**Changed the sketch?** On a PC with the Arduino IDE 2.x installed, bump `FW_VERSION` in `trigger_controller.ino` and run `python build_firmware.py`. It compiles the sketch and rewrites `firmware/trigger_controller.hex` and `firmware/firmware.js`. Copy the folder again.

## Run a team

1. Open `index.html` in **Edge** (see above). Serving the folder (`python -m http.server 8000`, then `http://localhost:8000`) works the same way.
2. **First time on this PC only:** **Connect board** → pick the port. After that the page links the board **by itself** whenever the page opens, a manual is picked, or the board is plugged in (also after a USB drop). Close the Arduino Serial Monitor first.
3. Click the team's **manual number** (1–7). The hint reads "Board loaded with manual N". The page remembers the last manual after a reload.
4. Check the map: all five lights should be green. An unplugged wire shows **Not plugged in** and Start stays locked until it's back in.
5. Optional: tick **Short game · 2 stages** (fallback C in the event plan).
6. Optional: set **Clock … min** (default 20; the page remembers it). It can only be changed before the round starts.
7. **Start clock** on the host signal.
8. At the minute-38 whistle press **Stop at whistle** (the pop-up has its own coordinator button). Finished teams freeze on their own. The page also ends the round on the board, so the next manual loads straight away.
9. Photograph the screen and copy the boxed line onto the scoresheet: the time left when each stage was cleared, wrong wires, wrong codes, and the time left at the end (or the overtime, shown negative).
10. **Reset** (asks for confirmation) or pick the next team's manual.

**USB knocked out mid-round?** The clock freezes and a banner appears. Plug it back in: the page relinks on its own (or press **Reconnect board**), resends the manual's order, and the round resumes at the same stage and time. Wires pulled while unplugged cost nothing: a fake shows as "Out · unseen", and a wire the manual still needs shows "Out · push back in" and must be pushed back in and pulled again in its turn.

**Coordinator undo (something went wrong):** **double-click** **Undo · double-click** (beside Stop at whistle, and inside the pop-up as *Coordinator: undo*) to roll the round back **one step**. A single click only shows what a double-click would undo. Each double-click goes back one more step:

| Step undone | What happens |
|---|---|
| A right pull | The pop-up closes. The light says **Push back in**; once it's back in, it counts again when pulled. |
| A wrong wire (e.g. knocked out by accident) | The 30 s and the error count come off. The light says **Push back in**; once it's back in, it counts again when pulled. |
| A wrong code | The 30 s and the error count come off; the pop-up stays. |
| An accepted code | The stage is reopened and its pop-up asks for the code again. |
| The finish or the whistle | The round runs again from where it was. |

The clock is never wound back, only penalties. The board is told the same state (`STATE`, firmware v7).

**Demo (no board):** pick a manual, press **Demo**, then **Start clock**, and click the lines on the map to pull them.

**Sound effects.** Every cue is on the board's buzzer, so the round plays fully on a PC with no speakers (the page repeats them through the PC's sound when it has any, unless **Sound off**):

| When | Sound |
|---|---|
| Start clock | two-note chirp |
| The right wire comes out | short two-note chirp: now type the code |
| Each character typed | short tick (the same for every character, so it never gives the code away) |
| A fake wire or a wire out of order comes out | falling three-note "wrong pin" sound, at once |
| Enter on a wrong code | two low buzzes |
| Right code | a run of rising notes, then a reward chime |
| Last code (breach contained) | victory tune |


**Transmission log:** it shows the raw board messages. Keep it collapsed while teams play.

## Serial protocol

Wires are always named by pin number.

- PC → board: `SET:a,b,c` (3 different pins of 2,4,6,8,10; always accepted; ends any round), `RESET`, `START[:2|3]`, `ACK:n`, `RESUME:stages:accepted:waiting`, `STATE:stages:accepted:waiting:mask` (undo; mask = 5 × 1/0, wires already used; firmware v7+), `SND:KEY|TRAP|WRONG|OK|WIN|START` (sound effect), `BUZZ` (= `SND:WRONG`)
- Board → PC: `READY`, `RESET`, `FW:n` (firmware version, after every `RESET`), `ORDER:a,b,c`, `WIRES:11111` (D2, D4, D6, D8, D10, 1 = plugged in; also sent mid-round when a wire goes back in), `READY_TO_START`, `STARTED:n`, `WIRE_OK:stage:pin`, `WRONG_WIRE:pin` (fake or out of order; v8 buzzes at once), `CODE_ACCEPTED:n`, `ALL_CLEAR`, `RESUMED:a:w`, `STATE_OK`, `ERROR:...`

## Tests

- `python simulate_round.py`: checks `teams.js` (7 unique orders, unique 7-character codes with the look-alike rule) and models the round rules: fake and out-of-order wires penalised at once, early wires pulled again in their turn, key rules, short game, whistle. No installs needed.
- `python test_page.py` (needs `pip install playwright`; uses the installed Edge, or `--chrome`): opens the real `index.html` from disk against a simulated Uno and its bootloader. Covers the firmware upload at both bootloader speeds, the whistle and Reset recovery, the immediate wrong-wire alarm and buzzer (firmware v8 and v7), early wires pushed back in and pulled again, auto-link after a reload, the coordinator undo (pull, word, penalty, finish), board sounds, and the demo.
- `python build_firmware.py` compiles the sketch for the Uno (`arduino:avr:uno`).
- Bench-test every board with the real page and a printed manual before the event.
