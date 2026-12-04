# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary users are three-person teams playing the STEMQUEST Round 3 challenge at a laptop beside their wire board. One organizer may use the browser demo without hardware. The organizer audience is inferred from the demo workflow in the existing page.

## Product Purpose

The Cyber Breach interface runs the PC portion of a timed team challenge. It starts and displays the score timer, reacts to wire events from an Arduino, asks for stage words from the team's manual, applies penalties, and reveals the final code after all stages are accepted.

## Positioning

The challenge's defining mechanic is a one-way communication handoff among three players with different constraints: a mute player interprets the manual, a deaf player relays gestures verbally, and a blindfolded player operates the wire board and enters words.

## Operating Context

The game runs on a PC beside an Arduino Uno that has only wires and a buzzer: 5 pull wires from D2, D4, D6, D8 and D10 (a pin apart) into a breadboard GND rail, 1 wire from a power-header GND to that rail, and a buzzer plugged straight into D12 and GND (6 jumpers). Each manual uses 3 wires in order; the other 2 are that team's fakes. There are no LEDs, so everything visual happens on screen. Teams identify wires by the pin names printed on the Arduino, not by colour. Each of the 7 teams has its own printed manual (1–7) with its own order of 3 pins (the other 2 are its fakes) and its own three 5-letter words. The coordinator clicks the team's manual number on the page, which sends that order to the board over USB serial (`SET:a,b,c`); the sketch is uploaded once, from the page itself (Firmware button, STK500 over Web Serial, no Arduino IDE), and never edited per team. The page must never reveal which line is next. A wrong pull (a fake wire, or a right wire out of order) is shown at once: the board buzzes, the screen flashes a wrong-wire alarm, 30 s is added, and the screen says plainly what was wrong and what to do next; there is no pop-up for it. A wire pulled out of order must be pushed back in and pulled again in its turn. The board links by itself once its port was picked once, and the coordinator can undo one step at a time with a double-click. The uploaded event-plan PDF is older than these mechanics and must not override them.

## Capabilities and Constraints

- The browser owns the timer, key validation, penalties and final-code display. The board reports wire events and which wires are plugged in.
- Each wire has a light on screen. The right wire plays a severing moment and opens a key pop-up. A wrong wire buzzes on the board and raises the wrong-wire alarm on screen at once, with -30 s and no pop-up.
- In the pop-up, typing is free and Backspace works; only Enter registers. Enter with fewer than 7 characters is ignored without penalty. The codes are 7 characters of capital letters, digits and symbols, with look-alike characters on purpose; letters need no Shift. On Enter, a wrong word adds 30 s; the right word kills the line in its stage colour (cyan, amber, magenta).
- All 7 manuals (orders, words, final codes) live in `teams.js`, which drives both the page and the printed PDFs (`node make_manuals.js`).
- The clock counts down from a coordinator-set limit (default 20 minutes) to the server crash; penalties come off it, and the team with the most time left wins. At zero the round continues in overtime, shown as negative time, so late teams can still be ranked.
- A short game (2 stages) and a whistle stop support the event plan's fallbacks. A USB drop freezes the clock and the round resumes on reconnect.
- A no-hardware demo is available in the page.
- The folder is self-contained: copied to any PC, `index.html` opened from disk in Chrome or Edge runs the game and uploads the bundled firmware (`firmware/firmware.js`, built by `build_firmware.py`). No installs, no network.
- Web Serial requires Chrome or Edge; `file://` and localhost both qualify as secure contexts.

## Brand Commitments

The user supplied the STEMQUEST event poster as the identity reference, then specified the game screen's palette: black and green as the main colors, with white and purple as secondary accents. The event is named Cyber Breach. Keep the cyber details restrained and the controls readable.

## Evidence on Hand

- User-supplied STEMQUEST event poster image in the conversation.
- Current page: `index.html`.
- Current board controller: `trigger_controller.ino`.
- Wiring illustration: `circuit_diagram.svg`.
- Team manuals: `teams.js`, printed to `manuals/` by `make_manuals.js`.
- `Round 3 - Bomb Defusal Event Plan.pdf` is present but describes an earlier version of the game.

## Product Principles

- Make the next action obvious to a team under time pressure.
- Keep stage progression tied to the manual word check.
- Make penalties and timer values easy to read and record.
- Keep the real Arduino flow and no-hardware demo available.
- Keep the interface and hardware configuration synchronized.

## Accessibility & Inclusion

The three constrained player roles are explicit game mechanics: mute, deaf, and blindfolded. The PC display should remain readable and controls keyboard-accessible for the blindfolded player receiving spoken instructions.
