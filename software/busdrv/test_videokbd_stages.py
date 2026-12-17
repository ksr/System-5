#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-17
"""Tests for the staged bring-up of the 6845 video Rev B-Clean-Keyboard (bringup.py video --video-rev B-Clean-Keyboard
--video-stage N; the stages: hardware/video-6845/kicad/rev-b-clean-keyboard/BRINGUP.md), on the simulated backplane:
the card from its netlist with only the chips of stages 1 to N in their sockets, the keyboard section played on the
nets its gates make (backplane.KbdBusCard). Each stage must pass with its own chips, and each fault below is one a
half-built card can have: the test checks the plan names it. The full 2K video RAM test (V4, half a minute in the
simulator) runs in the stage-1 test only. Run: python3 test_videokbd_stages.py   (about two minutes)"""
import argparse, io, os, sys, unittest
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bringup as B

REV = "B-Clean-Keyboard"


def run(stage, *faults, busdrv="C", flag="-EF3", full_ram=False, interactive=False):
    """-> (Bringup, Backplane, text) of the video plan at that stage"""
    a = argparse.Namespace(plan="video", port=None, log=False, sim=True, fault=list(faults) or None, jumpers=B.DEFAULT_JUMPERS,
                           full=False, rom=None, rom_base=0x8000, save_rom=None, ide_sel=2, ide_data=3, image=None, sectors=1,
                           cf_write_lba=None, video_base=0x7000, interactive=interactive, keep=False, report=None, mem_rev="D",
                           video_rev=REV, video_stage=stage, kbd_flag=flag, busdrv=busdrv, cards=None)
    bd, bp = B.sim_driver(a); out = io.StringIO()
    b = B.Bringup(bd, a, out=lambda s: out.write(s + "\n"))
    if full_ram: b.plan("video")
    else:
        with mock.patch.object(B.Bringup, "s_vid_ram", lambda self, st: st.info("(the 2K test: in the stage-1 test only)")):
            b.plan("video")
    b.summary()
    return b, bp, out.getvalue()


def codes(b): return [s.code for s in b.steps]
def status(b, code): return next(s for s in b.steps if s.code == code).status
def text(b, code): s = next(s for s in b.steps if s.code == code); return "\n".join(s.lines + s.hints)


class Stages(unittest.TestCase):
    """each stage passes with only its chips, and runs only the steps they can pass"""
    def test_stage_1_dual_port_ram(self):
        b, bp, out = run(1, full_ram=True)
        self.assertEqual(codes(b), ["B1", "B2", "V1", "V2", "V3", "V4"])
        self.assertTrue(all(s.status == "PASS" for s in b.steps), out)
        self.assertEqual(bp.fights(), [])
        self.assertIn("stage 1 of 4", out)

    def test_stage_2_the_6845_and_the_status_register(self):
        b, bp, out = run(2)
        self.assertEqual(codes(b), ["B1", "B2", "V1", "V2", "V3", "V4", "V5", "V7"])
        self.assertTrue(all(s.status == "PASS" for s in b.steps), out)
        t = text(b, "V7"); self.assertIn("VSYNC (bit 2) high in", t); self.assertIn("KEY-READY (bit 0) in 0", t)
        self.assertEqual(bp.fights(), [])

    def test_stage_3_the_picture(self):
        b, bp, out = run(3)
        self.assertEqual(codes(b), ["B1", "B2", "V1", "V2", "V3", "V4", "V5", "V6", "V7"])
        self.assertEqual(status(b, "V6"), "LOOK")
        self.assertTrue(all(s.status == "PASS" for s in b.steps if s.code != "V6"), out)

    def test_stage_4_the_keyboard(self):
        b, bp, out = run(4)
        self.assertEqual(codes(b)[-3:], ["K1", "K2", "K3"])
        self.assertTrue(all(s.status == "PASS" for s in b.steps if s.code != "V6"), out)
        self.assertIn("7802 = 61 ('a')", text(b, "K2"))
        self.assertIn("-EF3 low, the other flag lines high", text(b, "K2"))
        self.assertIn("held in reset", text(b, "K3"))
        self.assertEqual(bp.fights(), [])

    def test_stage_4_on_busdrv_b_with_the_flag_on_ef(self):
        """BUSDRV-B reaches -EF only: with JP1 on -EF (CPU Rev A's setting) it checks the flag there"""
        b, bp, out = run(4, busdrv="B", flag="-EF", )
        self.assertEqual(status(b, "K2"), "PASS", out); self.assertIn("-EF low", text(b, "K2"))

    def test_busdrv_b_cannot_see_ef3(self):
        b, bp, out = run(4, busdrv="B")
        self.assertEqual(status(b, "K2"), "PASS", out)
        self.assertIn("cannot see -EF3", text(b, "K1"))


class Faults(unittest.TestCase):
    def test_no_status_buffer(self):
        b, bp, out = run(2, "vempty:IC20")
        self.assertEqual(status(b, "V7"), "FAIL"); self.assertIn("every read of 7804 is FF", text(b, "V7"))
        self.assertIn("IC20", text(b, "V7"))

    def test_the_6845_not_counting(self):
        """IC8 out: no CRTCCLOCK, so VSYNC and DE stand still"""
        b, bp, out = run(2, "vempty:IC8")
        self.assertEqual(status(b, "V7"), "FAIL")
        t = text(b, "V7"); self.assertIn("VSYNC (bit 2, the 6845's pin 40, IC20 pin 6) never changes", t); self.assertIn("IC8", t)

    def test_a_stuck_data_line_in_the_status(self):
        b, bp, out = run(2, "stuck:video:5:1")
        self.assertEqual(status(b, "V7"), "FAIL"); self.assertIn("D5", text(b, "V7"))

    def test_jp1_on_another_line(self):
        b, bp, out = run(4, "kbdflag:-EF2")
        self.assertEqual(status(b, "K2"), "FAIL"); self.assertIn("-EF3 stays high with KEY-READY set; -EF2 low instead", text(b, "K2"))

    def test_no_shunt_on_jp1(self):
        b, bp, out = run(4, "kbdflag:none")
        self.assertEqual(status(b, "K2"), "FAIL"); self.assertIn("JP1 KBD FLAG", text(b, "K2"))

    def test_no_7416(self):
        """IC22 out: no flag, and the bus -RESET no longer holds the ATmega"""
        b, bp, out = run(4, "vempty:IC22")
        self.assertEqual(status(b, "K2"), "FAIL"); self.assertIn("-EF3 stays high", text(b, "K2"))
        self.assertEqual(status(b, "K3"), "FAIL"); self.assertIn("the ATmega was not held in reset", text(b, "K3"))

    def test_no_atmega(self):
        b, bp, out = run(4, "vempty:IC21")
        self.assertEqual(status(b, "K2"), "FAIL"); self.assertIn("no key", text(b, "K2"))

    def test_no_key_latch(self):
        b, bp, out = run(4, "vempty:IC19")
        self.assertEqual(status(b, "K2"), "FAIL"); self.assertIn("the key reads FF", text(b, "K2"))


class Options(unittest.TestCase):
    def test_video_stage_is_for_the_keyboard_card(self):
        with self.assertRaises(SystemExit), mock.patch("sys.stderr", io.StringIO()):
            B.main(["video", "--sim", "--video-stage", "2"])

    def test_the_people_steps_wait_for_interactive_on_the_card(self):
        """on the real card K2 and K3 need someone at the keyboard: without --interactive they are skipped"""
        b, bp, out = run(4)
        with mock.patch.object(B.Bringup, "sim_bp", lambda self: None):
            st = B.Step("K2", "a key"); b.s_kbd_key(st); self.assertEqual(st.status, "SKIP")


if __name__ == "__main__":
    unittest.main(verbosity=2)
