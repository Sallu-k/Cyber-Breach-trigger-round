/* Cyber Breach · the 7 team manuals.
   This one file drives the game page (index.html) and the printed manuals
   (manuals.html / make_manuals.py). Edit here, then reprint.

   Board: Arduino Uno with 5 pull wires on D2, D4, D6, D8, D10 (a pin apart).
   Each manual uses 3 of them in order; the other 2 are that team's fake wires.
   Buzzer legs plug straight into D12 (+) and the GND next to D13 (-).

   order : the 3 pins to pull, in order. The 2 pins not listed are fakes.
   keys  : the 7-character code to type after each pull. Capital letters, digits and the
           symbols in KEY_CHARS; nothing that reads as a word. Letters are typed without
           Shift. Every code has one look-alike character (0/O, 1/I, 5/S, 2/Z, 8/B, U/V,
           M/N) and one code per manual has both of a pair. A backslash is written \\ here.
   final : the code the screen reveals when all 3 stages are cleared.   */
const TEAMS = [
  { manual: 1, order: [4, 2, 8],  keys: ['K7/O$4X', 'T9-W1JF', 'S\\5#P6:'], final: 'TURBO' },
  { manual: 2, order: [10, 6, 2], keys: ['R3%K;7U', 'W6G_C9B', 'O:7*0/4'], final: 'COMET' },
  { manual: 3, order: [6, 8, 4],  keys: ['J2+F\\3K', 'X4M&N6W', 'P-3!V;7'], final: 'BLAZE' },
  { manual: 4, order: [2, 10, 6], keys: ['G6?M_T9', 'I7#H1XJ', 'F/4K%8R'], final: 'LASER' },
  { manual: 5, order: [8, 4, 10], keys: ['V9U*J4T', 'C;3W-Z7', 'Y0!\\R:9'], final: 'ORBIT' },
  { manual: 6, order: [6, 2, 10], keys: ['H7N&D3X', 'T_2G/Z6', 'S9?J#C4'], final: 'VIPER' },
  { manual: 7, order: [10, 8, 4], keys: ['W3$X:I7', 'K5P\\T9H', 'B+8!R;3'], final: 'RADAR' },
];
const WIRE_PINS = [2, 4, 6, 8, 10];   // the five pull wires on every board, a pin apart
const BUZZER_PIN = 12;
const KEY_LEN = 7;
const KEY_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!$%&*?+-_#/\\;:';   // what the key box accepts
// Colour of each correct line once it is killed (screen + manuals): stage 1, 2, 3.
const STAGE_COLORS = ['#38e8ff', '#ffb938', '#ff5fd2'];
const STAGE_COLOR_NAMES = ['Cyan', 'Amber', 'Magenta'];

if (typeof module !== 'undefined') module.exports = { TEAMS, WIRE_PINS, BUZZER_PIN, KEY_LEN, KEY_CHARS, STAGE_COLORS, STAGE_COLOR_NAMES };
