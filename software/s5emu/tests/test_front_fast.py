# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-06
"""The front panel on the fast machine (machine.FrontPanel, --front A without --hw), held against the front panel from
its netlist (hw.NetlistFrontPanel on CPU Rev D and the IO panel card, each from its netlist): the same hand controls,
step by step, must give the same displays, the same six status LEDs, the same mode and the same 1802.

The web page runs the fast machine (about 50 times faster than the netlist one), so this is what keeps the page's
front panel honest. Ken, 2026-12-06 (through the Product Manager): "can you uodate the 1802 emulator to incldue the
front panel and io card", "for the 1802 I mean the web emulator".

    cd software/s5emu && python3 -m unittest tests.test_front_fast
"""
import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from s5emu.hw import HWMachine
from s5emu.machine import Machine
from s5emu.shell import Shell
ROM108 = os.path.join(HERE, "..", "roms", "hbios-1.0.8.rom")
PROG = [0xE1, 0xF8, 0x20, 0xA1, 0x6C, 0x64, 0x21, 0x7B, 0x30, 0x04]   # SEX 1; LDI 20; PLO 1; INP 4; OUT 4; DEC 1; SEQ; BR 04


def pair():
    fast = Machine(cpu_rom=ROM108, panel=True, front=True, pixie_port=0)
    gate = HWMachine(cpu_rom=ROM108, cpu_rev="D", video_rev=None, io_rev=None, panel_rev="A", front_rev="A", pixie_port=0)
    return fast, gate


def seen_fast(m):
    m.front_text()
    return {"mode": m.hand_mode(), "addr": m.shown_address(), "data": m.panel.latch, "leds": m.front_leds(),
            "R0": m.cpu.R[0], "PC": m.cpu.R[m.cpu.P], "Q": m.cpu.Q}


def seen_gate(m):
    m.front_text()                                   # brings the ribbon (displays, Q and ROM sinks) up to date
    f = m.front
    return {"mode": m.run_mode, "addr": f.address(), "data": f.data(), "leds": f.leds(),
            "R0": m.cpu.R[0], "PC": m.cpu.R[m.cpu.P], "Q": m.cpu.Q}


class FastMatchesNetlist(unittest.TestCase):
    def check(self, steps):
        fast, gate = pair(); runs = (Shell(fast).d, Shell(gate).d)
        for k, (what, act) in enumerate(steps):
            for m, d in zip((fast, gate), runs):
                if isinstance(act, int):
                    if act: d.run(max_instructions=act)     # (0 would mean "no limit")
                else: act(m)
            a, b = seen_fast(fast), seen_gate(gate)
            if fast.panel.latch is None: b["data"] = None if b["data"] in (None, 0xFF) else b["data"]
            self.assertEqual(a, b, "step %d (%s)" % (k, what))
        return fast, gate

    def test_toggle_a_program_in_and_run_it_from_the_front_panel(self):
        steps = [("power on", 0), ("boot the EPROM a little", 3000),
                 ("RUN off", lambda m: m.front_set(run=False)), ("LOAD on: LOAD mode", lambda m: m.front_set(load=True))]
        for b in PROG:
            steps += [("toggles %02X" % b, lambda m, b=b: m.front_set(switches=b)),
                      ("INPUT down", lambda m: m.front_set(input=True)), ("INPUT up", lambda m: m.front_set(input=False))]
        steps += [("toggles 5A", lambda m: m.front_set(switches=0x5A)), ("LOAD off", lambda m: m.front_set(load=False)),
                  ("RUN on: RAM from 0000", lambda m: m.front_set(run=True)), ("run", 40),
                  ("LOAD on: pause", lambda m: m.front_set(load=True)), ("LOAD off", lambda m: m.front_set(load=False)),
                  ("run", 7)]
        fast, gate = self.check(steps)
        self.assertEqual(fast.panel.latch, 0x5A, "the program shows the front panel's toggles on the data displays")
        self.assertTrue(fast.front_leds()["RAM"])

    def test_the_reset_buttons_and_the_io_cards_toggles(self):
        steps = [("boot", 2000), ("RUN off on the IO card", lambda m: m.panel_set(run=False)),
                 ("LOAD on on the front panel", lambda m: m.front_set(load=True)),
                 ("toggles 7B", lambda m: m.front_set(switches=0x7B)), ("INPUT on the IO card", lambda m: m.panel_set(input=True)),
                 ("let go", lambda m: m.panel_set(input=False)),
                 ("front RESET while LOAD is on: nothing", lambda m: m.front_set(reset=True)),
                 ("let go", lambda m: m.front_set(reset=False)), ("LOAD off", lambda m: m.front_set(load=False)),
                 ("IO RUN on", lambda m: m.panel_set(run=True)), ("run from RAM", 5),
                 ("front RESET down: a boot reset", lambda m: m.front_set(reset=True)),
                 ("let go", lambda m: m.front_set(reset=False)), ("the EPROM again", 500),
                 ("IO RESET down", lambda m: m.panel_set(reset=True)), ("let go", lambda m: m.panel_set(reset=False)),
                 ("run", 300)]
        fast, gate = self.check(steps)
        self.assertFalse(fast.front_leds()["RAM"]); self.assertTrue(fast.front_leds()["ROM"])


class Fast(unittest.TestCase):
    def test_needs_the_io_panel(self):
        with self.assertRaises(ValueError): Machine(front=True)

    def test_the_front_panels_toggles_are_what_inp_4_reads(self):
        m = Machine(cpu_rom=ROM108, panel=True, front=True)
        m.panel_set(switches=0x0F); m.front_set(switches=0xF0)
        self.assertEqual(m.inp(4), 0xF0, "with a front panel the IO card's own toggles are left out")
        self.assertIn("(not fitted)", m.panel_text())
        n = Machine(cpu_rom=ROM108, panel=True); n.panel_set(switches=0x0F)
        self.assertEqual(n.inp(4), 0x0F)

    def test_input_on_either_panel_is_ef1(self):
        m = Machine(cpu_rom=ROM108, panel=True, front=True, pixie_port=0)
        self.assertFalse(m.ef(1)); m.front_set(input=True); self.assertTrue(m.ef(1))
        m.front_set(input=False); m.panel_set(input=True); self.assertTrue(m.ef(1))

    def test_shell_front_command(self):
        sh = Shell(Machine(cpu_rom=ROM108, panel=True, front=True))
        self.assertIn("PWR*", sh.exec("front"))
        self.assertIn("mode reset", sh.exec("front run off"))
        self.assertIn("no front panel", Shell(Machine(cpu_rom=ROM108, panel=True)).exec("front"))


if __name__ == "__main__":
    unittest.main()
