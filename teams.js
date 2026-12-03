/* Cyber Breach · the 7 team manuals.
   This one file drives the game page (index.html) and the printed manuals
   (manuals.html / make_manuals.py). Edit here, then reprint.

   Board: Arduino Uno with 3 pull wires on D2, D4, D6 (no decoys). A wrong
   pull is a right wire pulled out of order.

   order : the 3 pins to pull, in order (a shuffle of D2, D4, D6).
           3 wires only have 6 orders, so with 7 teams one order repeats
           (manuals 1 and 7); their words differ.
   keys  : the 5-letter word to type after each pull (A-Z).
   final : the code the screen reveals when all 3 stages are cleared.   */
const TEAMS = [
  { manual: 1, order: [4, 2, 6], keys: ['MANGO', 'PIXEL', 'GECKO'], final: 'TURBO' },
  { manual: 2, order: [6, 4, 2], keys: ['LLAMA', 'NACHO', 'BLIMP'], final: 'COMET' },
  { manual: 3, order: [2, 6, 4], keys: ['PANDA', 'SQUID', 'WAFER'], final: 'BLAZE' },
  { manual: 4, order: [4, 6, 2], keys: ['ROBOT', 'FUDGE', 'TULIP'], final: 'LASER' },
  { manual: 5, order: [6, 2, 4], keys: ['OTTER', 'PIZZA', 'DONUT'], final: 'ORBIT' },
  { manual: 6, order: [2, 4, 6], keys: ['NINJA', 'CRUMB', 'HIPPO'], final: 'VIPER' },
  { manual: 7, order: [4, 2, 6], keys: ['JELLY', 'MOOSE', 'CANDY'], final: 'RADAR' },
];
const WIRE_PINS = [2, 4, 6];   // the three pull wires on every board, a pin apart
const BUZZER_PIN = 8;
const KEY_LEN = 5;
// Colour of each correct line once it is killed (screen + manuals): stage 1, 2, 3.
const STAGE_COLORS = ['#38e8ff', '#ffb938', '#ff5fd2'];
const STAGE_COLOR_NAMES = ['Cyan', 'Amber', 'Magenta'];

if (typeof module !== 'undefined') module.exports = { TEAMS, WIRE_PINS, BUZZER_PIN, KEY_LEN, STAGE_COLORS, STAGE_COLOR_NAMES };
