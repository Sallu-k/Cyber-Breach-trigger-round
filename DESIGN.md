---
name: Cyber Breach
description: A live classified incident report whose redactions the team lifts, one accepted key at a time.
colors:
  ground: "#030604"
  file-sheet: "#080f0a"
  dock-sheet: "#0c1610"
  rule: "#1c2b21"
  rule-strong: "#2c4535"
  ink: "#eef4ef"
  ink-2: "#a3b5a7"
  ink-3: "#71857a"
  phosphor: "#4af08c"
  phosphor-hi: "#8dffb9"
  active-purple: "#b88dff"
  active-purple-deep: "#1d1430"
  redaction-bar: "#dfe9e1"
  ink-on-phosphor: "#02130a"
  ink-on-paper: "#040705"
typography:
  display:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "clamp(5rem, min(11.5vw, 21vh), 11rem)"
    fontWeight: 800
    lineHeight: 0.8
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  headline:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "clamp(2.5rem, 5.2vw, 4.6rem)"
    fontWeight: 800
    lineHeight: 0.86
    letterSpacing: "-0.012em"
  final-code:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "clamp(3.2rem, 6.8vw, 5rem)"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.32em"
  title:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "clamp(1.7rem, 3vw, 2.5rem)"
    fontWeight: 800
    lineHeight: 1.02
    letterSpacing: "0.005em"
  section-title:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "1.55rem"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "0.02em"
  body:
    fontFamily: "Barlow Condensed, Bahnschrift SemiCondensed, Arial Narrow, sans-serif"
    fontSize: "17px"
    fontWeight: 500
    lineHeight: 1.45
    letterSpacing: "0.01em"
  key-entry:
    fontFamily: "JetBrains Mono, Consolas, ui-monospace, monospace"
    fontSize: "clamp(2rem, 4vw, 3rem)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.42em"
  redacted-word:
    fontFamily: "JetBrains Mono, Consolas, ui-monospace, monospace"
    fontSize: "1.55rem"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.24em"
  data:
    fontFamily: "JetBrains Mono, Consolas, ui-monospace, monospace"
    fontSize: "1.35rem"
    fontWeight: 700
    lineHeight: 1
    fontFeature: "tnum"
  label:
    fontFamily: "JetBrains Mono, Consolas, ui-monospace, monospace"
    fontSize: "0.72rem"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "0.14em"
rounded:
  none: "0"
  lamp: "50%"
spacing:
  page: "clamp(10px, 2.2vw, 28px)"
  panel: "clamp(20px, 2.6vw, 34px)"
  xs: "8px"
  sm: "14px"
  md: "22px"
  file-max: "1320px"
components:
  button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "11px 16px"
  button-hover:
    textColor: "{colors.phosphor-hi}"
  button-primary:
    backgroundColor: "{colors.phosphor}"
    textColor: "{colors.ink-on-phosphor}"
    rounded: "{rounded.none}"
    padding: "11px 16px"
  button-primary-hover:
    backgroundColor: "{colors.phosphor-hi}"
    textColor: "{colors.ink-on-phosphor}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink-2}"
    padding: "11px 16px"
  button-whistle:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    padding: "11px 16px"
  button-whistle-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.ink-on-paper}"
  key-dock:
    backgroundColor: "{colors.dock-sheet}"
    textColor: "{colors.ink}"
    typography: "{typography.key-entry}"
    rounded: "{rounded.none}"
  key-dock-armed:
    backgroundColor: "{colors.active-purple-deep}"
    textColor: "{colors.active-purple}"
  ledger-row-live:
    backgroundColor: "{colors.active-purple-deep}"
    textColor: "{colors.active-purple}"
    padding: "15px 10px 15px 0"
  redaction-bar:
    backgroundColor: "{colors.redaction-bar}"
    textColor: "{colors.ink}"
    typography: "{typography.redacted-word}"
    height: "2rem"
  report-final-cell:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.ink-on-paper}"
    typography: "{typography.data}"
    padding: "10px 16px"
  terminal-tile:
    backgroundColor: "transparent"
    textColor: "{colors.ink-2}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "10px 10px 9px"
---

# Design System: Cyber Breach

## Overview

**Creative North Star: "Cut the Lines, Lift the Redaction"**

The screen is an intrusion-response file on black stock. Its hero is the **breach map**: five live attack lines (D2, D4, D6, D8, D10) drop from an intruder core, each ending in its own glowing light. Data visibly flows up every live line. Pulling the right wire severs its line: the light flares, the line breaks, and a purple key pop-up takes over the screen. A wrong wire (a fake, or one out of order) raises a white WRONG WIRE alarm over the whole screen at once, with the board's buzzer and -30 s, and no pop-up. The right 5-letter word kills the line in its stage colour (cyan, amber, magenta): sparks and a burst ring in that colour, the pop-up cells turn that colour one by one, a core shield breaks, and the stage key's redaction bar scans away. A wrong wire glitches its light white and leaves an ✕; one pulled out of order asks to be pushed back in. When the last key lands, every remaining line goes dead, the core reads INTRUDER LOCKED OUT, the final code is unredacted and a CONTAINED stamp lands over it.

There are no LEDs on the hardware; every visual signal is on screen. Motion is always on (user decision): hex-traffic canvas, sweep beam, flowing lines, spinning light rings, clock colon. The sweep stops on finished and stopped screens so judges' photographs are clean.

**Key Characteristics:**
- One bordered file on a black ground, divided by 1px rules into named fields
- Five per-line lights that change state with a one-shot moment (sever, trap) and a lasting state
- A modal key pop-up with seven character cells; typing is free, only Enter registers
- Purple only on what is in play now (the cut line waiting for a key, the pop-up, the live stage card)
- Green for live, cleared and primary action; white for errors and alarms; never red

## Colors

### Primary
- **Phosphor Green** (`phosphor`): live lines and lights, the running clock, core shields, primary buttons, focus outlines.
- **Stage colours** (in `teams.js`): stage 1 cyan `#38e8ff`, stage 2 amber `#ffb938`, stage 3 magenta `#ff5fd2`. Used only for a killed line (ring, check, pin name, line), its stage card, its broken core shield and the granted pop-up, and on the printed manual's step boxes. They are the reward colours.
- **Phosphor Highlight** (`phosphor-hi`): light cores, sparks and burst rings, the redaction-lift edge, the revealed final code, granted pop-up letters.

### Secondary
- **Active Purple** (`active-purple`): the pop-up border, kicker, current-cell caret; the cut-and-waiting line's ring and label; the live stage card; the live directive.
- **Active Purple Deep** (`active-purple-deep`): wash behind the live stage card.

### Neutral
Ground, file sheet, dock sheet, rule, strong rule, ink, ink-2, ink-3, redaction bar, as in the token list above. Ink doubles as the alarm colour: penalty slab, trap ✕, lost-link lamp, paused banner, wrong-key cells.

### Named Rules
**The Live Leg Rule.** Purple marks the active step and nothing else. If no key is pending and no stage is live, no purple is on screen.

**The White Alarm Rule.** Errors are white ink, never red: the -30 s slab (fixed at the top of the viewport so it shows over the pop-up), the trap glitch, the wrong-key cell flash.

## Typography

Barlow Condensed 500/700/800 for headlines, the clock, pin names (D2…D6) and the pop-up title. JetBrains Mono for every label, typed letter, time and count. Both self-hosted from `fonts/`.

- **Display:** the breach clock, 800, clamp(5rem, min(11.5vw, 21vh), 11rem).
- **Pop-up characters:** mono 800, clamp(1.7rem, 5vw, 3.7rem), one per cell; the cursor is a standing caret, never an underline (an underline would read as a typed underscore).
- **Pin names:** condensed 800, clamp(1.8rem, 3vw, 2.5rem) under each light.
- **Labels:** mono 700, 0.66–0.74rem, tracked 0.12–0.16em, uppercase.

## Layout

A single file container, max 1360px. Desktop grid (1.32fr / 1fr): head; team-manual strip (buttons 1–7); optional link-lost banner; breach map (left) beside the clock column (right, spanning two rows); stage keys and final code under the map; transmission log across the bottom. Below 960px it becomes one column: head, manual strip, banner, clock, map, stages, log. On short laptop screens vertical padding compresses so the whole file fits in the first viewport.

## Components

### Team Manual Strip
Seven square buttons; the picked one fills green. A hint names what the board holds ("Board loaded with manual 4"). Locked while a round is running or paused.

### Breach Map
An intruder-core bar (title, live-line count, three shields, access %) and five line columns (one per pull wire). Each column: a 4px line with an upward dash flow, a 74px light (dashed spinning ring, inner ring, glowing core dot), the pin name, and a status label.
- **States:** offline / armed (slow flow) / live (full flow) / unplugged (blinking white ring, "Not plugged in") / cut-wait (purple fast ring, same for right and trap) / cut-ok (stage-colour glowing ring + check, "Killed · stage N") / cut-bad (white ring + ✕, pin struck through) / cut-out (dim) / dead (after the win).
- **Moments:** sever on a right pull (light flares 1.4×, white burst, line breaks), kill on a right key (stage-colour burst and 8 sparks) and trap the moment a wrong wire comes out (glitch with invert steps, white burst, plus the full-screen alarm: white frame flashing three times, a white slab reading WRONG WIRE with what to do under it, the page jolting; 2.8 s).
- In demo mode the lines are buttons.

### Key Pop-up
Fixed overlay with scanlines. Panel: purple border and corner brackets, kicker ("Line D4 cut · Stage 1 of 3"), title "Enter breach key", seven character cells over an invisible real input (works with mobile keyboards), a hint with <kbd>Backspace</kbd>/<kbd>Enter</kbd>, a feedback line, Transmit, and a coordinator whistle button.
- Opens only for the right wire of the current step. A wrong wire pulled while it is open is charged at once and named in its feedback line.
- Fewer than 7 characters + Enter: feedback only, no penalty.
- Right wire, wrong word: panel shakes, cells flash white, -30 s, stays open.
- Right word: cells turn the stage colour with a 70ms stagger, "Access line killed", closes after ~1s.

### Stage Keys and Final Code
Three cards (01–03) with the line name once cut, a redaction bar that lifts on acceptance, and the cleared time. Then the final-code bar and the CONTAINED / TIME CALLED stamp.

### Wrong-pull feedback and coordinator undo
The moment a wrong wire comes out, the alarm slab shows **Wrong wire** in display type and, in mono, which kind it was (**D6 is a fake wire** or **D2 is out of order**) and what to do next. It stays up 2.8 s. The directive keeps the same message (white, not purple) until the next pull. A fake's light reads **Fake wire · -30 s**, an early one **Too early · push back in** until the wire is back in; if its step comes while it is still out, the directive reads **Step 2: push D2 back in**.

**Undo · double-click** sits beside Stop at whistle (and inside the pop-up as *Coordinator: undo · double-click*), ghost style, shown only when there is a step to undo. A single click turns its label into *Double-click: undo …* for 3 s. A wire whose pull was undone shows **Push back in** under its light.

### Firmware Dialog
Coordinator setup, opened from **Firmware** in the head (it reads **Update firmware** with a white border when the linked board reports an older version). Same panel shape as the key pop-up but **green** border, brackets and kicker: it is setup, not the step in play, so it never uses purple. Two source tiles (bundled firmware / a .hex file; the picked one gets the green-deep wash), a bootloader select, a thin green progress bar (white on failure) and one status line. Only openable while no round is running.

### Clock Column
Breach clock counting down from the set limit (green; below zero it turns white, blinks and reads -MM:SS as overtime, with a "Server down" slab once), tally (elapsed, penalty, wrong wires, wrong codes), directive, sub-directive, the boxed scoresheet line at the end (time left at stage 1–3, wrong wires, wrong codes, time left or overtime), Start / Stop at whistle, the clock-length field, Short game.

## Do's and Don'ts

### Do:
- **Do** give every wire event a visible moment on its own light.
- **Do** keep purple to the step in play, and alarms white.
- **Do** keep scoring numbers and typed letters in mono.
- **Do** keep the ambient motion on, and stop the sweep at rest.

### Don't:
- **Don't** reveal which line is next; a line's name appears in the stage cards only after its key is accepted. A wrong pull is announced at once.
- **Don't** count a keystroke as an attempt; only Enter on a full 7-character code can cost time.
- **Don't** use red, or add shadows beyond the file shadow and the pop-up panel.
