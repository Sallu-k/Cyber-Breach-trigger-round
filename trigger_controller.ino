/* STEMQUEST Round 3 - Cyber Breach board controller
   Wires + buzzer only. Everything visual happens on the screen.

   BOARD: Arduino Uno + a small breadboard. 5 jumpers, no decoys.
   Pull wires (x3): D2, D4, D6 (a pin apart) -> the breadboard GND rail.
     Wires are named by the pin printed on the Uno; colour doesn't matter.
   GND (x1): the Uno's GND pin (next to D13) -> the breadboard GND rail.
   Buzzer (x1): D8 -> buzzer +. The buzzer's - leg sits in the GND rail.
     A PASSIVE buzzer (open PCB underneath) plays the tunes properly; an
     active one plays them rougher. A magnetic (coil) passive buzzer pulls
     a lot of current: put a 100 ohm resistor in place of the D8 jumper if
     the sound is harsh or wires misread while it plays.

   Sense pins use INPUT_PULLUP: wire in = LOW, wire pulled = HIGH.
   They are never outputs, so a loose wire can't short anything.

   Upload ONCE: from the game page (Firmware button, no Arduino IDE needed)
   or from the Arduino IDE (board "Arduino Uno"; a Nano works too). After editing this file,
   run `python build_firmware.py` so the page carries the new build.
   Each team's order arrives over serial from the game page
   (the coordinator clicks the manual number), or type it by hand in any
   serial monitor at 115200 baud, e.g.  SET:4,2,6

   Serial 115200, newline terminated. Wires are always named by pin number.
   PC -> board : SET:<pin>,<pin>,<pin>   this team's order (also resets)
                 RESET | START | START:<2|3> | ACK:<stage> | BUZZ
                 SND:<KEY|TRAP|WRONG|OK|WIN|START>   play a sound effect
                 RESUME:<stages>:<accepted>:<waiting 0|1>
   Board -> PC : READY, RESET, FW:<version>, ORDER:<pin>,<pin>,<pin>, WIRES:<3 x 1|0>,
                 READY_TO_START, STARTED:<stages>, WIRE_OK:<stage>:<pin>,
                 WRONG_WIRE:<pin>, CODE_ACCEPTED:<stage>, ALL_CLEAR,
                 RESUMED:<accepted>:<waiting>, ERROR:<reason>[:<detail>]
   Every pull opens a key pop-up on the page, right wire or not, so the
   board stays silent on a pull. Sounds: START tune on start, OK tune (one
   rising note per letter, then a reward chime) on an accepted key, WIN at
   the finish; the page asks for KEY (each typed letter), TRAP (wire out of
   order, on Enter) and WRONG (wrong word). BUZZ = WRONG, for older pages.
   Wires are not read while a sound plays, nor 100 ms after.
   WIRES lists D2, D4, D6 in order, 1 = plugged in. It is sent on reset, on
   resume, and whenever a wire changes while no round is running.
   A wrong wire is a right wire pulled out of order (there are no decoys).
   The PC owns the timer, penalties, keys and final code.
*/

#include <string.h>

const byte FW_VERSION = 5;     // bump on every change; the page shows it
const byte MAX_STAGES = 3;
const byte WIRE_COUNT = 3;
const byte SENSE_PINS[WIRE_COUNT] = {2, 4, 6};
const byte BUZZER_PIN = 8;
const unsigned long DEBOUNCE_MS = 80;     // a pull is permanent; brief contact flickers are ignored
const unsigned long SOUND_QUIET_MS = 100; // wires are not read while a sound plays, nor just after:
                                          // buzzer current through the shared GND rail can make
                                          // every wire read as pulled while it sounds

byte expectedPins[MAX_STAGES] = {4, 2, 6};   // Manual 1 until a SET arrives

bool stableOpen[WIRE_COUNT];
bool candidateOpen[WIRE_COUNT];
unsigned long candidateSince[WIRE_COUNT];
bool counted[WIRE_COUNT];      // already pulled this round: a re-pull is ignored
bool gameRunning = false;
bool waitingForAck = false;
bool roundUsed = false;
byte stageCount = MAX_STAGES;
byte stageIndex = 0;           // stages accepted so far
char inputLine[32];
byte inputLength = 0;
bool inputOverflow = false;

// ---------- sound: short tunes with tone(), never blocking the wire scan ----------
struct Note { unsigned int hz; unsigned int ms; };      // hz 0 = rest
const Note T_START[] = {{1319, 70}, {0, 40}, {1760, 120}};
const Note T_KEY[]   = {{2093, 15}};                                  // each typed letter: a tick
const Note T_TRAP[]  = {{392, 130}, {0, 50}, {262, 130}, {0, 50}, {131, 420}};   // wrong pin: falling
const Note T_WRONG[] = {{196, 150}, {0, 80}, {196, 260}};            // wrong word: two low buzzes
const Note T_OK[]    = {{1047, 70}, {1175, 70}, {1319, 70}, {1397, 70}, {1568, 70},  // a note per letter
                        {0, 60}, {2093, 110}, {2637, 260}};           // then the reward chime
const Note T_WIN[]   = {{1047, 130}, {1319, 130}, {1568, 130}, {2093, 230}, {0, 70},
                        {1568, 130}, {2093, 160}, {2637, 520}};

const Note *tune = 0;
byte tuneLen = 0, tuneAt = 0;
unsigned long noteEnds = 0, soundEndedAt = 0;
bool soundOn = false;

void startNote() {
  if (tune[tuneAt].hz) tone(BUZZER_PIN, tune[tuneAt].hz); else noTone(BUZZER_PIN);
  noteEnds = millis() + tune[tuneAt].ms;
}

void stopSound() {
  noTone(BUZZER_PIN);
  digitalWrite(BUZZER_PIN, LOW);
  if (soundOn) soundEndedAt = millis();
  soundOn = false;
}

void playTune(const Note *t, byte n, bool interrupt) {
  if (soundOn && !interrupt) return;            // a typing tick never cuts a tune short
  tune = t; tuneLen = n; tuneAt = 0; soundOn = true;
  startNote();
}
#define PLAY(t) playTune(t, sizeof(t) / sizeof(t[0]), true)

void serviceSound() {
  if (!soundOn || (long)(millis() - noteEnds) < 0) return;
  if (++tuneAt >= tuneLen) stopSound(); else startNote();
}

bool soundQuiet(unsigned long now) { return !soundOn && now - soundEndedAt >= SOUND_QUIET_MS; }

// ---------- wires ----------
bool wireOpen(byte i) { return digitalRead(SENSE_PINS[i]) == HIGH; }

byte wireIndex(byte pin) {
  for (byte i = 0; i < WIRE_COUNT; i++) if (SENSE_PINS[i] == pin) return i;
  return 255;
}

void primeWireReadings() {
  unsigned long now = millis();
  for (byte i = 0; i < WIRE_COUNT; i++) {
    bool open = wireOpen(i);
    stableOpen[i] = open;
    candidateOpen[i] = open;
    candidateSince[i] = now;
  }
}

void printWires() {
  Serial.print(F("WIRES:"));
  for (byte i = 0; i < WIRE_COUNT; i++) Serial.print(stableOpen[i] ? '0' : '1');
  Serial.println();
}

void printOrder() {
  Serial.print(F("ORDER:"));
  for (byte i = 0; i < MAX_STAGES; i++) {
    if (i) Serial.print(',');
    Serial.print(expectedPins[i]);
  }
  Serial.println();
}

// ---------- game ----------
void resetGame() {
  stopSound();
  gameRunning = false;
  waitingForAck = false;
  roundUsed = false;
  stageCount = MAX_STAGES;
  stageIndex = 0;
  primeWireReadings();
  Serial.println(F("RESET"));
  Serial.print(F("FW:"));
  Serial.println(FW_VERSION);
  printOrder();
  printWires();
  Serial.println(F("READY_TO_START"));
}

void startGame(byte stages) {
  if (gameRunning) { Serial.println(F("ERROR:ALREADY_RUNNING")); return; }
  if (roundUsed)   { Serial.println(F("ERROR:RESET_REQUIRED")); return; }
  for (byte i = 0; i < WIRE_COUNT; i++) {
    if (wireOpen(i)) {
      Serial.print(F("ERROR:WIRE_OPEN:"));
      Serial.println(SENSE_PINS[i]);
      return;
    }
  }
  stageCount = stages;
  primeWireReadings();
  for (byte i = 0; i < WIRE_COUNT; i++) counted[i] = false;
  gameRunning = true;
  roundUsed = true;
  Serial.print(F("STARTED:"));
  Serial.println(stageCount);
  PLAY(T_START);
}

void registerCorrectWire(byte pin) {
  waitingForAck = true;
  Serial.print(F("WIRE_OK:"));
  Serial.print(stageIndex + 1);
  Serial.print(':');
  Serial.println(pin);       // silent: the screen only reveals right/trap after Enter
}

// The next correct wire was already pulled early (and penalised then):
// ask for its key now, so one early mistake can't make the round impossible.
void promoteEarlyWire() {
  if (!gameRunning || waitingForAck || stageIndex >= stageCount) return;
  byte next = expectedPins[stageIndex];
  byte i = wireIndex(next);
  if (wireOpen(i)) {
    stableOpen[i] = true;
    counted[i] = true;
    registerCorrectWire(next);
  }
}

void onWireOpened(byte i) {
  if (counted[i]) return;       // pushed back in and pulled again: no new event
  counted[i] = true;
  byte pin = SENSE_PINS[i];
  if (!waitingForAck && stageIndex < stageCount && pin == expectedPins[stageIndex]) {
    registerCorrectWire(pin);
  } else {
    Serial.print(F("WRONG_WIRE:"));
    Serial.println(pin);       // silent too; the page sends BUZZ when the penalty lands
  }
}

void handleAck(byte stage) {
  // Repeated ACK for a stage already accepted (PC retry): confirm again.
  if (stage == stageIndex && !waitingForAck && stage >= 1) {
    Serial.print(F("CODE_ACCEPTED:"));
    Serial.println(stage);
    if (stageIndex >= stageCount) Serial.println(F("ALL_CLEAR"));
    return;
  }
  if (!gameRunning || !waitingForAck || stage != stageIndex + 1) {
    Serial.println(F("ERROR:ACK_NOT_EXPECTED"));
    return;
  }
  waitingForAck = false;
  stageIndex++;
  Serial.print(F("CODE_ACCEPTED:"));
  Serial.println(stage);
  if (stageIndex >= stageCount) {
    gameRunning = false;
    Serial.println(F("ALL_CLEAR"));
    PLAY(T_WIN);
    return;
  }
  PLAY(T_OK);
  promoteEarlyWire();
}

// Rebuild state after a USB reconnect (opening the port reboots the Uno).
// The page sends SET first, so the order is right again.
void resumeGame(byte stages, byte accepted, bool waiting) {
  if (stages < 2 || stages > MAX_STAGES || accepted >= stages) {
    Serial.println(F("ERROR:BAD_RESUME"));
    return;
  }
  stageCount = stages;
  stageIndex = accepted;
  waitingForAck = waiting;
  gameRunning = true;
  roundUsed = true;
  primeWireReadings();          // wires already out stay out, no new penalty
  for (byte i = 0; i < WIRE_COUNT; i++) counted[i] = stableOpen[i];
  Serial.print(F("RESUMED:"));
  Serial.print(stageIndex);
  Serial.print(':');
  Serial.println(waitingForAck ? 1 : 0);
  printWires();
  promoteEarlyWire();
}

// SET:a,b,c  the three wire pins D2, D4, D6 in any order. Always ends any round
// (a round stopped at the whistle is still running here), then resets.
void setOrder(const char *list) {
  byte pins[MAX_STAGES];
  for (byte i = 0; i < MAX_STAGES; i++) {
    byte pin = (byte)(list[i * 2] - '0');
    char sep = list[i * 2 + 1];
    bool sepOk = (i == MAX_STAGES - 1) ? sep == '\0' : sep == ',';
    bool dup = false;
    for (byte j = 0; j < i; j++) if (pins[j] == pin) dup = true;
    if (wireIndex(pin) == 255 || dup || !sepOk) { Serial.println(F("ERROR:BAD_ORDER")); return; }
    pins[i] = pin;
  }
  for (byte i = 0; i < MAX_STAGES; i++) expectedPins[i] = pins[i];
  resetGame();
}

void checkWires() {
  unsigned long now = millis();
  if (!soundQuiet(now)) {
    // Hold every wire at its last steady state while the buzzer runs. A wire really pulled
    // during a beep still reads open afterwards and is counted then.
    for (byte i = 0; i < WIRE_COUNT; i++) { candidateOpen[i] = stableOpen[i]; candidateSince[i] = now; }
    return;
  }
  bool changed = false;
  for (byte i = 0; i < WIRE_COUNT; i++) {
    bool rawOpen = wireOpen(i);
    if (rawOpen != candidateOpen[i]) {
      candidateOpen[i] = rawOpen;
      candidateSince[i] = now;
    }
    if (candidateOpen[i] != stableOpen[i] && now - candidateSince[i] >= DEBOUNCE_MS) {
      stableOpen[i] = candidateOpen[i];
      if (gameRunning) { if (stableOpen[i]) onWireOpened(i); }
      else changed = true;
    }
  }
  if (changed) printWires();     // setup view: which wires are plugged in
}

// ---------- serial ----------
void handleCommand(char *line) {
  while (*line == ' ' || *line == '\t') line++;
  size_t length = strlen(line);
  while (length > 0 && (line[length - 1] == ' ' || line[length - 1] == '\t')) line[--length] = '\0';
  if (length == 0) return;

  if (strcasecmp(line, "START") == 0) {
    startGame(MAX_STAGES);
  } else if (length == 7 && strncasecmp(line, "START:", 6) == 0 && (line[6] == '2' || line[6] == '3')) {
    startGame((byte)(line[6] - '0'));
  } else if (strncasecmp(line, "SET:", 4) == 0) {
    setOrder(line + 4);
  } else if (strcasecmp(line, "RESET") == 0) {
    resetGame();
  } else if (strcasecmp(line, "BUZZ") == 0 || strcasecmp(line, "SND:WRONG") == 0) {
    PLAY(T_WRONG);
  } else if (strcasecmp(line, "SND:TRAP") == 0) {
    PLAY(T_TRAP);
  } else if (strcasecmp(line, "SND:KEY") == 0) {
    playTune(T_KEY, 1, false);
  } else if (strcasecmp(line, "SND:OK") == 0) {
    PLAY(T_OK);
  } else if (strcasecmp(line, "SND:WIN") == 0) {
    PLAY(T_WIN);
  } else if (strcasecmp(line, "SND:START") == 0) {
    PLAY(T_START);
  } else if (length == 5 && strncasecmp(line, "ACK:", 4) == 0 && line[4] >= '1' && line[4] <= '3') {
    handleAck((byte)(line[4] - '0'));
  } else if (length == 12 && strncasecmp(line, "RESUME:", 7) == 0 &&
             line[8] == ':' && line[10] == ':' &&
             line[7] >= '2' && line[7] <= '3' && line[9] >= '0' && line[9] <= '2' &&
             (line[11] == '0' || line[11] == '1')) {
    resumeGame((byte)(line[7] - '0'), (byte)(line[9] - '0'), line[11] == '1');
  } else {
    Serial.println(F("ERROR:UNKNOWN_COMMAND"));
  }
}

void readSerial() {
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (inputOverflow) Serial.println(F("ERROR:LINE_TOO_LONG"));
      else if (inputLength > 0) {
        inputLine[inputLength] = '\0';
        handleCommand(inputLine);
      }
      inputLength = 0;
      inputOverflow = false;
    } else if (!inputOverflow) {
      if (inputLength < sizeof(inputLine) - 1) inputLine[inputLength++] = c;
      else { inputOverflow = true; inputLength = 0; }
    }
  }
}

void setup() {
  Serial.begin(115200);
  for (byte i = 0; i < WIRE_COUNT; i++) pinMode(SENSE_PINS[i], INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  stopSound();
  Serial.println(F("READY"));
  resetGame();
}

void loop() {
  readSerial();
  checkWires();
  serviceSound();
}
