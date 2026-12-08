# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-12
"""Browser emulator: the HTTP API as the page uses it - boot, type, change the clock, both kinds of state."""
import json, os, sys, threading, time, unittest, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from s5emu.machine import Machine
from s5emu.shell import Shell
from s5emu import web
ROM104 = os.path.join(HERE, "..", "roms", "hbios-1.0.4.rom")


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = web.App(Shell(Machine(cpu_rom=ROM104)), run=True)
        cls.srv = web.make_server(cls.app, "127.0.0.1", 0)
        cls.base = "http://127.0.0.1:%d/" % cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.app.running = False; cls.srv.shutdown(); cls.srv.server_close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=10) as r:
            return r.read() if path in ("", "index.html") else json.load(r)

    def post(self, path, body):
        req = urllib.request.Request(self.base + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.load(r)

    def wait_screen(self, test, timeout=30):
        t = time.time()
        while time.time() - t < timeout:
            s = self.get("api/state?light")
            if test(s["screen"]): return s
            time.sleep(0.05)
        self.fail("screen never matched; it shows:\n" + "\n".join(self.get("api/state?light")["screen"]))

    def test_1_boots_running_and_echoes_a_key(self):
        self.wait_screen(lambda sc: any(l.rstrip().endswith("test>") for l in sc))
        self.post("api/key", {"text": "X"})
        self.wait_screen(lambda sc: any(l.rstrip().endswith("test>X") for l in sc))

    def test_light_and_full_state(self):
        light = self.get("api/state?light")
        self.assertEqual(len(light["screen"]), 16)
        self.assertTrue(light["running"])
        self.assertNotIn("code", light)                         # the Machine tab's poll skips the debugger's work
        self.assertEqual(light["rom"], "hbios-1.0.4.rom")       # the page says which ROM runs
        full = self.get("api/state")
        for k in ("code", "mem", "breaks", "log", "pc"): self.assertIn(k, full)
        self.assertEqual(len(full["cpu"]["R"]), 16)

    def test_clock(self):
        self.assertIn("500 kHz", self.post("api/cmd", {"cmd": "speed 500k"})["out"])
        self.assertEqual(self.get("api/state?light")["clock"], 500000)
        self.assertIn("flat out", self.post("api/cmd", {"cmd": "speed max"})["out"])
        self.assertIsNone(self.get("api/state?light")["clock"])
        self.assertIn("speed:", self.post("api/cmd", {"cmd": "speed 99g"})["out"])   # rejected, clock unchanged
        self.assertIsNone(self.get("api/state?light")["clock"])

    def test_parse_clock(self):
        self.assertEqual(web.parse_clock("1.76m"), 1.76e6)
        self.assertEqual(web.parse_clock("500k"), 5e5)
        self.assertEqual(web.parse_clock("2000000"), 2e6)
        self.assertIsNone(web.parse_clock("max"))
        self.assertRaises(ValueError, web.parse_clock, "10")    # 10 Hz: below 1 kHz

    def test_page_and_memory_window(self):
        page = self.get("")
        self.assertIn(b'id="mscreen"', page); self.assertIn(b"window.S5_EMU", page)
        self.post("api/mem", {"addr": "F000"})
        self.assertEqual(self.get("api/state")["mem"][0]["a"], 0xF000)


class Panel(unittest.TestCase):
    """the IO panel card on the page: its state, and the panel commands the page's controls send"""
    def test_panel_state_and_commands(self):
        app = web.App(Shell(Machine(cpu_rom=ROM104, panel=True)), run=True)
        srv = web.make_server(app, "127.0.0.1", 0); base = "http://127.0.0.1:%d/" % srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            get = lambda: json.load(urllib.request.urlopen(base + "api/state?light", timeout=10))["panel"]
            cmd = lambda c: json.load(urllib.request.urlopen(urllib.request.Request(base + "api/cmd", json.dumps({"cmd": c}).encode(),
                                                                                      {"Content-Type": "application/json"}), timeout=10))
            first = get(); self.assertEqual({k: first[k] for k in ("latch", "switches", "fitted", "input", "run", "load", "reset", "mode")},
                                            {"latch": None, "switches": 0, "fitted": True, "input": False, "run": True,
                                             "load": False, "reset": False, "mode": "run"})
            self.assertIsInstance(first["addr"], int)
            cmd("panel sw 3C"); self.assertEqual(get()["switches"], 0x3C)
            cmd("panel input on"); self.assertTrue(get()["input"]); cmd("panel input off"); self.assertFalse(get()["input"])
            cmd("panel run off"); cmd("panel load on"); self.assertEqual(get()["mode"], "load")
        finally:
            app.running = False; srv.shutdown(); srv.server_close()



class Front(unittest.TestCase):
    """the front panel on the page (2026-12-06; Ken, through the Product Manager: "can you uodate the 1802 emulator to
    incldue the front panel and io card", "for the 1802 I mean the web emulator"): its state, and the front commands
    its controls send. A program is toggled in from it and run from RAM, then its RESET button boots the EPROM again"""
    def serve(self, m):
        app = web.App(Shell(m), run=True)
        srv = web.make_server(app, "127.0.0.1", 0); base = "http://127.0.0.1:%d/" % srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (setattr(app, "running", False), srv.shutdown(), srv.server_close()))
        get = lambda: json.load(urllib.request.urlopen(base + "api/state?light", timeout=30))
        cmd = lambda c: json.load(urllib.request.urlopen(urllib.request.Request(base + "api/cmd", json.dumps({"cmd": c}).encode(),
                                                                                  {"Content-Type": "application/json"}), timeout=30))
        return get, cmd

    def test_front_state_and_commands(self):
        get, cmd = self.serve(Machine(cpu_rom=ROM104, panel=True, front=True, pixie_port=0))
        s = get(); f = s["front"]
        self.assertEqual(set(f["leds"]), {"PWR", "Q", "PAUSE", "RESET", "ROM", "RAM"})
        self.assertTrue(f["leds"]["PWR"]); self.assertFalse(s["panel"]["fitted"], "the IO card's own toggles are left out")
        cmd("front run off"); cmd("front load on")
        f = get()["front"]; self.assertEqual(f["mode"], "load")
        self.assertEqual(f["addr"] & 0xFF, 0xFF, "R0 - 1's low byte (R0 = 0000; data sheet, Table 2, S1 LOAD IDLE); the high "
                                                 "byte holds the last address of the run until a byte is loaded (no TPA in "
                                                 "LOAD mode's idle cycles: docs/manual/io-panel.md)")
        self.assertTrue(f["leds"]["PAUSE"] and f["leds"]["RESET"] and f["leds"]["RAM"]); self.assertFalse(f["leds"]["ROM"])
        for b in (0x7B, 0xF8, 0x5A, 0xE2, 0xA2, 0x52, 0x64, 0x22, 0x30, 0x08):   # SEQ; LDI 5A; SEX 2; PLO 2; STR 2; OUT 4; DEC 2; BR 08
            cmd("front sw %02X" % b); cmd("front input on"); cmd("front input off")
        self.assertEqual(get()["front"]["addr"], 0x0009, "after ten bytes the address shows R0 - 1, the last byte loaded")
        cmd("front load off"); cmd("front run on")
        for _ in range(100):
            f = get()["front"]
            if f["data"] == 0x5A: break
            time.sleep(0.05)
        self.assertEqual(f["data"], 0x5A, "the program's OUT 4 on the DATA displays")
        self.assertTrue(f["leds"]["Q"] and f["leds"]["RAM"]); self.assertFalse(f["leds"]["ROM"])
        self.assertIn(f["addr"], range(0x0008, 0x000A), "the loop at 0008")
        cmd("front reset on"); f = get()["front"]
        self.assertTrue(f["reset"] and f["leds"]["RESET"]); self.assertFalse(f["leds"]["RAM"])
        cmd("front reset off")
        for _ in range(100):
            f = get()["front"]
            if f["leds"]["ROM"] and f["addr"] >= 0xF000: break
            time.sleep(0.05)
        self.assertTrue(f["leds"]["ROM"]); self.assertFalse(f["leds"]["RAM"]); self.assertEqual(f["mode"], "run")

    def test_front_state_from_the_netlists(self):
        """with --hw the page reads the same fields from the front panel's netlist"""
        from s5emu.hw import HWMachine
        m = HWMachine(cpu_rom=ROM104, cpu_rev="D", video_rev=None, io_rev=None, panel_rev="A", front_rev="A", pixie_port=0)
        app = web.App(Shell(m)); f = app.state(light=True)["front"]
        self.assertEqual(set(f["leds"]), {"PWR", "Q", "PAUSE", "RESET", "ROM", "RAM"}); self.assertEqual(f["mode"], "run")
        app.command("front run off"); self.assertTrue(app.state(light=True)["front"]["leds"]["RESET"])



class IOAndSerial(unittest.TestCase):
    """the rest of Ken's "Both cards" and "Yes, add it" (2026-12-06, through the Product Manager): the IO panel card's
    RESET button and address displays, the IO card's five LEDs, and the terminal at the IO panel card's DE-9"""
    def setUp(self):
        self.app = web.App(Shell(Machine(cpu_rom=ROM104, panel=True, front=True)), run=True)
        self.addCleanup(setattr, self.app, "running", False)

    def wait(self, test, what):
        for _ in range(200):
            s = self.app.state(light=True)
            if test(s): return s
            time.sleep(0.02)
        self.fail(what)

    def test_the_io_panels_reset_button_and_address(self):
        a = self.app; self.wait(lambda s: s["panel"]["addr"] >= 0xF000, "the address displays follow HBIOS")
        a.command("panel reset on"); p = a.state(light=True)["panel"]
        self.assertTrue(p["reset"]); self.assertEqual(p["mode"], "reset")
        self.assertTrue(a.state(light=True)["front"]["leds"]["RESET"], "the front panel sees the same -RESET")
        a.command("panel reset off"); self.assertEqual(a.state(light=True)["panel"]["mode"], "run")

    def test_the_io_cards_leds(self):
        a = self.app; io = a.state(light=True)["io"]
        self.assertEqual(set(io), {"PWR", "CHAR", "PIC", "DISP", "PAK"}); self.assertTrue(io["PWR"])
        a.command("stop"); a.key("ab"); io = a.state(light=True)["io"]
        self.assertTrue(io["CHAR"] and io["PAK"], "a key in the 1852 (SR) and one behind it in the PAK-VI")
        a.m.kbd.read(); io = a.state(light=True)["io"]; self.assertTrue(io["CHAR"]); self.assertFalse(io["PAK"])
        a.m.kbd.read(); self.assertFalse(a.state(light=True)["io"]["CHAR"])
        self.assertTrue(a.m.io_leds(now=a.m.powered_at + 0.05)["PIC"], "the PIC's first blink at power-on")
        self.assertFalse(a.m.io_leds(now=a.m.powered_at + 0.5)["PIC"])

    def test_no_io_card_with_the_keyboard_on_the_video_card(self):
        from s5emu.machine import Video6845KbdMachine
        self.assertNotIn("io", web.App(Shell(Video6845KbdMachine(cpu_rom=ROM104))).state(light=True))

    def test_the_serial_terminal_and_its_demo(self):
        a = self.app; self.assertEqual(a.state(light=True)["serial"]["n"], 0)
        self.assertIn("running at 1000", a.command("demo serial"))
        s = self.wait(lambda s: s["serial"]["baud"] == 9600 and s["serial"]["text"].endswith("\r\n"), "the demo's first line")
        self.assertTrue(s["serial"]["text"].startswith("System-5 serial port"))
        n = s["serial"]["n"]; self.assertTrue(a.serial_in("hi\n"))          # the page's Enter is a CR on the line
        s = self.wait(lambda s: s["serial"]["n"] >= n + 4, "the echo")
        self.assertTrue(s["serial"]["text"].endswith("hi\r\n")); self.assertEqual(s["front"]["data"], 0x0D)

    def test_the_serial_endpoint(self):
        srv = web.make_server(self.app, "127.0.0.1", 0); base = "http://127.0.0.1:%d/" % srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (srv.shutdown(), srv.server_close()))
        self.app.command("stop")
        r = json.load(urllib.request.urlopen(urllib.request.Request(base + "api/serial", json.dumps({"text": "xyz"}).encode(),
                                                                     {"Content-Type": "application/json"}), timeout=10))
        self.assertTrue(r["ok"]); self.assertEqual(self.app.state(light=True)["serial"]["waiting"], 3)


if __name__ == "__main__":
    unittest.main()
