/* Cyber Breach · the 7 team manuals.
   This one file drives the game page (index.html) and the printed manuals
   (manuals.html / make_manuals.py). Edit here, then reprint.

   Board: Arduino Uno with 5 pull wires on D2, D4, D6, D8, D10 (a pin apart).
   Each manual uses 3 of them in order; the other 2 are that team's fake wires.
   Buzzer legs plug straight into D12 (+) and the GND next to D13 (-).

   order : the 3 pins to pull, in order. The 2 pins not listed are fakes.
   keys  : the 5-letter word to type after each pull (A-Z).
   final : the code the screen reveals when all 3 stages are cleared.   */
const TEAMS = [
  { manual: 1, order: [4, 2, 8],  keys: ['MANGO', 'PIXEL', 'GECKO'], final: 'TURBO' },
  { manual: 2, order: [10, 6, 2], keys: ['LLAMA', 'NACHO', 'BLIMP'], final: 'COMET' },
  { manual: 3, order: [6, 8, 4],  keys: ['PANDA', 'SQUID', 'WAFER'], final: 'BLAZE' },
  { manual: 4, order: [2, 10, 6], keys: ['ROBOT', 'FUDGE', 'TULIP'], final: 'LASER' },
  { manual: 5, order: [8, 4, 10], keys: ['OTTER', 'PIZZA', 'DONUT'], final: 'ORBIT' },
  { manual: 6, order: [6, 2, 10], keys: ['NINJA', 'CRUMB', 'HIPPO'], final: 'VIPER' },
  { manual: 7, order: [10, 8, 4], keys: ['JELLY', 'MOOSE', 'CANDY'], final: 'RADAR' },
];
const WIRE_PINS = [2, 4, 6, 8, 10];   // the five pull wires on every board, a pin apart
const BUZZER_PIN = 12;
const KEY_LEN = 5;
// Colour of each correct line once it is killed (screen + manuals): stage 1, 2, 3.
const STAGE_COLORS = ['#38e8ff', '#ffb938', '#ff5fd2'];
const STAGE_COLOR_NAMES = ['Cyan', 'Amber', 'Magenta'];

if (typeof module !== 'undefined') module.exports = { TEAMS, WIRE_PINS, BUZZER_PIN, KEY_LEN, STAGE_COLORS, STAGE_COLOR_NAMES };
