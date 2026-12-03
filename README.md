# STEMQUEST Round 3 — Cyber Breach

An **Arduino Uno** with five pull wires, named by the pin they sit in: **D2, D4, D6, D8, D10** (a pin apart). Each team's manual uses **3 of them in order**; the other 2 are that team's **fake wires**. Wire colours don't matter, and there are no LEDs. Everything visual is on the screen.

Each team gets a printed manual (1–7) giving the **3 wires to pull, in order** (fakes marked ✕), and the **5-letter word** to type after each one. Every manual has its own order and its own fakes.

- **Every pulled wire** severs its light on screen and opens the **key pop-up**, right wire or not. Nothing (screen or buzzer) tells the team which until they press Enter.
- Type the word. Typing and Backspace are free; nothing counts until **Enter**. Enter with fewer than 5 letters does nothing.
- Right wire + right word: the line is killed and glows in its stage colour (**1 cyan, 2 amber, 3 magenta**), and the next stage starts. After the last word the final code is revealed under **BREACH CONTAINED**.
- **+30 s** on Enter for a **fake wire**, for a right wire pulled **out of order**, or for a wrong 5-letter word on the right wire. The clock counts up; the lowest final time wins.

### When a wire is wrong

On Enter the pop-up says which kind it was and what to do, and the big line on the screen keeps saying it until the next pull:

- **Fake wire D6 · +30 s** — *"Leave D6 out. You are still on step 1: pull the wire your manual lists for step 1."* The light shows **Fake wire · +30 s**.
- **D2 out of order · +30 s** — *"Leave D2 out: its word is asked again when its step comes. Now pull the wire for step 1."* When that step comes, D2's pop-up opens by itself: *"D2 was pulled early · now step 2 — type the word for step 2."*

A wire pulled while a pop-up is open gets its own pop-up next.

## The board: 6 wires

![Wiring](circuit_diagram.svg)

| # | Wire | From | To |
|---|---|---|---|
| 1–5 | pull | D2, D4, D6, D8, D10 | breadboard GND rail |
| 6 | GND | a GND pin on the Uno's **power header** | breadboard GND rail |
| — | buzzer (no wire) | + leg straight into **D12** | − leg straight into the **GND** beside D13 (top header, two pins along: GND, D13, D12; bend the legs to fit) |

The buzzer sits in the Uno's own sockets so its current goes straight to GND and never through the rail the pull wires are read against (that shared rail caused wires to "pull themselves" while the buzzer sounded). A **passive** buzzer (open green PCB underneath) plays the sound effects properly; an active one (sealed underneath) plays them rougher. The firmware also ignores the wires while a sound plays.

Sense pins use `INPUT_PULLUP`: wire in = LOW, pulled = HIGH. They are never outputs, so a loose wire can't short anything. A wire pushed back in and pulled again is not counted twice (unless the coordinator undid that pull).

## Manuals

All 7 manuals live in **`teams.js`**: pull order, 3 words and final code for each. The game page and the manuals both read this one file.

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

When a board runs an older sketch, the button turns into **Update firmware**, and the link line shows the board's version (`fw v7` is current). **Update every board to v7**: it reads the 5 wires, plays the sounds on D12, and follows the coordinator's undo.

That's the only upload: team orders are sent over USB serial by the page, so the sketch is never edited per team. You can also type an order by hand in any serial monitor at 115200 baud, e.g. `SET:4,2,8`.

**Changed the sketch?** On a PC with the Arduino IDE 2.x installed, bump `FW_VERSION` in `trigger_controller.ino` and run `python build_firmware.py`. It compiles the sketch and rewrites `firmware/trigger_controller.hex` and `firmware/firmware.js`. Copy the folder again.

## Run a team

1. Open `index.html` in **Edge** (see above). Serving the folder (`python -m http.server 8000`, then `http://localhost:8000`) works the same way.
2. **First time on this PC only:** **Connect board** → pick the port. After that the page links the board **by itself** whenever the page opens, a manual is picked, or the board is plugged in (also after a USB drop). Close the Arduino Serial Monitor first.
3. Click the team's **manual number** (1–7). The hint reads "Board loaded with manual N". The page remembers the last manual after a reload.
4. Check the map: all five lights should be green. An unplugged wire shows **Not plugged in** and Start stays locked until it's back in.
5. Optional: tick **Short game · 2 stages** (fallback C in the event plan).
6. **Start clock** on the host signal.
7. At the minute-38 whistle press **Stop at whistle** (the pop-up has its own coordinator button). Finished teams freeze on their own. The page also ends the round on the board, so the next manual loads straight away.
8. Photograph the screen and copy the boxed line (stage times, wrong lines, wrong keys, final time) onto the scoresheet.
9. **Reset** (asks for confirmation) or pick the next team's manual.

**USB knocked out mid-round?** The clock freezes and a banner appears. Plug it back in: the page relinks on its own (or press **Reconnect board**), resends the manual's order, and the round resumes at the same stage and time. Wires pulled while unplugged show as "Out · unseen" with no penalty.

**Coordinator undo (something went wrong):** **double-click** **Undo · double-click** (beside Stop at whistle, and inside the pop-up as *Coordinator: undo*) to roll the round back **one step**. A single click only shows what a double-click would undo. Each double-click goes back one more step:

| Step undone | What happens |
|---|---|
| A pull (e.g. a wire knocked out by accident) | The pop-up closes, no penalty. The light says **Push back in**; once it's back in, it counts again when pulled. |
| A wrong wire or wrong word | The 30 s and the error count come off; the pop-up comes back. |
| An accepted word | The stage is reopened and its pop-up asks for the word again. |
| The finish or the whistle | The round runs again from where it was. |

The clock is never wound back, only penalties. The board is told the same state (`STATE`, firmware v7).

**Demo (no board):** pick a manual, press **Demo**, then **Start clock**, and click the lines on the map to pull them.

**Sound effects** (on the board's buzzer, and in the page unless **Sound off**):

| When | Sound |
|---|---|
| Start clock | two-note chirp |
| Each letter typed | short tick (the same for every letter, so it never gives the word away) |
| Enter on a fake wire or a wire pulled out of order | falling three-note "wrong pin" sound |
| Enter on a wrong word | two low buzzes |
| Right word | a rising note per letter, then a reward chime |
| Last word (breach contained) | victory tune |

A pull itself makes no board sound, so a wrong wire isn't given away before Enter.

**Transmission log:** it shows the raw board messages, which do reveal right and wrong wires. Keep it collapsed while teams play.

## Serial protocol

Wires are always named by pin number.

- PC → board: `SET:a,b,c` (3 different pins of 2,4,6,8,10; always accepted; ends any round), `RESET`, `START[:2|3]`, `ACK:n`, `RESUME:stages:accepted:waiting`, `STATE:stages:accepted:waiting:mask` (undo; mask = 5 × 1/0, wires already used), `SND:KEY|TRAP|WRONG|OK|WIN|START` (sound effect), `BUZZ` (= `SND:WRONG`)
- Board → PC: `READY`, `RESET`, `FW:n` (firmware version, after every `RESET`), `ORDER:a,b,c`, `WIRES:11111` (D2, D4, D6, D8, D10, 1 = plugged in; also sent mid-round when a wire goes back in), `READY_TO_START`, `STARTED:n`, `WIRE_OK:stage:pin`, `WRONG_WIRE:pin` (fake or out of order), `CODE_ACCEPTED:n`, `ALL_CLEAR`, `RESUMED:a:w`, `STATE_OK`, `ERROR:...`

## Tests

- `python simulate_round.py`: checks `teams.js` (7 unique orders, unique 5-letter words) and models the round rules: pop-up for every pull, fake and out-of-order wires revealed on Enter, key rules, early-wire promotion, short game, whistle. No installs needed.
- `python test_page.py` (needs `pip install playwright`; uses the installed Edge, or `--chrome`): opens the real `index.html` from disk against a simulated Uno and its bootloader. Covers the firmware upload at both bootloader speeds, the whistle and Reset recovery, the early-wire promotion, the wrong-wire messages, auto-link after a reload, the coordinator undo (pull, word, penalty, finish), board sounds, and the demo.
- `python build_firmware.py` compiles the sketch for the Uno (`arduino:avr:uno`).
- Bench-test every board with the real page and a printed manual before the event.
