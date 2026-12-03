# STEMQUEST Round 3 — Cyber Breach

An **Arduino Uno** with three pull wires, named by the pin they sit in: **D2, D4, D6** (a pin apart). There are no decoys, wire colours don't matter, and there are no LEDs. Everything visual is on the screen.

Each team gets a printed manual (1–7) giving the **order to pull the 3 wires**, and the **5-letter word** to type after each one.

- **Every pulled wire** severs its light on screen and opens the **key pop-up**, in order or not. Nothing (screen or buzzer) tells the team which until they press Enter.
- Type the word. Typing and Backspace are free; nothing counts until **Enter**. Enter with fewer than 5 letters does nothing.
- Right wire + right word: the line is killed and glows in its stage colour (**1 cyan, 2 amber, 3 magenta**), and the next stage starts. After the last word the final code is revealed under **BREACH CONTAINED**.
- **+30 s** on Enter for a wire pulled **out of order**, or for a wrong 5-letter word on the right wire. The clock counts up; the lowest final time wins.
- A wire pulled early still has to be cleared: when its turn comes, its key pop-up returns (after the out-of-order pop-up has been answered, so nothing gives it away early).
- A wire pulled while a pop-up is open gets its own pop-up next.

## The board: 5 wires

![Wiring](circuit_diagram.svg)

| # | Wire | From | To |
|---|---|---|---|
| 1 | pull | D2 | breadboard GND rail |
| 2 | pull | D4 | breadboard GND rail |
| 3 | pull | D6 | breadboard GND rail |
| 4 | GND | Uno GND (header next to D13) | breadboard GND rail |
| 5 | buzzer | D8 | buzzer + (its − leg sits in the GND rail) |

7 boards × 5 = **35 of the 45 jumpers**, 10 spare.

**Buzzer:** a **passive** buzzer (open green PCB underneath) plays the sound effects properly; an active one (sealed underneath) plays them rougher. If the sound is harsh, or wires pop up on their own while it sounds, put a **100 Ω resistor** in place of the D8 jumper: a coil buzzer can pull more current than the pin should give, and that current lifts the shared GND rail. The firmware also ignores the wires while a sound plays.

Sense pins use `INPUT_PULLUP`: wire in = LOW, pulled = HIGH. They are never outputs, so a loose wire can't short anything. A wire pushed back in and pulled again is not counted twice.

## Manuals

All 7 manuals live in **`teams.js`**: pull order, 3 words and final code for each. The game page and the manuals both read this one file.

3 wires only have 6 possible orders, so with 7 teams **manuals 1 and 7 share a pull order** (their words and final codes differ). Don't seat those two teams side by side.

- `manuals/Manual_1.pdf` … `Manual_7.pdf`: one A4 page per team.
- `manuals/All_manuals_print.pdf`: all 7 in one file for printing.
- `manuals/Coordinator_answer_key.pdf`: every order, word and final code. **Keep away from teams.**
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

When a board runs an older sketch, the button turns into **Update firmware**, and the link line shows the board's version (`fw v5` is current). **Update every board to v5**: older sketches drive the buzzer in a way that can make every wire read as pulled at once.

That's the only upload: team orders are sent over USB serial by the page, so the sketch is never edited per team. You can also type an order by hand in any serial monitor at 115200 baud, e.g. `SET:4,2,6`.

**Changed the sketch?** On a PC with the Arduino IDE 2.x installed, bump `FW_VERSION` in `trigger_controller.ino` and run `python build_firmware.py`. It compiles the sketch and rewrites `firmware/trigger_controller.hex` and `firmware/firmware.js`. Copy the folder again.

## Run a team

1. Open `index.html` in **Chrome or Edge** (see above). Serving the folder (`python -m http.server 8000`, then `http://localhost:8000`) works the same way.
2. **Connect board** → pick the port. Close the Arduino Serial Monitor first.
3. Click the team's **manual number** (1–7). The hint reads "Board loaded with manual N". The page remembers the last manual after a reload.
4. Check the map: all three lights should be green. An unplugged wire shows **Not plugged in** and Start stays locked until it's back in.
5. Optional: tick **Short game · 2 stages** (fallback C in the event plan).
6. **Start clock** on the host signal.
7. At the minute-38 whistle press **Stop at whistle** (the pop-up has its own coordinator button). Finished teams freeze on their own. The page also ends the round on the board, so the next manual loads straight away.
8. Photograph the screen and copy the boxed line (stage times, wrong lines, wrong keys, final time) onto the scoresheet.
9. **Reset** (asks for confirmation) or pick the next team's manual.

**USB knocked out mid-round?** The clock freezes and a banner appears. Plug it back in and press **Reconnect board**: the page resends the manual's order and the round resumes at the same stage and time. Wires pulled while unplugged show as "Out · unseen" with no penalty.

**Demo (no board):** pick a manual, press **Demo**, then **Start clock**, and click the lines on the map to pull them.

**Sound effects** (on the board's buzzer, and in the page unless **Sound off**):

| When | Sound |
|---|---|
| Start clock | two-note chirp |
| Each letter typed | short tick (the same for every letter, so it never gives the word away) |
| Enter on a wire pulled out of order | falling three-note "wrong pin" sound |
| Enter on a wrong word | two low buzzes |
| Right word | a rising note per letter, then a reward chime |
| Last word (breach contained) | victory tune |

A pull itself makes no board sound, so an out-of-order wire isn't given away before Enter.

**Transmission log:** it shows the raw board messages, which do reveal right and wrong wires. Keep it collapsed while teams play.

## Serial protocol

Wires are always named by pin number.

- PC → board: `SET:a,b,c` (any order of 2,4,6; always accepted; ends any round), `RESET`, `START[:2|3]`, `ACK:n`, `RESUME:stages:accepted:waiting`, `SND:KEY|TRAP|WRONG|OK|WIN|START` (sound effect), `BUZZ` (= `SND:WRONG`)
- Board → PC: `READY`, `RESET`, `FW:n` (firmware version, after every `RESET`), `ORDER:a,b,c`, `WIRES:111` (D2, D4, D6, 1 = plugged in), `READY_TO_START`, `STARTED:n`, `WIRE_OK:stage:pin`, `WRONG_WIRE:pin` (out of order), `CODE_ACCEPTED:n`, `ALL_CLEAR`, `RESUMED:a:w`, `ERROR:...`

## Tests

- `python simulate_round.py`: checks `teams.js` (all 6 orders used, unique 5-letter words) and models the round rules: pop-up for every pull, out-of-order revealed on Enter, key rules, early-wire promotion, short game, whistle. No installs needed.
- `python test_page.py` (needs `pip install playwright`; uses the installed Edge, or `--chrome`): opens the real `index.html` from disk against a simulated Uno and its bootloader. Covers the firmware upload at both bootloader speeds, the whistle and Reset recovery on old and new firmware, the early-wire promotion, and the demo.
- `python build_firmware.py` compiles the sketch for the Uno (`arduino:avr:uno`).
- Bench-test every board with the real page and a printed manual before the event.
