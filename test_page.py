"""Browser test of index.html against a simulated Arduino Uno (optional, for developers).

    pip install playwright
    python test_page.py            # uses the installed Edge, or Chrome with --chrome

The page is opened from disk (file://), the way a copied folder is used. A fake
navigator.serial stands in for the USB port. Behind it runs a JS copy of
trigger_controller.ino (old v1 behaviour or the current one) and of the Uno's
STK500 bootloader, so the firmware uploader writes and verifies real pages.
"""

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
PAGE_URL = (HERE / "index.html").as_uri()
CHANNEL = "chrome" if "--chrome" in sys.argv else "msedge"

FAKE_BOARD = r"""
(() => {
  const enc = new TextEncoder();
  const PINS = [2, 4, 6, 8, 10];
  const B = window.__board = {
    fw: 1, bootBaud: 115200, wires: [1, 1, 1, 1, 1], order: [4, 2, 8], flash: new Uint8Array(32768).fill(255),
    flashed: false, buzz: 0, sounds: [], states: [], mode: 'off', port: null, line: '', stk: [], bootTimer: null,
    // ---------- app: JS copy of trigger_controller.ino ----------
    println(s) { if (this.mode === 'app' && this.port) this.port.emit(enc.encode(s + '\n')); },
    resetGame() {
      Object.assign(this, {running: false, waiting: false, used: false, stages: 3, idx: 0, counted: new Set()});
      this.println('RESET'); if (this.fw >= 2) this.println('FW:' + this.fw);
      this.println('ORDER:' + this.order.join(',')); this.println('WIRES:' + this.wires.join('')); this.println('READY_TO_START');
    },
    // ghost = the buzzer makes plugged-in wires read as out (v7 read them while it played)
    promote() {
      if (!this.running || this.waiting || this.idx >= this.stages) return;
      const next = this.order[this.idx];
      if (!this.wires[PINS.indexOf(next)] || this.ghost) { this.counted.add(next); this.waiting = true; this.println(`WIRE_OK:${this.idx + 1}:${next}`); }
    },
    command(c) {
      let m;
      if (c === 'RESET') this.resetGame();
      else if (c === 'BUZZ') this.buzz++;
      else if (this.fw >= 5 && /^SND:(KEY|TRAP|WRONG|OK|WIN|START)$/.test(c)) this.sounds.push(c.slice(4));
      else if (this.fw >= 7 && (m = /^STATE:([23]):(\d):([01]):([01]{5})$/.exec(c))) {
        Object.assign(this, {stages: +m[1], idx: +m[2], waiting: m[3] === '1', running: true, used: true,
          counted: new Set(PINS.filter((p, i) => m[4][i] === '1'))});
        this.states.push(c); this.sounds.push('STOP'); this.println('STATE_OK'); this.println('WIRES:' + this.wires.join(''));
      }
      else if ((m = /^RESUME:([23]):([012]):([01])$/.exec(c))) {      // after a USB reconnect
        Object.assign(this, {stages: +m[1], idx: +m[2], waiting: m[3] === '1', running: true, used: true,
          counted: new Set(PINS.filter((p, i) => !this.wires[i]))});
        this.println(`RESUMED:${this.idx}:${this.waiting ? 1 : 0}`); this.println('WIRES:' + this.wires.join(''));
        if (this.fw < 8) this.promote();
      }
      else if ((m = /^SET:(\d+),(\d+),(\d+)$/.exec(c))) {
        if (this.fw < 2 && this.running) return this.println('ERROR:BUSY');
        this.order = m.slice(1).map(Number); this.resetGame();
      } else if ((m = /^START(?::([23]))?$/.exec(c))) {
        if (this.running) return this.println('ERROR:ALREADY_RUNNING');
        if (this.used) return this.println('ERROR:RESET_REQUIRED');
        const out = PINS.find((p, i) => !this.wires[i]);
        if (out) return this.println('ERROR:WIRE_OPEN:' + out);
        Object.assign(this, {stages: +(m[1] || 3), running: true, used: true, counted: new Set()});
        this.println('STARTED:' + this.stages);
      } else if ((m = /^ACK:([123])$/.exec(c))) {
        const st = +m[1];
        if (st === this.idx && !this.waiting && st >= 1) { this.println('CODE_ACCEPTED:' + st); return; }
        if (!this.running || !this.waiting || st !== this.idx + 1) return this.println('ERROR:ACK_NOT_EXPECTED');
        this.waiting = false; this.idx++; this.println('CODE_ACCEPTED:' + st);
        if (this.idx >= this.stages) { this.running = false; this.println('ALL_CLEAR'); return; }
        if (this.fw < 8) this.promote();          // v8: an early wire must be pulled again
      } else this.println('ERROR:UNKNOWN_COMMAND');
    },
    pull(pin) {
      const i = PINS.indexOf(pin); if (!this.wires[i]) return; this.wires[i] = 0;
      if (!this.running) return this.println('WIRES:' + this.wires.join(''));
      if (this.counted.has(pin)) return;
      this.counted.add(pin);
      if (!this.waiting && this.idx < this.stages && pin === this.order[this.idx]) { this.waiting = true; this.println(`WIRE_OK:${this.idx + 1}:${pin}`); }
      else { this.println('WRONG_WIRE:' + pin); if (this.fw >= 8) this.sounds.push('TRAP'); }   // v8 buzzes by itself
    },
    // A touch wiggles the jumper: the board reports a pull but the wire is still in.
    flick(pin) {
      if (!this.running || this.counted.has(pin)) return;
      this.counted.add(pin);
      if (!this.waiting && this.idx < this.stages && pin === this.order[this.idx]) { this.waiting = true; this.println(`WIRE_OK:${this.idx + 1}:${pin}`); }
      else this.println('WRONG_WIRE:' + pin);
    },
    plug(pin) {
      this.wires[PINS.indexOf(pin)] = 1;
      const s = this.order.indexOf(pin);              // v8: a wire still to be played counts again
      if (this.fw >= 8 && this.running && s >= this.idx && s < this.stages && !(s === this.idx && this.waiting)) this.counted.delete(pin);
      this.println('WIRES:' + this.wires.join(''));
    },
    // ---------- reset: bootloader window, then the app boots ----------
    reboot() {
      clearTimeout(this.bootTimer); this.mode = 'boot'; this.stk = [];
      this.bootTimer = setTimeout(() => this.startApp(), 700);
    },
    startApp() { clearTimeout(this.bootTimer); this.mode = 'app'; this.line = ''; this.println('READY'); this.resetGame(); },
    // ---------- STK500v1 bootloader ----------
    stkByte(x) {
      if (this.port.baud !== this.bootBaud) return;      // wrong speed: bootloader hears noise
      const s = this.stk; s.push(x);
      const need = {0x30: 2, 0x75: 2, 0x50: 2, 0x51: 2, 0x55: 4, 0x74: 5}[s[0]] ?? (s[0] === 0x64 ? (s.length >= 3 ? 5 + ((s[1] << 8) | s[2]) : 99) : 2);
      if (s.length < need) return;
      this.stk = [];
      if (s[s.length - 1] !== 0x20) return;
      clearTimeout(this.bootTimer); this.bootTimer = setTimeout(() => this.startApp(), 1000);   // optiboot watchdog
      const ok = (data = []) => this.port.emit(Uint8Array.from([0x14, ...data, 0x10]));
      switch (s[0]) {
        case 0x30: case 0x50: ok(); break;
        case 0x75: ok([0x1E, 0x95, 0x0F]); break;
        case 0x55: this.addr = ((s[2] << 8) | s[1]) * 2; ok(); break;
        case 0x64: this.flash.set(s.slice(4, s.length - 1), this.addr); ok(); break;
        case 0x74: ok(Array.from(this.flash.subarray(this.addr, this.addr + ((s[1] << 8) | s[2])))); break;
        case 0x51: ok(); this.flashed = true; this.fw = typeof FIRMWARE !== 'undefined' ? FIRMWARE.version : 2; clearTimeout(this.bootTimer); this.bootTimer = setTimeout(() => this.startApp(), 30); break;
      }
    },
    rx(bytes) {
      for (const x of bytes) {
        if (this.mode === 'boot') this.stkByte(x);
        else if (this.mode === 'app') {
          if (this.port.baud !== 115200) continue;
          const ch = String.fromCharCode(x);
          if (ch === '\n' || ch === '\r') { const l = this.line.trim(); this.line = ''; if (l) this.command(l); }
          else this.line += ch;
        }
      }
    },
  };
  class FakePort {
    async open({baudRate}) {
      if (this.isOpen) throw new DOMException('Failed to open serial port.', 'InvalidStateError');
      this.isOpen = true; this.baud = baudRate; this.dtr = true;
      this.readable = new ReadableStream({start: c => { this.ctl = c; }});
      this.writable = new WritableStream({write: chunk => B.rx(chunk)});
      B.port = this; B.reboot();                           // opening the port asserts DTR: the board resets
    }
    emit(bytes) { if (this.isOpen) try { this.ctl.enqueue(bytes); } catch (_) {} }
    async setSignals({dataTerminalReady}) { if (this.dtr === false && dataTerminalReady) B.reboot(); this.dtr = dataTerminalReady; }
    async close() { this.isOpen = false; try { this.ctl.close(); } catch (_) {} B.port = null; }
    getInfo() { return {usbVendorId: 0x1a86, usbProductId: 0x7523}; }
  }
  const port = new FakePort();
  // Like a real browser: getPorts() only returns a port after it was picked once (remembered across reloads).
  const granted = () => { try { return sessionStorage.getItem('__granted') === '1'; } catch (_) { return false; } };
  const listeners = [];
  Object.defineProperty(navigator, 'serial', {value: {
    requestPort: async () => { try { sessionStorage.setItem('__granted', '1'); } catch (_) {} return port; },
    getPorts: async () => granted() ? [port] : [],
    addEventListener: (type, fn) => { if (type === 'connect') listeners.push(fn); },
  }});
  B.plugIn = () => listeners.forEach(fn => fn({target: port}));   // the board's USB cable plugged in
})();
"""

K1, K2, K3 = "K7/O$4X", "T9-W1JF", "S\\5#P6:"      # manual 1's codes (teams.js)
failures = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        failures.append(msg)


def new_page(browser, fake=True, fw=1, boot_baud=115200):
    ctx = browser.new_context()
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("dialog", lambda d: d.accept())
    if fake:
        page.add_init_script(FAKE_BOARD + f"\nwindow.__board.fw = {fw}; window.__board.bootBaud = {boot_baud};")
    page.goto(PAGE_URL)
    page.evaluate("localStorage.clear()")
    page.reload()
    page.errors = errors
    return page


def text(page, sel):
    return page.text_content(sel).strip()


def connect(page, manual):
    page.click(f".mbtn[data-m='{manual}']")
    page.click("#connect")
    page.wait_for_function(f"document.getElementById('pickHint').textContent.includes('Board loaded with manual {manual}')", timeout=8000)
    page.wait_for_function("!document.getElementById('start').disabled", timeout=4000)


def key(page, word):
    page.wait_for_selector("#modal.open:not(.granted):not(.trapped)", timeout=5000)
    page.wait_for_function("!document.getElementById('keyInput').disabled")
    page.type("#keyInput", word)            # letter by letter, like a player
    page.press("#keyInput", "Enter")


def wait_modal_closed_or_next(page):
    page.wait_for_function("!document.querySelector('#modal').classList.contains('granted') && !document.querySelector('#modal').classList.contains('trapped')", timeout=5000)


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=CHANNEL)

        print("Opened from disk (file://), no fake port")
        page = new_page(browser, fake=False)
        info = page.evaluate("({serial: 'serial' in navigator, secure: isSecureContext, fw: typeof FIRMWARE !== 'undefined' && FIRMWARE.version, teams: TEAMS.length})")
        check(info["serial"] and info["secure"], "Web Serial is available on file://")
        fw_now = info["fw"]
        check(fw_now >= 3 and info["teams"] == 7, f"bundled firmware v{fw_now} and 7 manuals load")
        page.evaluate("document.fonts.ready")
        check(page.evaluate("document.fonts.check('800 20px \"Barlow Condensed\"') && document.fonts.check('700 20px \"JetBrains Mono\"')"), "fonts load from disk")
        check(not page.errors, "no script errors")

        print("Hex parser")
        bad = page.evaluate("""() => ['', ':10000000FF', ':0400000001020304F1\\n', ':020000000102FB\\n'].map(t => { try { flasher.parseHex(t); return 'accepted'; } catch (e) { return e.message; } })""")
        check(all(b != "accepted" for b in bad[:3]), "rejects empty, broken and unterminated HEX")
        good = page.evaluate("flasher.parseHex(FIRMWARE.hex).bytes")
        check(good == page.evaluate("FIRMWARE.bytes"), f"bundled HEX parses to {good} bytes")
        page.context.close()

        for boot_baud in (115200, 57600):
            print(f"Firmware upload to an old-firmware board (bootloader at {boot_baud})")
            page = new_page(browser, fw=1, boot_baud=boot_baud)
            connect(page, 3)
            page.wait_for_function("document.getElementById('linkText').textContent.includes('fw v1')", timeout=4000)
            check(text(page, "#fwOpen") == "Update firmware", "old firmware is flagged")
            page.click("#fwOpen")
            page.click("#fwGo")
            page.wait_for_function("document.getElementById('fwStatus').textContent.includes('Board linked')", timeout=20000)
            same = page.evaluate("(() => { const img = flasher.parseHex(FIRMWARE.hex).image; const f = window.__board.flash; return img.every((b, i) => f[i] === b); })()")
            check(same, "flash holds exactly the bundled image")
            page.wait_for_function(f"document.getElementById('linkText').textContent.includes('fw v{fw_now}')", timeout=8000)
            check(True, f"board relinked and reports fw v{fw_now}")
            page.wait_for_function("document.getElementById('pickHint').textContent.includes('Board loaded with manual 3')", timeout=8000)
            check(True, "manual 3 resent after the upload")
            check(not page.errors, "no script errors")
            page.context.close()

        for fw in (1, 2):
            print(f"Whistle, then the next team (board firmware v{fw})")
            page = new_page(browser, fw=fw)
            connect(page, 1)
            page.click("#start")
            page.wait_for_selector("#whistle:not(.hidden)")
            page.evaluate("window.__board.pull(4)")        # manual 1's first wire; its pop-up is open at the whistle
            page.wait_for_selector("#modal.open")
            page.click("#mWhistle")
            page.click(".mbtn[data-m='2']")
            page.wait_for_function("document.getElementById('pickHint').textContent.includes('Board loaded with manual 2')", timeout=8000)
            page.evaluate("window.__board.plug(4)")
            page.wait_for_function("!document.getElementById('start').disabled", timeout=4000)
            check(True, "next manual loads and Start unlocks")
            print(f"Reset during a running round (v{fw})")
            page.click("#start")
            page.wait_for_selector("#whistle:not(.hidden)")
            page.click("#reset")
            page.wait_for_function("!document.getElementById('start').disabled", timeout=8000)
            check(text(page, "#pickHint") == "Board loaded with manual 2.", "board re-armed after Reset")
            check(not page.errors, "no script errors")
            page.context.close()

        for fw in (8, 7):
            print(f"Wrong wires on the board: alarm, buzzer and +30 s at once, no pop-up (firmware v{fw})")
            page = new_page(browser, fw=fw)
            connect(page, 1)                               # D4, D2, D8 (fakes D6, D10) · codes K1 K2 K3
            page.click("#start")
            page.wait_for_selector("#whistle:not(.hidden)")
            page.evaluate("window.__board.pull(6)")        # a fake wire
            page.wait_for_function("document.getElementById('tWires').textContent === '1'")
            check(not page.is_visible("#modal.open") and text(page, "#tPenalty") == "+00:30", "fake D6: +30 s at once and no pop-up")
            check("go" in page.get_attribute("#alarm", "class") and "D6 is a fake wire" in text(page, "#alarmWhy"), "the wrong-wire alarm shows and names D6 as a fake")
            check("D6 is a fake" in text(page, "#directive") and "step 1" in text(page, "#subdirective"), "the screen keeps saying what went wrong and what to do")
            check(text(page, "#nstat6") == "Fake wire · +30 s", "D6's light is marked as a fake wire")
            check(page.evaluate("window.__board.sounds").count("TRAP") == 1, "the board buzzed once for it")
            page.evaluate("window.__board.pull(4)")
            page.wait_for_selector("#modal.open")
            page.evaluate("window.__board.pull(2)")        # the step 2 wire, pulled while step 1's word is still owed
            page.wait_for_function("document.getElementById('tWires').textContent === '2'")
            check("Wrong wire D2" in text(page, "#mFeed") and "Push D2 back in" in text(page, "#mNext"), "early D2: the open pop-up says so and what to do")
            check(text(page, "#nstat2") == "Too early · push back in", "D2's light asks to be pushed back in")
            key(page, K1)
            page.wait_for_selector("#modal.granted")
            wait_modal_closed_or_next(page)
            page.wait_for_selector("#modal:not(.open)")
            check("push D2 back in" in text(page, "#directive"), "step 2 with D2 still out: the screen says to push it back in")
            page.evaluate("window.__board.plug(2)")
            page.wait_for_function("document.getElementById('nstat2').textContent.startsWith('Live')")
            page.evaluate("window.__board.pull(2)")        # pulled again, in its turn
            key(page, K2)
            page.wait_for_selector("#modal.granted")
            wait_modal_closed_or_next(page)
            page.evaluate("window.__board.pull(8)")
            key(page, K3)
            page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
            check(text(page, "#rW") == "2" and text(page, "#rK") == "0", "finished: 2 wrong lines, 0 wrong keys")
            snd = page.evaluate("window.__board.sounds")
            check(snd.count("KEY") == 21 and snd.count("TRAP") == 2 and "AAAAAAA" not in snd,
                  f"board sounds: a tick per typed letter, one wrong-pin sound per wrong wire ({snd.count('KEY')} KEY, {snd.count('TRAP')} TRAP)")
            check(not page.errors, "no script errors")
            page.context.close()

        print("Firmware v7 reporting plugged-in wires as pulled after each word (buzzer on the GND rail)")
        page = new_page(browser, fw=7)
        connect(page, 1)
        page.evaluate("window.__board.ghost = true")
        page.click("#start")
        page.wait_for_selector("#whistle:not(.hidden)")
        page.evaluate("window.__board.pull(4)")
        key(page, K1)
        page.wait_for_selector("#modal.granted")
        page.wait_for_selector("#modal:not(.open)", timeout=5000)
        page.wait_for_timeout(500)
        check(not page.is_visible("#modal.open") and text(page, "#stageCount") == "1 of 3 cleared", "no pop-up for D2 while it is still plugged in")
        check(page.evaluate("window.__board.states.at(-1)") == "STATE:3:1:0:01000", "board put back: step 2, waiting for a real pull")
        page.evaluate("window.__board.pull(2)")
        key(page, K2)
        page.wait_for_selector("#modal.granted")
        page.wait_for_selector("#modal:not(.open)", timeout=5000)
        page.evaluate("window.__board.pull(8)")
        key(page, K3)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        check(text(page, "#rW") == "0", "the round finishes on real pulls only")
        check(not page.errors, "no script errors")
        page.context.close()

        print("A touch that wiggles a wire (firmware v7): nothing counts unless the wire is really out")
        page = new_page(browser, fw=7)
        connect(page, 1)
        page.click("#start")
        page.wait_for_selector("#whistle:not(.hidden)")
        page.evaluate("window.__board.flick(6)")           # fake wire touched, still plugged in
        page.evaluate("window.__board.flick(8)")           # step 3 wire touched
        page.wait_for_function("document.getElementById('log').textContent.includes('Ignored a flicker on D8')", timeout=4000)
        check(text(page, "#tWires") == "0" and text(page, "#tPenalty") == "+00:00" and "go" not in (page.get_attribute("#alarm", "class") or ""),
              "touched wrong wires: no alarm, no penalty")
        page.evaluate("window.__board.flick(4)")           # the right wire touched: no free pop-up either
        page.wait_for_function("document.getElementById('log').textContent.includes('Ignored a flicker on D4')", timeout=4000)
        check(not page.is_visible("#modal.open"), "touched right wire: no pop-up")
        page.evaluate("window.__board.pull(6)")            # now really pulled
        page.wait_for_function("document.getElementById('tWires').textContent === '1'")
        check("D6 is a fake wire" in text(page, "#alarmWhy"), "a fake wire really pulled is still charged")
        for pin, word in ((4, K1), (2, K2), (8, K3)):
            page.evaluate(f"window.__board.pull({pin})")
            key(page, word)
            page.wait_for_selector("#modal.granted")
            if pin != 8:
                page.wait_for_selector("#modal:not(.open)", timeout=5000)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        check(text(page, "#rW") == "1", "the round finishes with only the real wrong pull counted")
        check(not page.errors, "no script errors")
        page.context.close()

        print("Auto-link: no Connect click after the first time")
        page = new_page(browser, fw=7)
        connect(page, 1)
        page.reload()
        page.wait_for_function("document.getElementById('pickHint').textContent.includes('Board loaded with manual 1')", timeout=8000)
        check("Board linked" in text(page, "#linkText"), "after a reload the board links by itself and gets manual 1 again")
        check(not page.errors, "no script errors")

        print("Coordinator undo (double-click), board follows")
        page.click("#start")
        page.wait_for_selector("#whistle:not(.hidden)")
        page.evaluate("window.__board.pull(6)")            # a wire knocked out by accident (a fake): +30 s at once
        page.wait_for_function("document.getElementById('tWires').textContent === '1'")
        page.dblclick("#undo")
        page.wait_for_function("document.getElementById('tWires').textContent === '0'")
        check(text(page, "#nstat6") == "Push back in" and text(page, "#tPenalty") == "+00:00", "undoing the wrong wire removes its 30 s, D6 asks to go back in")
        check(page.evaluate("window.__board.states.at(-1)") == "STATE:3:0:0:00000", "board told: nothing used, step 1")
        page.evaluate("window.__board.plug(6)")
        page.wait_for_function("document.getElementById('nstat6').textContent.startsWith('Live')")
        page.evaluate("window.__board.pull(4)")
        key(page, K1)
        page.wait_for_selector("#modal.granted")
        wait_modal_closed_or_next(page)
        page.dblclick("#undo")                             # take back the accepted word
        page.wait_for_selector("#modal.open")
        check(text(page, "#stageCount") == "0 of 3 cleared" and text(page, "#mLine") == "Line D4 cut",
              "undoing an accepted word reopens D4's pop-up at step 1")
        check(page.evaluate("window.__board.states.at(-1)") == "STATE:3:0:1:01000", "board told: D4 used, waiting for step 1's word")
        key(page, K1)
        page.wait_for_selector("#modal.granted")
        wait_modal_closed_or_next(page)
        page.evaluate("window.__board.pull(2)")
        key(page, "AAAAAAA")
        page.wait_for_function("document.getElementById('tKeys').textContent === '1'")
        page.dblclick("#mUndo")
        page.wait_for_function("document.getElementById('tKeys').textContent === '0'")
        check(text(page, "#tPenalty") == "+00:00", "undoing a wrong word removes its 30 s")
        key(page, K2)
        page.wait_for_selector("#modal.granted")
        wait_modal_closed_or_next(page)
        page.evaluate("window.__board.pull(8)")
        key(page, K3)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        page.dblclick("#undo")                             # even the finish can be taken back
        page.wait_for_selector("#modal.open")
        check(text(page, "#stageCount") == "2 of 3 cleared" and not page.is_visible("#report"), "undoing the finish reopens step 3")
        key(page, K3)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        check(text(page, "#rW") == "0" and text(page, "#rK") == "0", "finished again with no penalties")
        check(not page.errors, "no script errors")
        page.context.close()

        print("Wrong wires in the demo")
        page = new_page(browser)
        page.click(".mbtn[data-m='1']")
        page.click("#demo")
        page.click("#start")
        page.click("#node6")                              # a fake wire first
        page.wait_for_function("document.getElementById('tWires').textContent === '1'")
        check(not page.is_visible("#modal.open") and "D6 is a fake wire" in text(page, "#alarmWhy"), "fake wire: alarm and +30 s at once, no pop-up")
        check(text(page, "#nstat6") == "Fake wire · +30 s", "D6's light is marked as a fake wire")
        page.click("#node2")                              # the step 2 wire, too early
        page.wait_for_function("document.getElementById('tWires').textContent === '2'")
        check(text(page, "#nstat2") == "Too early · push back in", "early D2 asks to be pushed back in")
        page.click("#node2")                              # click it again: pushed back in
        page.wait_for_function("document.getElementById('nstat2').textContent.startsWith('Live')")
        page.click("#node4")
        key(page, K1)
        page.wait_for_selector("#modal.granted")
        wait_modal_closed_or_next(page)
        page.wait_for_selector("#modal:not(.open)")
        page.click("#node2")
        key(page, K2)
        page.wait_for_selector("#modal.granted")
        wait_modal_closed_or_next(page)
        page.wait_for_selector("#modal:not(.open)")
        page.click("#node8")
        key(page, K3)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        check(text(page, "#rW") == "2", "demo round finishes with 2 wrong lines")
        check(not page.errors, "no script errors")
        page.context.close()

        print("Key box: 7 characters, symbols and digits, letters without Shift")
        page = new_page(browser)
        page.click(".mbtn[data-m='1']")
        page.click("#demo")
        page.click("#start")
        page.click("#node4")
        page.wait_for_selector("#modal.open")
        check(page.locator("#cells .cell").count() == 7, "seven cells")
        page.type("#keyInput", "k7/o$ @~\"4x9")            # lower case, a space and characters outside the set
        check(page.input_value("#keyInput") == "K7/O$4X", "letters become capitals; space, @, ~ and quotes are dropped; stops at 7")
        check("".join(page.locator("#cells .cell").all_text_contents()) == "K7/O$4X", "each character shows in its cell")
        page.press("#keyInput", "Enter")
        page.wait_for_selector("#modal.granted")
        page.wait_for_selector("#modal:not(.open)", timeout=5000)
        check(text(page, "#word0") == "K7/O$4X", "the cleared code shows on its stage card")
        page.click("#node2")
        key(page, "T9-WIJF")                              # I for 1: the look-alike mistake
        page.wait_for_function("document.getElementById('tKeys').textContent === '1'")
        check(text(page, "#stageCount") == "1 of 3 cleared", "a look-alike character (I for 1) is a wrong code: +30 s")
        check(not page.errors, "no script errors")
        page.context.close()

        print("Countdown clock and overtime (demo)")
        page = new_page(browser)
        check(text(page, "#timer") == "20:00", "the clock starts at 20:00")
        page.fill("#limitMin", "1")
        page.press("#limitMin", "Tab")
        check(text(page, "#timer") == "01:00", "the clock length can be set (1 minute)")
        page.click(".mbtn[data-m='1']")
        page.click("#demo")
        page.click("#start")
        page.click("#node6")                              # fake: 30 s off
        page.wait_for_function("document.getElementById('tWires').textContent === '1'")
        check(text(page, "#timer") <= "00:30" and not text(page, "#timer").startswith("-"), "a penalty takes 30 s off the clock")
        page.click("#node10")                             # second fake: the clock is out
        page.wait_for_function("document.getElementById('tWires').textContent === '2'")
        page.wait_for_function("document.getElementById('timer').textContent.startsWith('-')", timeout=4000)
        check("over" in page.get_attribute("#timer", "class") and text(page, "#clockLabel").startswith("Overtime"), "below zero the clock shows negative overtime")
        for pin, word in ((4, K1), (2, K2), (8, K3)):
            page.click(f"#node{pin}")
            key(page, word)
            page.wait_for_selector("#modal.granted")
            if pin != 8:
                page.wait_for_selector("#modal:not(.open)", timeout=5000)
        page.wait_for_function("document.getElementById('directive').textContent === 'Round complete'", timeout=6000)
        check(text(page, "#rF").startswith("-") and text(page, "#rFLabel") == "Overtime", "a round finished in overtime reports negative time")
        check(not page.errors, "no script errors")
        page.context.close()

        browser.close()

    if failures:
        print(f"FAIL: {len(failures)} check(s) failed")
        sys.exit(1)
    print("PASS: page from disk, firmware upload, whistle/reset recovery, immediate wrong-wire alarm, early wires re-pulled, auto-link, undo, sounds, demo")


if __name__ == "__main__":
    main()
