# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-01
"""VIDEO-G model (s5emu/videog.py) and the VIDEO-G HBIOS (firmware/hbios/video-g): the memory-mapped registers, window, pages, status,
the boot screen, the 24-row scroll and its speed, the PNG writer."""
import os, struct, sys, unittest, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from s5emu.videog import VideoGMachine
from s5emu.machine import FLOAT, Machine
VG_ROM = os.path.join(HERE, "..", "roms", "hbios-video-g.rom")


def bare(**kw):
    m = VideoGMachine(**kw); m.cpurom.remap = False
    return m


class Card(unittest.TestCase):
    """the card as memory-mapped since 2026-11-17: 7800/7801 6845, 7802 key, 7804 status / control, 7806 mouse / Y,
    7C00-7C3F the window (7800-7807 repeat through 7BFF); no I/O port"""
    STAT, KEY, CTRL, Y, MOUSE, WIN = 0x7804, 0x7802, 0x7804, 0x7806, 0x7806, 0x7C00

    def test_status_ntsc_gfx(self):
        m = bare(); s = m.read(self.STAT)
        self.assertEqual(s & 0xC0, 0x80)          # card ID 10
        self.assertEqual(s & 0x30, 0x20)          # GFX fitted, MONITOR = NTSC
        m.kbd.press("A"); self.assertTrue(m.read(self.STAT) & 1)         # KEY-READY
        self.assertTrue(m.ef(3))                  # and on a flag line: EF3 (JP3 KBD FLAG on -EF3 as set; this fast machine models EF3 only)
        self.assertEqual(m.read(self.KEY), ord("A")); self.assertFalse(m.read(self.STAT) & 1)

    def test_no_ports(self):
        m = bare(); m.kbd.press("A")
        self.assertEqual([m.inp(n) for n in (1, 4, 5, 6, 7)], [0xFF] * 5)   # nothing answers an INP
        m.out(4, 0x0F); m.out(7, 9)
        self.assertEqual((m.video.ctrl, m.video.yreg), (0, 0))           # nor an OUT
        self.assertTrue(m.read(self.STAT) & 1)    # and the key still waits (INP 1 did not take it)

    def test_registers_repeat(self):
        m = bare(); m.kbd.press("Q")
        self.assertEqual(m.read(0x7A02), ord("Q"))                       # 7800-7807 repeat through 7BFF
        m.write(0x7B86, 12); self.assertEqual(m.video.yreg, 12)
        m.write(0x7805, 0x02); self.assertTrue(m.video.gfx_on())        # A0 is not decoded there: 7805 = 7804

    def test_io_panel_on_port_4_beside_video_g(self):
        m = bare(panel=True)
        m.out(4, 0x5A); self.assertEqual(m.panel.latch, 0x5A); self.assertEqual(m.video.ctrl, 0)
        m.panel.switches = 0x3C; self.assertEqual(m.inp(4), 0x3C)

    def test_status_mda_and_no_gfx(self):
        self.assertTrue(bare(monitor="mda").read(self.STAT) & 0x10)
        m = bare(gfx=False)
        self.assertEqual(m.read(self.STAT) & 0x20, 0)
        m.write(self.Y, 5); m.write(self.WIN, 0x55)
        self.assertEqual(m.read(self.WIN), 0xFF)  # nothing answers: the bus floats
        self.assertEqual(m.read(self.MOUSE), 0xFF)

    def test_window_lines_and_pages(self):
        m = bare()
        m.write(self.Y, 10); m.write(self.WIN + 3, 0xA5)
        self.assertEqual(m.video.pages[0][10 * 64 + 3], 0xA5)
        self.assertEqual(m.read(self.WIN + 3), 0xA5)
        self.assertEqual(m.read(0x7FC3), 0xA5)    # the 64-byte window repeats through 7FFF
        m.write(self.Y, 11); self.assertEqual(m.read(self.WIN + 3), m.video.pages[0][11 * 64 + 3])
        m.write(self.CTRL, 0x10); m.write(self.Y, 10); m.write(self.WIN + 3, 0x3C)       # CPAGE = 1
        self.assertEqual(m.video.pages[1][10 * 64 + 3], 0x3C)
        self.assertEqual(m.video.pages[0][10 * 64 + 3], 0xA5)
        self.assertEqual([m.video.pixel(x, 10, page=1) for x in range(24, 32)], [0, 0, 1, 1, 1, 1, 0, 0])  # 3C

    def test_text_ram_and_crtc(self):
        m = bare()
        m.write(0x7000, ord("H")); m.write(0x7000 + 64 * 24, ord("Z"))
        self.assertTrue(m.video.lines()[0].startswith("H"))
        self.assertTrue(m.video.lines()[24].startswith("Z"))
        self.assertEqual(len(m.video.lines()), 25)
        m.write(0x7800, 14); m.write(0x7801, 6); m.write(0x7800, 15); m.write(0x7801, 3)   # as on the 6845 card
        self.assertEqual(m.video.cursor(), (24, 3))
        self.assertEqual((m.video.reg[14], m.video.reg[15]), (6, 3))

    def test_the_6845_is_write_only(self):
        """7800 / 7801 read as FF whatever was written, in every pair that repeats, and a read changes nothing"""
        m = bare(); m.write(0x7800, 14); m.write(0x7801, 0x2A); before = (list(m.video.reg), m.video.sel)
        for a in (0x7800, 0x7801, 0x7808, 0x7BF9): self.assertEqual(m.read(a), FLOAT, "%04X" % a)
        self.assertEqual((list(m.video.reg), m.video.sel, m.video.reg[14]), before + (0x2A,))

    def test_no_gfx_no_control_register(self):
        m = bare(gfx=False); m.write(self.CTRL, 0x0F)
        self.assertEqual(m.video.ctrl, 0)        # on the GFX board since 2026-11-02
        self.assertTrue(m.video.text_on())

    def test_mouse_latch(self):
        m = bare(); v = m.video
        self.assertFalse(v.mouse_packet(1, 2))   # MOUSE-ON off: the mouse sends nothing
        m.write(self.CTRL, 0x20)
        self.assertTrue(v.mouse_packet(5, -3, 1))
        self.assertTrue(m.read(self.STAT) & 2)
        self.assertEqual(m.read(self.MOUSE) & 0x0F, 0x09)  # buttons 1, the always-1 bit
        m.write(self.CTRL, 0x00)                 # off with two bytes unread: one stays in the latch
        self.assertTrue(m.read(self.STAT) & 2)
        self.assertEqual(m.read(self.MOUSE), 5)
        self.assertFalse(m.read(self.STAT) & 2)

    def test_special_keys(self):
        from s5emu.videog import KEYS
        self.assertEqual((KEYS["F1"], KEYS["F12"], KEYS["UP"], KEYS["DEL"]), (0x80, 0x8B, 0x91, 0x9A))
        m = bare(); m.kbd.queue.append(KEYS["LEFT"] + 0x40)
        self.assertEqual(m.read(self.KEY), 0xD3)

    def test_control_and_reset(self):
        m = bare(); m.write(self.CTRL, 0x0F)
        v = m.video
        self.assertFalse(v.text_on()); self.assertTrue(v.gfx_on()); self.assertTrue(v.xor_mode()); self.assertEqual(v.dpage(), 1)
        m.reset(); self.assertEqual(v.ctrl, 0)

    def test_vsync_follows_the_clock(self):
        m = bare(); seen = set()
        for c in range(0, 4000, 25):
            m.cpu.cycles = c; seen.add(bool(m.read(self.STAT) & 4))
        self.assertEqual(seen, {True, False})

    def test_png(self):
        m = bare(); m.write(self.Y, 0); m.write(self.WIN, 0xFF); m.write(self.CTRL, 0x02)
        path = os.path.join(HERE, "_vg_test.png")
        m.video.save_png(path, "gfx", 1)
        with open(path, "rb") as f: data = f.read()
        os.remove(path)
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        w, h = struct.unpack(">II", data[16:24]); self.assertEqual((w, h), (512, 200))
        self.assertEqual(sum(sum(r) for r in m.video.picture("gfx")), m.video.count_pixels(page=0))

    def test_default_machine_unchanged(self):
        m = Machine(); m.cpurom.remap = False
        m.write(0x7800, 14)                       # the 6845 card: CRTC address register in memory
        self.assertEqual(m.video.sel, 14)


@unittest.skipUnless(os.path.exists(VG_ROM), "build firmware/hbios/video-g/build.py first")
class HBIOS(unittest.TestCase):
    def boot(self):
        m = VideoGMachine(cpu_rom=VG_ROM)
        for _ in range(300_000): m.step()
        return m

    def test_special_keys_not_echoed(self):
        m = self.boot()
        before = m.video.lines()[24].rstrip()
        for k in (0x80, 0x88, 0x8A, 0x91, 0xC1, 0xDA): m.kbd.queue.append(k)
        for _ in range(100_000): m.step()
        self.assertEqual(m.video.lines()[24].rstrip(), before)   # F9 = 88 is not a backspace, F11 = 8A no line feed
        m.kbd.press("A")
        for _ in range(50_000): m.step()
        self.assertTrue(m.video.lines()[24].rstrip().endswith("A"))

    def test_boots_to_the_bottom_row(self):
        m = self.boot()
        self.assertEqual(m.video.lines()[24].rstrip(), "test>")
        self.assertEqual(m.video.cursor(), (24, 5))
        self.assertEqual(m.video.reg[6], 25)      # 64 x 25
        self.assertEqual(m.video.reg[9], 7)       # 8 scan lines
        self.assertEqual(m.video.ctrl, 0)         # the control register (7804) = 00

    def test_lba_fix_as_v106(self):
        """the VIDEO-G ROM carries v1.0.6's disk fix (Elf/OS v5 needs it on the real card), byte for byte"""
        with open(VG_ROM, "rb") as f: vg = f.read()
        with open(os.path.join(HERE, "..", "roms", "hbios-1.0.6.rom"), "rb") as f: v106 = f.read()
        for a in list(range(0xFBC1, 0xFBC4)) + list(range(0xFBDF, 0xFBE2)) + list(range(0xFC31, 0xFC45)):
            self.assertEqual(vg[a - 0xF000], v106[a - 0xF000], "%04X" % a)

    @staticmethod
    def type_char(ch, rows=25, fill=None, cursor=(0x76, 0x00)):
        """HBIOS's type routine (F203) with ch, on a bare 1802 with the ROM, as the monitor and Elf/OS call it: through
        the BIOS's SCRT (R4 = its call at FA7B, R5 = its return at FA8D, as f_initcall sets them), from a stub at 0100
        (SEP R4; DW F203; IDL). rows: 25 (NTSC, MONITOR 0 at 7804) or 31 (the IBM 5151's table, MONITOR 1).
        -> (memory, machine cycles)"""
        from s5emu.cpu import CPU1802
        with open(VG_ROM, "rb") as f: rom = f.read()
        class Bus:
            def __init__(s): s.m = bytearray(65536); s.m[0xF000:] = rom
            def read(s, a): return s.m[a]
            def write(s, a, v):
                if a < 0xF000 and a != 0x7804: s.m[a] = v
            def out(s, n, v): pass
            def inp(s, n): return 0
            def ef(s, n): return False
        b = Bus()
        b.m[0x7804] = 0x80 | (0x10 if rows == 31 else 0)         # the status register: MONITOR in bit 4
        for r in range(32): b.m[0x7000 + 64 * r:0x7000 + 64 * r + 64] = bytes([ord("A") + r]) * 64
        if fill: fill(b.m)
        b.m[0x77FE], b.m[0x77FF] = cursor
        b.m[0x0100:0x0104] = bytes([0xD4, 0xF2, 0x03, 0x00])
        c = CPU1802(b); c.P = 3; c.X = 2; c.R[2] = 0x6FF0; c.R[3] = 0x0100; c.R[4] = 0xFA7B; c.R[5] = 0xFA8D; c.D = ch
        n = 0
        while not (c.P == 3 and c.R[3] == 0x0103) and n < 200000: c.step(); n += 1
        assert c.R[3] == 0x0103 and c.R[2] == 0x6FF0, "the type routine did not come back to its caller as it was"
        return b.m, c.cycles

    @staticmethod
    def type_chars(chars, rows=25, cursor=(0x76, 0x00)):
        """type_char for each of chars in turn, the memory kept between them -> memory"""
        from s5emu.cpu import CPU1802
        with open(VG_ROM, "rb") as f: rom = f.read()
        class Bus:
            def __init__(s): s.m = bytearray(65536); s.m[0xF000:] = rom
            def read(s, a): return s.m[a]
            def write(s, a, v):
                if a < 0xF000 and a != 0x7804: s.m[a] = v
            def out(s, n, v): pass
            def inp(s, n): return 0
            def ef(s, n): return False
        b = Bus()
        b.m[0x7804] = 0x80 | (0x10 if rows == 31 else 0)
        b.m[0x7000:0x7800] = b"." * 0x800
        b.m[0x77FE], b.m[0x77FF] = cursor
        b.m[0x0100:0x0104] = bytes([0xD4, 0xF2, 0x03, 0x00])
        for ch in chars:
            c = CPU1802(b); c.P = 3; c.X = 2; c.R[2] = 0x6FF0; c.R[3] = 0x0100; c.R[4] = 0xFA7B; c.R[5] = 0xFA8D
            c.D = ch; n = 0
            while not (c.P == 3 and c.R[3] == 0x0103) and n < 200000: c.step(); n += 1
            assert c.R[3] == 0x0103 and c.R[2] == 0x6FF0, "the type routine did not come back to its caller as it was"
        return b.m

    def test_backspace_into_the_row_above_then_type(self):
        """QA, 2026-12-01: GBASIC wraps at column 64 with CR LF and its backspaces then take HBIOS's cursor back into the
        row above, to column 0 of an odd row (75C0 on NTSC, 7740 on the 5151's table). Letters typed there go on,
        one cell each: the clamp stops the cursor only at the exact cell past the bottom row (Ken: "Clamp and fix docs")"""
        for rows, cur, top in ((25, (0x76, 0x00), 0x75C0), (31, (0x77, 0x80), 0x7740)):
            m = self.type_chars([8] * 64 + [ord("A"), ord("B"), ord("C")], rows=rows, cursor=cur)
            self.assertEqual(bytes(m[top:top + 3]), b"ABC", "%d rows" % rows)
            self.assertEqual(m[0x77FE] << 8 | m[0x77FF], top + 3, "%d rows" % rows)

    def test_line_feed(self):
        """NTSC (MONITOR 0): rows 1-24 move up, row 24 is blanked, rows 25-31 (not on the screen) and the cursor kept
        at 77FE / 77FF are left alone; about 45 ms at 1.76 MHz (8 clocks a machine cycle). Unchanged by the 5151
        table but for the end test, which now asks vend for the bottom row (2026-12-01)"""
        m, cycles = self.type_char(10)
        for r in range(24): self.assertEqual(m[0x7000 + 64 * r], ord("A") + r + 1)
        self.assertEqual(bytes(m[0x7600:0x7640]), b" " * 64)
        for r in range(25, 31): self.assertEqual(m[0x7000 + 64 * r], ord("A") + r)
        self.assertEqual((m[0x77FE], m[0x77FF]), (0x76, 0x00))
        ms = cycles * 8 / 1.76e3
        self.assertLess(ms, 55.0); self.assertGreater(ms, 35.0)

    def test_line_feed_on_the_5151_table(self):
        """MDA (MONITOR 1, the IBM 5151's table, 64 x 31): rows 1-30 move up, row 30 (7780) is blanked, row 31 (77C0,
        not shown) and the cursor kept at 77FE / 77FF are left alone"""
        m, cycles = self.type_char(10, rows=31, cursor=(0x77, 0x80))
        for r in range(30): self.assertEqual(m[0x7000 + 64 * r], ord("A") + r + 1)
        self.assertEqual(bytes(m[0x7780:0x77C0]), b" " * 64)
        self.assertEqual(m[0x77C0], ord("A") + 31)
        self.assertEqual((m[0x77FE], m[0x77FF]), (0x77, 0x80))
        self.assertLess(cycles * 8 / 1.76e3, 70.0)

    def test_carriage_return_goes_to_the_bottom_row(self):
        """CR puts the cursor at the bottom row's start: 7600 on NTSC, 7780 on the 5151's table"""
        m, _ = self.type_char(13, cursor=(0x76, 0x05))
        self.assertEqual((m[0x77FE], m[0x77FF]), (0x76, 0x00))
        m, _ = self.type_char(13, rows=31, cursor=(0x77, 0x85))
        self.assertEqual((m[0x77FE], m[0x77FF]), (0x77, 0x80))


class Monitor5151(unittest.TestCase):
    """The IBM 5151 table (2026-12-01, Ken: "Add table and warning", "A: 64 x 31"): HBIOS reads MONITOR (7804 bit 4)
    at start and loads the NTSC table or the 5151's (hardware/video-g/DESIGN.md section 2)"""
    NTSC = [94, 64, 76, 8, 31, 6, 25, 28, 0, 7]
    MDA = [80, 64, 68, 10, 45, 2, 31, 39, 0, 7]

    def boot(self, monitor):
        m = VideoGMachine(cpu_rom=VG_ROM, monitor=monitor)
        for _ in range(300_000): m.step()
        return m

    def test_ntsc_jumper_loads_the_ntsc_table(self):
        m = self.boot("ntsc")
        self.assertEqual(m.video.reg[0:10], self.NTSC)
        self.assertEqual(m.video.geometry(), (64, 25))
        self.assertEqual(m.video.lines()[24].rstrip(), "test>")
        self.assertEqual(m.video.cursor(), (24, 5))
        self.assertEqual((m.video.reg[14], m.video.reg[15]), (0x06, 0x05))

    def test_mda_jumper_loads_the_5151_table(self):
        m = self.boot("mda")
        self.assertEqual(m.video.reg[0:10], self.MDA)
        self.assertEqual(m.video.geometry(), (64, 31))
        self.assertEqual(len(m.video.lines()), 31)
        self.assertEqual(m.video.lines()[30].rstrip(), "test>")
        self.assertEqual(m.video.cursor(), (30, 5))
        self.assertEqual((m.video.reg[14], m.video.reg[15]), (0x07, 0x85))
        self.assertEqual(bytes(m.video.vram[0x7FE:0x800]), bytes([0x77, 0x85]))     # the cursor kept, row 31 (not shown)

    def test_31_rows_scroll(self):
        """forty commands at the monitor on the 5151's table: the screen scrolls, the prompt stays on row 30"""
        m = self.boot("mda")
        for _ in range(40):
            m.kbd.queue.append(13)
            for _ in range(60_000): m.step()
        lines = m.video.lines()
        self.assertEqual(lines[30].rstrip(), "test>")
        self.assertEqual(sum(1 for l in lines if l.startswith("test>")), 31)

    def test_a_long_line_stops_past_the_bottom_rows_end(self):
        """HBIOS does not wrap: a line longer than the screen's 64 columns reaches the cell just past the bottom row, as
        before, and stays there (Ken, 2026-12-01: "Clamp and fix docs", after QA found that 123 characters at test> on
        the 5151's table reach VIDEO-G's registers at 7800: a Y at 7804 turned the text off). 130 characters: the
        control register stays 00, the 6845's table stays the 5151's, the cursor stays at 77C0 (row 31, not shown),
        the rest of row 31 and 77FE / 77FF hold only what HBIOS put there"""
        m = self.boot("mda")
        hidden = bytes(m.video.vram[0x7C0:0x800])
        for _ in range(130): m.kbd.queue.append(ord("Y"))
        for _ in range(400_000): m.step()
        self.assertEqual(m.video.ctrl, 0)                                   # text on, graphics off: 7804 untouched
        self.assertEqual(m.video.reg[0:10], self.MDA)
        self.assertEqual((m.video.reg[14], m.video.reg[15]), (0x07, 0xC0))
        self.assertEqual(bytes(m.video.vram[0x7FE:0x800]), bytes([0x77, 0xC0]))
        self.assertEqual(m.video.vram[0x7C0], ord("Y"))                     # the one cell past the row takes the rest
        self.assertEqual(bytes(m.video.vram[0x7C1:0x7FE]), hidden[1:0x3E])
        self.assertEqual(m.video.lines()[30], "test>" + "Y" * 59)

    def test_the_5151_picture_ends_at_248_lines(self):
        """TEXT gates the combined dots with the 6845's DE: at R6 = 31 the picture is 248 lines, the graphics page's
        last 8 lines are kept but not shown (DESIGN.md section 2)"""
        m = self.boot("mda")
        m.video.ctrl = 0x02                                  # graphics on
        m.video.pages[0][:] = bytes([0xFF]) * len(m.video.pages[0])
        pic = m.video.picture("screen")
        self.assertTrue(all(pic[247]) and not any(pic[248]) and not any(pic[255]))
        self.assertTrue(all(m.video.picture("gfx")[255]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
