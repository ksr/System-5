# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/cpu-card-rev-d-intro.md: the CPU card Rev D (ordered 2026-12-02, not built), drawn for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/cpu_d_figures.py    writes docs/manual/images/cpu-d-*.svg and the tinted render

The style is cardfig.py's, shared with YACC1-D and P32W, and the areas keep the colours of the Rev A page
(cpu_figures.py): the same job, the same colour on both pages, with teal added for LOADED. Every fact drawn here is
from the Rev D board and netlist (hardware/cpu/kicad/rev-d: cpu-rev-d.kicad_pcb, reports/netlist.net), its DESIGN.md,
docs/manual/bus.md, and the CDP1802 data sheet (figures 4 and 12; state codes 450 ns at most after clock 0, N lines
550; the DMA request sampled at clock 7 of every cycle).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, name_areas, Timing, AREA, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
from memory_figures import grid, band_label, key, block, edge_window, edge_key, tag   # noqa: E402
import cpu_figures as A                                                                # noqa: E402
from cpu_figures import led, LIT, DARK, DEPENDS, tinted_render                       # noqa: E402

name_areas(loaded="teal")       # the one area Rev A does not have

REPO = A.REPO
OUT = A.OUT
REV_D = os.path.join(REPO, "hardware", "cpu", "kicad", "rev-d")
PCB = os.path.join(REV_D, "cpu-rev-d.kicad_pcb")
RENDER = os.path.join(REV_D, "cpu-rev-d-populated-render-top.png")


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    f = Figure(1180, 520, "The CPU card Rev D among the 2026 machine's cards, and the three lines that command it")
    f.title_block("Any card can command the CPU card",
                  "Three open-collector bus lines: a card pulls one low to reset or pause the 1802, or to load a byte. Only the pullers are drawn.")
    cards = [
        ("CPU Rev D (this page)", ["the 1802, its clock,", "the boot ROM at", "F000-FFFF; power-on", "reset and SW1"],
         {"-RESET": "both", "-PAUSE": "in", "-DMAIN": "both"}, "this"),
        ("Memory card", ["RAM at 0000-6FFF,", "EPROM at 8000-EFFF"], {}, "off"),
        ("6845 video card", ["the screen at 7000,", "and the keyboard"], {}, "off"),
        ("IO panel", ["toggles, LEDs, hex", "displays, clock, serial;", "RUN/RESET, LOAD,", "RESET button;",
                      "the front panel's", "ribbon"], {"-RESET": "out", "-PAUSE": "out", "-DMAIN": "out"}, "off"),
        ("IDE/CF", ["the disk, through", "ports 2 and 3"], {}, "off"),
        ("Bus driver Rev C", ["a test card, driven", "from a computer over", "USB: MODE, DMA,", "step the clock"],
         {"-RESET": "out", "-PAUSE": "out", "-DMAIN": "out"}, "off"),
    ]
    lines = {"-RESET": 342, "-PAUSE": 362, "-DMAIN": 382}
    w, gap, x0, top, bot = 176, 13, 24, 92, 300
    f.rect(14, 326, 1152, 72, stroke=INK, fill="#fafafa", rx=4)
    for name, y in lines.items():
        f.path("M24,%g L1156,%g" % (y, y), CTRL, 3)
        tag(f, 1150, y + 4, name, color=CTRL, size=12, anchor="end", weight="bold")
    for i, (name, words, links, kind) in enumerate(cards):
        x = x0 + i * (w + gap)
        if kind == "this":
            f.rect(x, top, w, bot - top, stroke=INK, fill="#ffffff", sw=4, rx=6)
        else:
            f.area(x, top, w, bot - top, kind)
        f.text(x + w / 2, top + 26, name, size=14, anchor="middle", weight="bold")
        f.lines(x + 12, top + 54, words, size=12, gap=17)
        for j, ln in enumerate(("-RESET", "-PAUSE", "-DMAIN")):
            if ln not in links: continue
            lx, y2, d = x + 50 + j * 38, lines[ln], links[ln]
            if d == "out":
                f.wire([(lx, bot), (lx, y2)], CTRL, 2.5); f.dot(lx, y2, CTRL)
            elif d == "in":
                f.wire([(lx, y2), (lx, bot)], CTRL, 2.5); f.dot(lx, y2, CTRL)
            else:
                f.wire([(lx, y2), (lx, bot)], CTRL, 2.5, arrow="both"); f.dot(lx, y2, CTRL)
    f.text(24, 424, "The bus board Rev D: eight 36-pin slots. Positions 34 (-DMAIN) and 36 (-PAUSE) are new in 2026; "
           "-RESET (position 4) was on the 2005 bus too.", size=13, weight="bold")
    f.lines(24, 446, ["An arrow out of a card: it pulls the line low. Into a card: it reads it. RN1 on the CPU card and the "
                      "bus board's resistors pull each line high when no card holds it.",
                      "The CPU card pulls -RESET and -DMAIN (power-on, SW1: a boot reset, section 5) and only reads -PAUSE. The "
                      "front panel reaches the lines through the IO panel's ribbon."], size=12, gap=18)
    f.text(24, 500, "Not drawn: the other 33 positions (power, address, data, the strobes, the flags, SC0), which every "
           "card shares.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "cpu-d-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def clock():
    f = Figure(1100, 470, "The CPU card Rev D's clock: the 4 MHz oscillator, U4A dividing by two, and JP1")
    f.title_block("4 MHz in, 2 MHz to the 1802",
                  "U4A's inverted output is wired to its own D input, so every rising edge of the 4 MHz clock toggles it.")
    t = Timing(f, 24, 104, 80, row_h=64, name_w=220)
    n = 8                                       # eight periods of the 4 MHz (250 ns each): 2 µs
    for i in range(n + 1):
        f.path("M%g,%g L%g,%g" % (t.X(i), 94, t.X(i), 236), "#e5e7eb", 1, dash="4 4")
    f.text(t.X(0), 88, "0", size=12, anchor="middle", color=MUTED)
    f.text(t.X(n), 88, "2 µs", size=12, anchor="middle", color=MUTED)
    t.signal("X1 OSC, 4 MHz", [(i + h * 0.5, i + h * 0.5 + 0.5, 1 - h) for i in range(n) for h in (0, 1)], CTRL)
    t.signal("U4A Q: CLK_INT", [(i, i + 1, (i + 1) % 2) for i in range(n)], CTRL)
    for i in range(n):
        f.path("M%g,%g L%g,%g" % (t.X(i), 112, t.X(i), 166), CTRL, 1.2, dash="2 3")
    f.text(t.X(n) + 12, 138, "every rising edge", size=12, color=CTRL)
    f.text(t.X(n) + 12, 154, "toggles U4A", size=12, color=CTRL)
    f.text(t.X(n) + 12, 206, "2 MHz: 500 ns", size=12, color=CTRL)
    f.text(t.X(n) + 12, 222, "a period", size=12, color=CTRL)
    # JP1 as a three-pin header, the shunt on INT
    x0, y0, p = 300, 330, 60
    names = [("1", "CLK_INT", "from U4A: 2 MHz"), ("2", "CLOCK", "to the 1802's clock pin"),
             ("3", "CLK_EXT", "from J2 pin 1, through U7A")]
    f.text(x0 - 40, y0 - 52, "JP1 CLK, a three-pin header (one jumper)", size=15, weight="bold")
    f.rect(x0 - 22, y0 - 22, 2 * p + 44, 44, stroke=INK, fill="#f3f4f6", rx=4)
    f.rect(x0 - 14, y0 - 16, p + 28, 32, stroke=INK, fill="#1f2937", rx=5)                   # the shunt on 1-2
    f.rect(x0 + p - 14, y0 - 16, p + 28, 32, stroke=MUTED, fill="none", rx=5, dash="5 4")     # the other place
    for i, (pin, net, what) in enumerate(names):
        x = x0 + i * p
        f.circle(x, y0, 7, stroke="#b45309", fill="#facc15", sw=2)
        f.text(x, y0 + 44, pin, size=13, anchor="middle", weight="bold")
        f.text(x, y0 + 62, net, size=12, anchor="middle", mono=True)
    f.text(x0 + p / 2, y0 - 26, "INT (fitted)", size=12, anchor="middle", weight="bold")
    f.text(x0 + 1.5 * p, y0 + 92, "EXT: the jumper here", size=12, anchor="middle", color=MUTED)
    f.lines(640, 300, ["INT: the 1802 runs at 2 MHz from X1.",
                       "EXT: it runs from whatever comes in on pin 1 of",
                       "J2 DEBUG, squared up by a Schmitt inverter (U7A);",
                       "R2 holds that pin low with no cable plugged in.",
                       ("The 1802 is static: it may be stopped between any", {"color": MUTED}),
                       ("two edges, so the bus driver can step it.", {"color": MUTED})], size=13, gap=20)
    f.save(os.path.join(OUT, "cpu-d-clock.svg"))


# ---------------------------------------------------------------------------------------------------------------
# The six LEDs as they sit along the top edge with the card standing, left to right (LED1 ... LED6)
LEDS_D = ["PWR", "Q", "PAUSE", "RESET", "ROM", "RAM"]


def modes():
    f = Figure(1100, 700, "The 1802's four modes on CPU Rev D, set by -RESET and -PAUSE, with the card's six LEDs in each")
    f.title_block("Four modes from two bus lines: -RESET and -PAUSE",
                  "Each square is one mode: what the 1802 does, who pulls the lines to get there, and how the LEDs look.")
    cx0, cy0, cw, chh = 190, 150, 450, 220
    for j, s in enumerate(("-RESET high", "-RESET low")):
        f.text(cx0 + j * cw + cw / 2, cy0 - 16, s, size=15, anchor="middle", weight="bold", color=CTRL, mono=True)
    for i, s in enumerate(("-PAUSE high", "-PAUSE low")):
        f.text(cx0 - 16, cy0 + i * chh + chh / 2 + 5, s, size=15, anchor="end", weight="bold", color=CTRL, mono=True)
    cells = {   # (-RESET, -PAUSE): name, what the 1802 does, who pulls, LEDs
        (1, 1): ("run", "runs the program", ["nobody pulls: RN1 and the bus board", "hold both lines high"],
                 [LIT, DEPENDS, DARK, DARK, DEPENDS, DEPENDS]),
        (0, 1): ("reset", "stops; sets Q, P, X and R0 to 0: will start at 0000",
                 ["power-on, SW1, the IO panel's RUN/RESET", "toggle or RESET button, the bus driver"],
                 [LIT, DARK, DARK, LIT, DEPENDS, DEPENDS]),
        (1, 0): ("pause", "stops between two clock edges, and holds",
                 ["the IO panel's LOAD toggle with RUN on;", "the bus driver"],
                 [LIT, DEPENDS, LIT, DARK, DEPENDS, DEPENDS]),
        (0, 0): ("load", "writes a byte to memory at each -DMAIN",
                 ["the IO panel: LOAD on, RUN/RESET at", "RESET; the bus driver"],
                 [LIT, DEPENDS, LIT, LIT, DEPENDS, LIT]),
    }
    for (rst, pause), (name, what, who, leds) in cells.items():
        x = cx0 + (0 if rst else cw)
        y = cy0 + (0 if pause else chh)
        f.rect(x + 6, y + 6, cw - 12, chh - 12, stroke=INK, fill="#ffffff" if name == "run" else "#fafafa",
               sw=3 if name == "run" else 1.5, rx=8)
        f.text(x + 26, y + 40, name.upper(), size=20, weight="bold")
        f.text(x + 26, y + 64, what, size=13)
        f.lines(x + 26, y + 88, who, size=12, gap=16, color=CTRL)
        for k, lab in enumerate(LEDS_D):
            led(f, x + 52 + k * 70, y + 152, leds[k], lab)
    led(f, 40, 642, LIT, ""); f.text(60, 647, "lit", size=13)
    led(f, 120, 642, DARK, ""); f.text(140, 647, "dark", size=13)
    led(f, 214, 642, DEPENDS, ""); f.text(234, 647, "depends: on the program, or on what was done before", size=13)
    f.lines(24, 678, ["The LEDs left to right as they sit along the top edge with the card standing; RAM is START FROM RAM, "
                      "lit while LOADED is set (section 7). ROM is lit after a boot reset (section 6)."],
            size=12, color=MUTED)
    f.save(os.path.join(OUT, "cpu-d-modes.svg"))


# ---------------------------------------------------------------------------------------------------------------
def boot_map():
    f = Figure(1060, 800, "CPU Rev D's memory map just after a reset, and after the first address of 8000 or above")
    f.title_block("The boot ROM below 8000 and at F000-FFFF, then only at F000-FFFF",
                  "U4B makes the switch: CLEAR clears it (BOOT_PEND high), and the first rising edge of LA15 sets it.")
    top, bot, w = 130, 690, 230
    k = (bot - top) / 16.0

    def Y(a): return bot - a / 0x1000 * k
    xs = (150, 640)
    heads = (("Just after a reset", "BOOT_PEND high: -VMA high below 8000 and at F000-FFFF"),
             ("After the first address of 8000 or above", "BOOT_PEND low: -VMA high only at F000-FFFF"))
    for col, x in enumerate(xs):
        f.text(x + w / 2, top - 34, heads[col][0], size=15, anchor="middle", weight="bold")
        f.text(x + w / 2, top - 14, heads[col][1], size=12, anchor="middle", color=CTRL)
        for b in range(16):
            y0 = Y((b + 1) * 0x1000)
            rom = (col == 0 and b < 8) or b == 0xF
            block(f, x, y0, w, k, "rom" if rom else None)
            if rom:
                f.text(x + w / 2, y0 + k / 2 + 5, "boot ROM U3, its bytes 000-FFF", size=12, anchor="middle",
                       color=AREA["rom"][0], weight="bold" if b in (0, 0xF) else "normal")
            else:
                who = "the video card" if b == 7 else ("memory card: RAM" if b < 7 else "memory card: EPROM")
                if col == 0: who = "memory card: EPROM *"
                f.text(x + w / 2, y0 + k / 2 + 5, who, size=12, anchor="middle", color=MUTED)
        f.rect(x, top, w, bot - top, stroke=INK, sw=2, rx=0)
        for b in range(16):
            f.text(x - 10, Y(b * 0x1000) - k / 2 + 5, "%X000" % b, size=12, anchor="end", mono=True)
    ax, ay = xs[0] + w + 20, Y(0x8000)
    f.wire([(ax, ay), (xs[1] - 70, ay)], INK, 3)
    f.text(ax + 8, ay - 10, "LA15 rises", size=14, weight="bold")
    f.lines(ax + 8, ay - 110, ["The 1802 starts at 0000.", "HBIOS's first bytes, F8 F0 B0,", "load F0 into the high byte of",
                               "R0, the program counter: the", "next fetch is from F003."], size=12, gap=16)
    f.lines(ax + 8, ay + 26, [("F003: LA15 goes to 1 for the", {"weight": "bold"}),
                              ("first time and clocks U4B.", {"weight": "bold"}),
                              ("WIN_L keeps the ROM there:", {"weight": "bold"}),
                              ("its byte 003, the next one.", {"weight": "bold"})], size=12, gap=16)
    f.lines(ax + 8, ay + 110, ["The 2732 sees A0-A7 and", "LA8-LA11: 0003 and F003 are", "the same byte of the chip."],
            size=12, gap=16, color=MUTED)
    f.legend(24, 744, [("rom", "the boot ROM (U3) answers; -VMA high, the memory cards keep off"),
                       ("off", "another card answers; -VMA low")], size=13)
    f.lines(24, 704, ["* An address of 8000-EFFF has A15 = 1: LA15 rises while TPA is high and clocks U4B in that same cycle, "
                      "so the memory card answers it, never the boot ROM."], size=12, color=MUTED)
    f.lines(24, 776, ["Only with LOADED clear. With LOADED set (section 7) the left-hand map never happens: after a reset "
                      "the 1802 starts in RAM at 0000."], size=12, color=MUTED)
    f.save(os.path.join(OUT, "cpu-d-boot-map.svg"))


# ---------------------------------------------------------------------------------------------------------------
def loaded():
    f = Figure(1060, 470, "CPU Rev D's LOADED flag: what sets it, what clears it, and what a reset starts in each state")
    f.title_block("LOADED: one flip-flop decides what a reset starts",
                  "U8A. Set by LOAD mode at its preset, cleared by a boot reset at its clear; nothing else changes it.")
    bw, bh, y = 330, 150, 170
    xl, xr = 90, 640
    for x, head, rows, lamp in ((xl, "LOADED clear", ["a reset starts HBIOS:", "the boot map is on (section 6)"], DARK),
                                (xr, "LOADED set", ["a reset starts the program", "in RAM at 0000; the ROM still",
                                                    "answers at F000-FFFF"], LIT)):
        f.area(x, y, bw, bh, "loaded", sw=2.5, rx=10)
        f.text(x + 24, y + 36, head, size=18, weight="bold")
        f.lines(x + 24, y + 64, rows, size=13, gap=19)
        led(f, x + bw - 40, y + 34, lamp, "")
        f.text(x + bw - 14, y + 70, "START FROM RAM", size=10, anchor="end", weight="bold")
    # set: clear -> set across the top; clear: set -> clear across the bottom
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (xl + bw, y + 40, 520, y - 10, 540, y - 10, xr, y + 40), CTRL, 3, arrow="end")
    f.text(530, y - 22, "LOAD mode: -RESET and -PAUSE low together", size=13, anchor="middle", weight="bold", color=CTRL)
    f.text(530, y - 4, "(U5D: LOAD_L to the preset)", size=12, anchor="middle", color=MUTED)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (xr, y + bh - 40, 540, y + bh + 50, 520, y + bh + 50, xl + bw, y + bh - 40),
           CTRL, 3, arrow="end")
    f.text(530, y + bh + 58, "power-on, or any boot reset (SW1 only while -PAUSE is high)", size=13, anchor="middle", weight="bold", color=CTRL)
    f.text(530, y + bh + 76, "(U6B: BOOT_L to the clear)", size=12, anchor="middle", color=MUTED)
    # the loops: a plain reset (or a pause) leaves it
    for x in (xl, xr):
        cx = x + bw / 2
        f.path("M%g,%g C%g,%g %g,%g %g,%g" % (cx - 40, y + bh, cx - 60, y + bh + 70, cx + 60, y + bh + 70, cx + 40, y + bh),
               INK, 2, arrow="end")
        f.text(cx, y + bh + 84, "a plain reset, or a pause:", size=12, anchor="middle")
        f.text(cx, y + bh + 100, "unchanged", size=12, anchor="middle")
    f.lines(24, 448, ["A plain reset is -RESET alone (the IO panel's RUN/RESET toggle); a boot reset is -RESET and -DMAIN "
                      "together, -PAUSE high (section 5)."], size=12, color=MUTED)
    f.save(os.path.join(OUT, "cpu-d-loaded.svg"))


# ---------------------------------------------------------------------------------------------------------------
# One byte loaded in LOAD mode at 2 MHz (T = 500 ns), from the CDP1802 data sheet (table 2, figures 4 and 12) and
# docs/manual/bus.md, "Loading": in LOAD mode the 1802 makes IDLE cycles (S1: memory reads M(R0 - 1) onto the bus,
# -MRD low, no TPA, TPB as always) until its DMA IN pin is low at clock 7; the next cycle is DMA IN (S2: SC0 low, -MRD
# high, the byte on the bus written to M(R0) by -MWR, R0 + 1). State codes change at most 450 ns after clock 0;
# -MWR low from clock 5 to clock 7 (+300 ns), -MRD low by 1.5T + 300 ns and high again 300 ns after clock 8.
T2 = 500.0
N2 = lambda ns: ns / T2
SC = N2(450)
MR, MW = 1.5 + N2(300), N2(300)


def dma_in():
    f = Figure(1180, 840, "One byte loaded by DMA in LOAD mode on CPU Rev D: the request, the DMA cycle, and the write")
    f.title_block("DMA in: one byte, one cycle",
                  "Three bus cycles of 8 clocks (500 ns each at 2 MHz): idle, DMA IN, idle. The 1802 samples its DMA IN pin at clock 7.")
    t = Timing(f, 24, 150, 34, row_h=58, name_w=200)
    n = 24
    for i in range(n + 1):
        f.path("M%g,%g L%g,%g" % (t.X(i), 128, t.X(i), 612), "#e5e7eb" if i % 8 else "#9ca3af", 1 if i % 8 else 1.6,
               dash="4 4")
        f.text(t.X(i), 122, str(i % 8), size=11, anchor="middle", color=MUTED, weight="bold")
    for c, (a, s) in enumerate(((0, "IDLE (S1)"), (8, "DMA IN (S2)"), (16, "IDLE (S1)"))):
        f.text((t.X(a) + t.X(a + 8)) / 2, 100, s, size=14, anchor="middle", weight="bold")
    # the sampling instants
    for c in (7, 15, 23):
        f.path("M%g,%g L%g,%g" % (t.X(c), 150, t.X(c), 612), CTRL, 1.5, dash="2 3")
        tag(f, t.X(c), 144, "DMA IN sampled", color=CTRL, size=10, anchor="middle")
    DM_DN, DM_UP = 3.0, 8 + SC + N2(60)              # a card asks at clock 3; the IO panel lets go as SC0 falls
    r = t.signal("-DMAIN (bus)", [(0, DM_DN, 1), (DM_DN, DM_UP, 0), (DM_UP, n, 1)], CTRL)
    r = t.signal("SC0", [(0, 8, 1), (8 + SC, 16, 0), (16 + SC, n, 1)], CTRL)
    edge_window(t, r, 8, 8 + SC, False); edge_window(t, r, 16, 16 + SC, True)
    r = t.signal("TPA", [(0, 9 + N2(200), 0), (9 + N2(300), 10 + N2(200), 1), (10 + N2(300), n, 0)], CTRL)
    edge_window(t, r, 9 + N2(200), 9 + N2(300), True); edge_window(t, r, 10 + N2(200), 10 + N2(300), False)
    r = t.signal("-MRD", [(0, 0, 0), (MW, 1.5, 1), (MR, 8, 0), (8 + MW, 16 + 1.5, 1), (16 + MR, n, 0)], CTRL)
    edge_window(t, r, 0, MW, True); edge_window(t, r, 1.5, MR, False)
    edge_window(t, r, 8, 8 + MW, True); edge_window(t, r, 16 + 1.5, 16 + MR, False)
    r = t.signal("-MRW", [(0, 13, 1), (13 + MW, 15, 0), (15 + MW, n, 1)], CTRL)
    edge_window(t, r, 13, 13 + MW, False); edge_window(t, r, 15, 15 + MW, True)
    r = t.signal("A0-A7", [(0, 0.5, "x"), (0.5, 8, "bus"), (8, 8.5, "x"), (8.5, 16, "bus"), (16, 16.5, "x"),
                           (16.5, n, "bus")], ADDR)
    band_label(t, r, 0.5, 8, "R0 - 1", ADDR); band_label(t, r, 8.5, 16, "R0 = 0000", ADDR)
    band_label(t, r, 16.5, n, "R0 - 1 = 0000", ADDR)
    r = t.signal("D0-D7", [(0, 1.5, "z"), (1.5, 3, "x"), (3, 8, "bus"), (8, 8 + SC, "x"), (8 + SC, 15 + MW, "bus"),
                           (15 + MW, 16 + MR, "z"), (16 + MR, 19, "x"), (19, n, "bus")], DATA)
    band_label(t, r, 3, 8, "memory", DATA); band_label(t, r, 8 + SC, 15 + MW, "the card's byte", DATA)
    band_label(t, r, 19, n, "the byte, read back", DATA)
    r = t.signal("R0 (inside)", [(0, 16, "bus"), (16, n, "bus")], INK)
    band_label(t, r, 0, 16, "0000", INK); band_label(t, r, 16, n, "0001", INK)
    # what happens where
    f.lines(t.X(7) - 4, 640, ["clock 7: DMA IN is low,", "so the next cycle is DMA"], size=12, gap=16, color=CTRL,
            anchor="end")
    f.lines(t.X(8) + 8, 640, ["SC0 falls: the IO panel", "lets -DMAIN go"], size=12, gap=16, color=CTRL)
    f.lines(t.X(15) - 4, 690, ["clock 7 of the DMA cycle: -DMAIN", "must be high by now, or a second", "cycle follows"],
            size=12, gap=16, color=CTRL, anchor="end")
    f.lines(t.X(15) + 30, 690, ["-MRW rises: the byte is written", "to 0000, and R0 steps to 0001"], size=12, gap=16)
    f.lines(24, 756, ["S1 and S2 are the 1802's state codes: S1 executing (in load mode, an idle cycle), S2 a DMA cycle. In an idle "
                      "cycle of load mode the 1802 gives no TPA (data sheet, table 2)",
                      "and reads the byte at R0 - 1, the one just loaded, which nothing uses; before the first byte that is "
                      "FFFF, in the ROM. TPB comes in every cycle and is not drawn."], size=12, gap=17, color=MUTED)
    key(f, 24, 816, ["bus", "x", "z"])
    edge_key(f, 650, 816)
    f.save(os.path.join(OUT, "cpu-d-dma-in.svg"))


# ---------------------------------------------------------------------------------------------------------------
def flags():
    f = Figure(1000, 600, "CPU Rev D's flag jumpers JP2-JP5 as they stand in the machine, set straight across")
    f.title_block("Four bus flag lines, four 1802 flag inputs",
                  "Each block picks the bus line one flag input reads. Drawn as the card stands: J1 at the bottom, these blocks near the right-hand edge.")
    lines_ = ["-EF1", "-EF2", "-EF3", "-EF"]
    blocks = [("JP5", "EF4", 3), ("JP4", "EF3", 2), ("JP3", "EF2", 1), ("JP2", "EF1", 0)]   # top to bottom, standing
    use = {"EF1": ", the IO panel's INPUT button", "EF2": "", "EF3": ", the video card's key-ready flag",
           "EF4": ", the 2005 bus's flag line"}
    x0, p, y0, step = 360, 34, 120, 96
    for i, (jp, ef, pick) in enumerate(blocks):
        y = y0 + i * step
        f.text(x0 - 30, y + 25, jp, size=16, anchor="end", weight="bold")
        f.text(x0 - 30, y + 43, "to the 1802's %s" % ef, size=12, anchor="end", color=MUTED)
        f.rect(x0 - 18, y - 4, 4 * p + 2, 2 * p + 4, stroke=INK, fill="#f3f4f6", rx=4)
        # the shunt: across the chosen position, joining its bus line (lower pin) to CPU_EFn (upper pin)
        f.rect(x0 + pick * p - 12, y + 2, 24, p + 24, stroke=INK, fill="#1f2937", rx=5)
        for j in range(4):
            for row in (0, 1):
                f.circle(x0 + j * p, y + 14 + row * p, 6, stroke="#b45309", fill="#facc15", sw=2)
        f.path("M%g,%g L%g,%g" % (x0 - 6, y + 14, x0 + 3 * p + 6, y + 14), CTRL, 1.5)
        f.text(x0 + 4 * p, y + 19, "CPU_%s (one input, all four pins joined)" % ef, size=12, color=CTRL)
        f.text(x0 + 4 * p, y + 14 + p + 5, "the bus line picked: %s%s" % (lines_[pick], use[ef]), size=12, weight="bold")
    for j, nm in enumerate(lines_):
        f.text(x0 + j * p, y0 + 3 * step + 2 * p + 26, nm, size=12, anchor="middle", mono=True, weight="bold", color=CTRL)
    f.text(x0 - 30, y0 + 3 * step + 2 * p + 26, "bus lines (the lower row of every block)", size=12, anchor="end",
           color=MUTED)
    f.lines(24, 558, ["As set for the 2026 machine. With no jumper, RN2 holds the input high: no flag. "
                      "With the 2005 IO card,",
                      "whose keyboard flag reaches only -EF, JP4 would take -EF instead."], size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "cpu-d-flags.svg"))


# ---------------------------------------------------------------------------------------------------------------
GROUPS = {
    "cpu": ["U1", "J1", "J2", "JP2", "JP3", "JP4", "JP5", "RN1", "RN2", "R1", "R2", "R9", "R10"] +
           ["C%d" % i for i in range(1, 13)],
    "clock": ["X1", "U4", "JP1"],
    "reset": ["U7", "U9", "U10", "U11", "U12", "SW1"],
    "latch": ["U2"],
    "rom": ["U3"],
    "vma": ["U5", "U6"],
    "loaded": ["U8"],
    "led": ["LED%d" % i for i in range(1, 7)] + ["R%d" % i for i in range(3, 9)],
}
TAG = {"U1": "U1\nCDP1802", "J1": "J1 bus", "J2": "J2\nDEBUG", "U2": "U2\n74HCT373", "U3": "U3\n2732 ROM",
       "U4": "U4\n74HCT74", "U5": "U5\n74HCT00", "U6": "U6\n74HCT20", "U7": "U7\n74HCT14", "U8": "U8\n74HCT74",
       "U9": "U9\n74HCT14", "U11": "U11\n74HC03", "X1": "X1\n4 MHz"}
NO_TAG = {"R%d" % i for i in range(1, 11)} | {"C%d" % i for i in range(1, 13)} | {"RN1", "RN2"} | \
         {"LED%d" % i for i in range(1, 7)} | {"JP2", "JP3", "JP4", "JP5"}
KEY = [("cpu", "the 1802, J1 (bus), J2 DEBUG, the flag jumpers JP2-JP5, pull-ups, capacitors"),
       ("clock", "clock: X1, U4A (÷2), JP1"), ("reset", "run control and reset: U7, U9, U10, U11, U12, SW1"),
       ("latch", "address latch U2"), ("rom", "boot ROM U3"), ("vma", "boot map and -VMA: U5, U6"),
       ("loaded", "LOADED and the DMA interlock: U8"), ("led", "LEDs")]
NOTE = ["The card is not built: this is a render of the board as ordered.",
        "Shared chips take the colour of the area named first for them: U4B is",
        "the boot map's flip-flop; U5D and U6B make LOADED's set and clear;",
        "U7A squares the outside clock; U11C, U11D and U9A are the DMA",
        "interlock; U9D and U9E carry SC0; U9F drives the Q LED. U10 and U12",
        "are the two DS1813s. R2 pulls the outside clock pin down."]


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    clock()
    modes()
    boot_map()
    loaded()
    dma_in()
    flags()
    tinted_render(PCB, RENDER, GROUPS, TAG, NO_TAG, KEY, NOTE, "cpu-rev-d-areas.png")
    print("written to", OUT)


if __name__ == "__main__":
    main()
