# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/video-6845-kbd-card-intro.md: the 6845 video card Rev B-Clean-Keyboard (ordered
2026-12-02, not built), drawn for a builder or a hobbyist who has never seen System-5.

    python3 tools/figures/video6845kbd_figures.py    writes docs/manual/images/video-kbd-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from the card's netlist
(hardware/video-6845/kicad/rev-b-clean-keyboard/reports/netlist.net) and README: IC2 (74LS373) latches A8-A15 from the
bus at TPA; IC4 (74LS85) compares A12-A15 with SV1, its A=B input from -VMA through IC6; IC5A = NAND(A=B, A11) is
-UPPER, IC5B (A=B and not A11) the RAM's select; IC15 (74HCT138) G2A = -UPPER, G2B = A10, A = A1, B = A2: Y0 -CRTCCS
(IC3 pin 25), Y1 -SELKEY, Y2 -SELSTAT; IC16 ORs them with -MRD into -RDKEY (IC19's OE) and -RDSTAT (IC20's enables),
and KRDT = OR(-RDKEY, TPBN); IC17 TPBN = NOT TPB, KCLR = AND(KRDT, -RESET) on IC18B's clear, RESETH = NOT -RESET;
IC18A: clear on ground, -MRW on its preset, Q = CRTE on IC3 pin 23; IC3 pin 22 (R/W) on ground; IC18B clocked by
LDDATA (IC21 pin 12), Q = KREADY to IC20 (D0), IC21 pin 16 and IC22 9 -> 8 = EFOC on JP1's even pins; JP1's odd pins
-EF1, -EF2, -EF3 (J1 31-33), -EF (J1 25, R11 10k); IC22 13 -> 12 = MRST, IC21's reset. CPU Rev D's JP4 joins one of
-EF1..-EF3, -EF to the 1802's EF3 (U1 pin 22).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, Timing, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                                         # noqa: E402

for k, area, line in (("blue", ("#1d4ed8", "#dbeafe"), "#60a5fa"), ("purple", ("#7e22ce", "#f3e8ff"), "#c084fc"),
                      ("lilac", ("#a855f7", "#faf5ff"), "#e9d5ff"), ("green", ("#15803d", "#dcfce7"), "#4ade80"),
                      ("darkgreen", ("#14532d", "#bbf7d0"), "#16a34a")):
    AREA.setdefault(k, area); RENDER.setdefault(k, line); A.RENDER_LINE.setdefault(k, line)
name_areas(vid="blue", dec="purple", strobe="lilac", crte="yellow", kbd="green", latch="darkgreen", led="off",
           bus="grey")

REPO = A.REPO
OUT = A.OUT
REV = os.path.join(REPO, "hardware", "video-6845", "kicad", "rev-b-clean-keyboard")
PCB = os.path.join(REV, "video-6845-rev-b-clean-keyboard.kicad_pcb")
RENDER_PNG = os.path.join(REV, "video-6845-rev-b-clean-keyboard-populated-render-top.png")

GROUPS = {
    "vid": ["IC%d" % i for i in range(1, 15)] + ["Q1", "SV1", "RN1", "J2"] + ["R%d" % i for i in range(2, 7)],
    "dec": ["IC15"],
    "strobe": ["IC16", "IC17"],
    "crte": ["IC18"],
    "kbd": ["IC21", "Y1", "J3", "F1", "R8", "R9", "J4", "R7", "R10", "C24", "C25", "C26"],
    "latch": ["IC19", "IC20", "IC22", "JP1", "R11"],
    "led": ["LED1", "R1"],
}
TAG = {"IC1": "IC1 RAM", "IC3": "IC3 6845", "IC12": "IC12 ROM", "J2": "J2 video", "SV1": "SV1",
       "IC15": "IC15", "IC16": "IC16", "IC17": "IC17", "IC18": "IC18", "IC19": "IC19", "IC20": "IC20",
       "IC21": "IC21 ATmega", "IC22": "IC22", "J3": "J3 PS/2", "J4": "J4 FTDI", "JP1": "JP1", "LED1": "PWR"}
NO_TAG = ({"IC%d" % i for i in (2, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14)}
          | {"R%d" % i for i in range(1, 12)} | {"Q1", "RN1", "Y1", "F1", "C24", "C25", "C26"})
KEY = [("vid", "the 2005 video circuit, as on Rev B"),
       ("dec", "IC15, the register decoder"),
       ("strobe", "IC16 and IC17, the read strobes and KEY-READY's clear"),
       ("crte", "IC18: half makes the 6845's E, half is KEY-READY"),
       ("kbd", "the keyboard controller: ATmega, crystal, PS/2, FTDI"),
       ("latch", "the key latch, status buffer, flag driver, JP1"),
       ("led", "the power LED")]
NOTE = ["Drawn from the board layout, the card standing as in",
        "the machine (the bus connector at the bottom).",
        "The bypass capacitors are not tinted. IC18 is one",
        "chip in two areas: its A half makes the 6845's E,",
        "its B half is the KEY-READY flip-flop."]


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    f = Figure(1100, 560, "The 2026 machine seen from the side: cards standing in the bus board, this card with a PS/2 "
                          "keyboard and a monitor plugged into its top edge, and the path of a key to the CPU card")
    f.title_block("Where the card sits: the console of the 2026 machine",
                  "Seen from the side, not to scale. The card may stand in any slot of the bus board Rev D. Not drawn: the front "
                  "panel (not a bus card) and the bus driver (fitted only with the CPU card out).")
    base = 470
    f.rect(60, base, 900, 10, stroke=INK, fill="#3f6212", rx=1)
    f.text(510, base + 32, "the bus board Rev D, lying flat", size=12, anchor="middle", color=MUTED)
    xs = [160, 280, 400, 520, 640]
    names = ["CPU card", "memory", "IDE / CF", "IO panel", "this card"]
    for i, (x, n) in enumerate(zip(xs, names)):
        me = i == len(xs) - 1
        h = 260
        f.rect(x - 6, base - 22, 12, 22, stroke=INK, fill="#111827", rx=1)
        f.rect(x - 3, base - 22 - h, 6, h + 14, stroke=INK if not me else "#1d4ed8",
               fill="#15803d" if not me else "#1d4ed8", sw=1.5 if not me else 2.5, rx=1)
        for dy in (40, 110, 180):
            f.rect(x - 33, base - 22 - h + dy, 30, 40, stroke="#4b5563", fill="#d1d5db", rx=2)
        f.text(x, base + 54, n, size=13, anchor="middle", weight="bold" if me or i == 0 else "normal",
               color=INK if me or i == 0 else MUTED)
    top = base - 22 - 260
    cx = xs[-1]
    # the PS/2 socket and the RCA jack at the top edge of this card
    f.rect(cx - 14, top - 18, 28, 16, stroke=INK, fill="#a78bfa", rx=3)
    f.text(cx + 22, top - 6, "J3 PS/2", size=12, weight="bold")
    f.rect(cx - 10, top + 2, 20, 14, stroke=INK, fill="#facc15", rx=3)
    f.text(cx - 18, top + 14, "J2 video", size=12, weight="bold", anchor="end")
    # the keyboard and the monitor
    f.rect(820, 120, 200, 50, stroke=INK, fill="#f3f4f6", rx=8)
    f.text(920, 150, "PS/2 keyboard", size=14, anchor="middle", weight="bold")
    f.rect(820, 230, 200, 130, stroke=INK, fill="#111827", rx=10)
    f.rect(836, 244, 168, 92, stroke="#4b5563", fill="#064e3b", rx=4)
    f.text(920, 296, "monitor", size=14, anchor="middle", weight="bold", color="#d1fae5")
    f.text(920, 380, "composite video", size=12, anchor="middle", color=MUTED)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (cx, top - 18, cx, 80, 760, 80, 820, 140), "#6b7280", 4)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (cx, top + 9, 720, top + 9, 760, 300, 820, 300), "#6b7280", 4)
    # the key's path
    f.wire([(cx - 40, top + 40), (cx - 40, base - 40)], DATA, 3)
    f.wire([(cx - 40, base - 40), (cx - 40, base - 6), (xs[0] + 14, base - 6), (xs[0] + 14, base - 60),
            (xs[0] + 5, base - 60)], DATA, 3, arrow="end")
    f.lines(60, 140, ["The path of a key (green): the keyboard sends it over PS/2, the ATmega on this card turns it into",
                      "ASCII, and the 1802 on the CPU card reads it from 7802, over the bus."], size=12.5, gap=17,
            color=DATA)
    f.text(xs[0] + 22, base - 66, "the 1802", size=12, color=DATA, weight="bold")
    f.save(os.path.join(OUT, "video-kbd-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def bar(f, x, y, w, h_px_per_k, blocks, title, sub):
    """A vertical memory bar: blocks are (from, to, label, fill, stroke); addresses grow downwards."""
    f.text(x + w / 2, y - 34, title, size=15, anchor="middle", weight="bold")
    f.text(x + w / 2, y - 16, sub, size=12, anchor="middle", color=MUTED)
    for a, b, lab, fill, stroke in blocks:
        y0 = y + (a - 0x7000) / 1024 * h_px_per_k
        y1 = y + (b + 1 - 0x7000) / 1024 * h_px_per_k
        f.rect(x, y0, w, y1 - y0, stroke=stroke, fill=fill, sw=2, rx=2)
        for i, t in enumerate(lab):
            f.text(x + w / 2, (y0 + y1) / 2 + 5 + (i - (len(lab) - 1) / 2) * 18, t, size=13, anchor="middle",
                   weight="bold" if i == 0 else "normal")
        f.text(x - 8, y0 + 5, "%04X" % a, size=12, anchor="end", mono=True)
    f.text(x - 8, y + 4 * h_px_per_k + 5, "8000", size=12, anchor="end", mono=True, color=MUTED)


def memory_map():
    f = Figure(1100, 620, "Block 7, 7000-7FFF, as two bars: on Rev B the 6845 fills all of 7800-7FFF; on this card "
                          "7800-7BFF holds the 6845, the key and the status in groups of eight, and 7C00-7FFF is empty")
    f.title_block("Block 7, on Rev B and on this card",
                  "Addresses grow downwards. Colours as in the area picture: blue the 2005 circuit, purple IC15's range. "
                  "A read where the card puts nothing reads FF.")
    ram = ("#dbeafe", "#1d4ed8")
    crt = ("#dbeafe", "#1d4ed8")
    none = ("#ffffff", "#9ca3af")
    y, k = 130, 108
    bar(f, 110, y, 200, k, [(0x7000, 0x77FF, ["text RAM", "IC1: 2K of its 4K"], *ram),
                            (0x7800, 0x7FFF, ["the 6845", "its two registers,", "over and over"], *crt)],
        "Rev B (2005)", "the card in the machine today")
    bar(f, 450, y, 200, k, [(0x7000, 0x77FF, ["text RAM", "IC1: 2K of its 4K"], *ram),
                            (0x7800, 0x7BFF, ["the registers", "eight addresses,", "over and over"],
                             "#f3e8ff", "#7e22ce"),
                            (0x7C00, 0x7FFF, ["nothing"], *none)],
        "Rev B-Clean-Keyboard", "this card")
    # the zoom of 7800-7807
    zx, zy, zh = 800, 250, 34
    rows = [("7800", "7801", "the 6845 (write only)", "address, data register", "#dbeafe", "#1d4ed8"),
            ("7802", "7803", "the key (read)", "clears KEY-READY", "#dcfce7", "#15803d"),
            ("7804", "7805", "status (read)", "0 KEY-READY, 2 VSYNC, 3 DE", "#bbf7d0", "#14532d"),
            ("7806", "7807", "nothing", "", "#ffffff", "#9ca3af")]
    f.text(zx + 120, zy - 46, "7800-7807, close up", size=15, anchor="middle", weight="bold")
    f.text(zx + 120, zy - 28, "IC15's four outputs, two addresses each", size=12, anchor="middle", color=MUTED)
    for i, (a, b, lab, sub, fill, stroke) in enumerate(rows):
        yy = zy + i * (2 * zh)
        f.rect(zx, yy, 240, 2 * zh, stroke=stroke, fill=fill, sw=2, rx=2)
        f.path("M%g,%g L%g,%g" % (zx, yy + zh, zx + 240, yy + zh), stroke, 0.8, dash="3 3")
        f.text(zx + 6, yy + 15, a, size=11, mono=True, color=MUTED)
        f.text(zx + 6, yy + zh + 15, b, size=11, mono=True, color=MUTED)
        f.text(zx + 130, yy + 30, lab, size=13, anchor="middle", weight="bold")
        f.text(zx + 130, yy + 52, sub, size=11.5, anchor="middle", color=MUTED)
    y78 = y + 2 * k
    f.path("M%g,%g L%g,%g M%g,%g L%g,%g" % (650, y78, zx, zy, 650, y78 + 6, zx, zy + 8 * zh), "#7e22ce", 1.2,
           dash="5 4")
    f.lines(800, zy + 8 * zh + 40, ["Then 7808-780F the same, and so on to 7BFF:",
                                    "A3-A9 are not decoded."], size=12, gap=16, color=MUTED)
    f.lines(110, 590, ["The same addresses as VIDEO-G's key and status, so the VIDEO-G HBIOS runs on this card as it is."],
            size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-kbd-memory-map.svg"))


# ---------------------------------------------------------------------------------------------------------------
def box(f, x, y, w, h, kind, l1, l2=None, l3=None):
    f.area(x, y, w, h, kind)
    lines = [t for t in (l1, l2, l3) if t]
    for i, t in enumerate(lines):
        f.text(x + w / 2, y + h / 2 + 5 + (i - (len(lines) - 1) / 2) * 17, t, size=13 if i == 0 else 11.5,
               anchor="middle", weight="bold" if i == 0 else "normal", color=INK if i == 0 else MUTED)


def decode():
    f = Figure(1100, 610, "The decode chain: IC2 latches the high address byte at TPA, IC4 compares A12-A15 with SV1 "
                          "while -VMA is low, IC5 adds A11 to make -UPPER, and IC15 splits 7800-7807 by A1 and A2")
    f.title_block("Finding the register: Rev B's decode, and one more chip",
                  "Blue boxes are Rev B's, purple the new decode. Signal names as in the netlist.")
    # Rev B's chain, top row
    box(f, 30, 110, 150, 80, "vid", "IC2 74LS373", "latches A8-A15", "at TPA")
    box(f, 250, 110, 170, 80, "vid", "IC4 74LS85", "A12-A15 = SV1?", "while -VMA is low")
    box(f, 490, 110, 170, 80, "vid", "IC5A (NAND)", "block 7 and A11 = 1", "7800-7FFF")
    f.text(40, 92, "bus A0-A7: the high byte", size=12, color=ADDR)
    f.wire([(105, 96), (105, 110)], ADDR, 2)
    f.wire([(180, 150), (250, 150)], ADDR, 2.5); f.text(215, 142, "A12-15", size=11.5, anchor="middle", color=ADDR)
    f.wire([(420, 150), (490, 150)], CTRL, 2.5); f.text(455, 142, "A=B", size=11.5, anchor="middle", color=CTRL)
    f.wire([(180, 175), (210, 175), (210, 225), (520, 225), (520, 190)], ADDR, 1.8)
    f.text(330, 240, "A11", size=11.5, anchor="middle", color=ADDR)
    f.text(335, 92, "SV1 ADDRESS BLOCK", size=12, anchor="middle", color=MUTED)
    f.wire([(335, 96), (335, 110)], MUTED, 1.5)
    # the RAM branch
    box(f, 490, 250, 170, 80, "vid", "IC5B", "block 7 and A11 = 0", "the RAM, 7000-77FF")
    f.wire([(440, 150), (440, 290), (490, 290)], CTRL, 1.5)
    f.wire([(520, 225), (600, 225), (600, 250)], ADDR, 1.8)
    f.text(608, 242, "NOT A11 (IC6E)", size=11, color=ADDR)
    # -UPPER to IC15
    f.wire([(660, 150), (760, 150)], CTRL, 3)
    f.text(710, 140, "-UPPER", size=13, anchor="middle", weight="bold", color=CTRL)
    box(f, 760, 100, 160, 120, "dec", "IC15 74HCT138", "on while -UPPER and", "A10 are low; A1, A2 pick")
    f.lines(985, 150, ["A10 (latched)", "A1, A2 (bus)"], size=12, gap=16, color=ADDR)
    f.wire([(980, 160), (920, 160)], ADDR, 2)
    # IC15's outputs
    outs = [(380, "-CRTCCS", "IC3, the 6845's chip select", "yellow", None),
            (450, "-SELKEY", "IC16: OR with -MRD = -RDKEY", "latch", "IC19, the key latch, onto D0-D7"),
            (520, "-SELSTAT", "IC16: OR with -MRD = -RDSTAT", "latch", "IC20, the status byte, onto D0-D7")]
    for i, (yy, name, what, kind, after) in enumerate(outs):
        x = 790 + i * 40
        f.wire([(x, 220), (x, yy), (720, yy)], CTRL, 2)
        f.text(715, yy + 5, name, size=13, anchor="end", weight="bold", color=CTRL, mono=True)
        f.text(600, yy + 5, what, size=12, anchor="end")
        if after:
            f.text(600, yy + 22, "then " + after, size=11.5, anchor="end", color=MUTED)
    f.text(910, 590, "(IC15's other four outputs: unused)", size=12, anchor="middle", color=MUTED)
    f.text(30, 590, "A0 goes straight to the 6845 (its register select), so each of IC15's outputs covers two addresses.",
           size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-kbd-decode.svg"))


# ---------------------------------------------------------------------------------------------------------------
def write_timing():
    f = Figure(1100, 760, "Two timing pictures of a write to the 6845. Rev B: E is TPB and R/W is -MRW, so the write "
                          "ends as a read with two chips driving the data lines. This card: R/W on ground, E high "
                          "exactly while -MRW is low")
    f.title_block("A write to the 6845: Rev B, and this card",
                  "One bus cycle in clock periods, from the bus page's table (-MRW low 5.0 T to 7.0 T, TPB 6.5 T to 7.5 T). "
                  "High is up.")
    labels = [""] * 8

    def edges(t, y):
        for i in range(9):
            f.text(t.X(i), y, "%d T" % i, size=12, anchor="middle", color=MUTED, weight="bold")
    t = Timing(f, 24, 140, 96, row_h=46, name_w=230)
    t.steps(8, labels, 108, 370)
    edges(t, 128)
    t.signal("-MRW", [(0, 5, 1), (5, 7, 0), (7, 8, 1)], CTRL)
    t.signal("TPB", [(0, 6.5, 0), (6.5, 7.5, 1), (7.5, 8, 0)], CTRL)
    t.signal("E  (= TPB)", [(0, 6.5, 0), (6.5, 7.5, 1), (7.5, 8, 0)], INK)
    t.signal("R/W  (= -MRW)", [(0, 5, 1), (5, 7, 0), (7, 8, 1)], INK)
    _, hi, lo = t.signal("D0-D7", [(0, 4.5, "z"), (4.5, 8, "bus")], DATA)
    f.rect(t.X(7), hi - 4, t.X(7.5) - t.X(7), lo - hi + 8, stroke=CTRL, fill=CTRL, opacity=0.35, rx=2)
    f.text(24, 108, "Rev B (2005)", size=15, weight="bold")
    f.text(t.X(7.25), lo + 24, "E high, R/W high: the 6845 reads,", size=12, anchor="middle", color=CTRL, weight="bold")
    f.text(t.X(7.25), lo + 40, "and drives D0-D7 against the 1802", size=12, anchor="middle", color=CTRL)
    t2 = Timing(f, 24, 480, 96, row_h=46, name_w=230)
    t2.steps(8, labels, 448, 660)
    edges(t2, 468)
    t2.signal("-MRW", [(0, 5, 1), (5, 7, 0), (7, 8, 1)], CTRL)
    t2.signal("E  (= CRTE, NOT -MRW)", [(0, 5, 0), (5, 7, 1), (7, 8, 0)], INK)
    t2.signal("R/W  (ground)", [(0, 8, 0)], INK)
    _, hi2, lo2 = t2.signal("D0-D7", [(0, 4.5, "z"), (4.5, 8, "bus")], DATA)
    f.text(24, 448, "This card", size=15, weight="bold")
    f.text(t2.X(6), lo2 + 24, "the 6845 takes the byte while E is high; it never drives D0-D7",
           size=12, anchor="middle", color=DATA, weight="bold")
    f.text(24, 730, "D0-D7: in a write the 1802's byte is valid before -MRW falls and after it rises (the bus page); the start "
           "drawn here is only for the picture. The red band is two chips driving at once.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-kbd-write-timing.svg"))


# ---------------------------------------------------------------------------------------------------------------
def key_path():
    f = Figure(1100, 520, "The key's path in three strips: keyboard to the key latch; LDDATA setting KEY-READY, which "
                          "shows in the status byte and pulls a flag line; and the 1802's read of 7802 clearing it")
    f.title_block("A key, from the keyboard to the 1802",
                  "Colours as in the area picture: green the keyboard controller, dark green the latch, status and flag "
                  "driver, yellow IC18, purple IC15, lilac the strobes.")
    # strip 1
    y = 100
    f.text(24, y - 8, "1  the key", size=14, weight="bold")
    xs = [(24, 130, "off", "keyboard", None), (190, 130, "kbd", "J3 PS/2", "clock and data"),
          (360, 170, "kbd", "IC21 ATmega328P", "scan code to ASCII"), (600, 170, "latch", "IC19 74HCT374", "the key latch"),
          (840, 230, "off", "the data lines D0-D7", "only while -RDKEY is low")]
    for x, w, kind, a, b in xs:
        box(f, x, y, w, 60, kind, a, b)
    for (x, w, *_), (nx, *__) in zip(xs, xs[1:]):
        f.wire([(x + w, y + 30), (nx, y + 30)], DATA, 2.5)
    f.text(585, y + 22, "MD0-MD7", size=11.5, anchor="end", color=DATA)
    # strip 2
    y = 230
    f.text(24, y - 8, "2  the flag", size=14, weight="bold")
    box(f, 24, y, 170, 60, "kbd", "IC21 pin 12", "pulses LDDATA")
    box(f, 260, y, 190, 60, "crte", "IC18B KEY-READY", "set on LDDATA's rising edge")
    box(f, 520, y - 20, 180, 50, "latch", "IC20", "status bit 0, at 7804")
    box(f, 520, y + 40, 180, 50, "latch", "IC22 (7416)", "open collector: EFOC")
    box(f, 760, y + 40, 130, 50, "latch", "JP1", "picks the line")
    box(f, 950, y + 40, 130, 50, "off", "-EF3", "as set")
    f.wire([(194, y + 30), (260, y + 30)], CTRL, 2.5)
    f.text(600, y - 30, "", size=1)
    f.wire([(450, y + 30), (485, y + 30), (485, y + 5), (520, y + 5)], CTRL, 2)
    f.wire([(485, y + 30), (485, y + 65), (520, y + 65)], CTRL, 2)
    f.wire([(700, y + 65), (760, y + 65)], CTRL, 2)
    f.wire([(890, y + 65), (950, y + 65)], CTRL, 2)
    f.text(470, y + 122, "KEY-READY (net KREADY) also goes back to IC21 pin 16, so the ATmega knows when the 1802 has the key.",
           size=12, color=MUTED, anchor="middle")
    # strip 3
    y = 400
    f.text(24, y - 8, "3  the read of 7802", size=14, weight="bold")
    box(f, 24, y, 180, 60, "dec", "IC15 -SELKEY", "7802 or 7803")
    box(f, 270, y, 190, 60, "strobe", "IC16 OR", "with -MRD: -RDKEY")
    box(f, 530, y, 180, 60, "latch", "IC19 drives D0-D7", "the 1802 takes the key")
    box(f, 780, y, 300, 60, "strobe", "IC16, IC17: during TPB", "KEY-READY cleared, the flag let go")
    f.wire([(204, y + 30), (270, y + 30)], CTRL, 2.5)
    f.wire([(460, y + 30), (530, y + 30)], CTRL, 2.5)
    f.wire([(710, y + 30), (780, y + 30)], CTRL, 2.5)
    f.text(24, 500, "-RESET also clears KEY-READY (through IC17) and, inverted by IC17, holds the ATmega in reset through another gate of IC22.",
           size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-kbd-key-path.svg"))


# ---------------------------------------------------------------------------------------------------------------
def jumper():
    f = Figure(1100, 440, "JP1 KBD FLAG drawn as four rows of two pins, -EF1, -EF2, -EF3 and -EF on the odd pins, EFOC "
                          "on every even pin, the shunt on the -EF3 row; and on, over the bus, to CPU Rev D's JP4, also "
                          "set on its -EF3 row, to the 1802's EF3")
    f.title_block("JP1 KBD FLAG, set to -EF3, and the CPU card's JP4",
                  "One shunt on each card. Pin numbers as in the netlist.")

    def block(x0, y0, title, rows, left, right, on, right_name):
        f.text(x0 + 60, y0 - 20, title, size=15, anchor="middle", weight="bold")
        for i, (pa, pb, name) in enumerate(rows):
            y = y0 + 20 + i * 44
            f.rect(x0 + 20, y - 14, 80, 28, stroke="#4b5563", fill="#f3f4f6", rx=3)
            for px, p in ((x0 + 40, pa), (x0 + 80, pb)):
                f.rect(px - 7, y - 7, 14, 14, stroke=INK, fill="#d4a017", rx=1)
            f.text(x0 + 40, y + 28, str(pa), size=10.5, anchor="middle", color=MUTED)
            f.text(x0 + 80, y + 28, str(pb), size=10.5, anchor="middle", color=MUTED)
            f.text(x0 + left, y + 5, name, size=13, anchor="end", weight="bold", mono=True, color=CTRL)
            if i == on:
                f.rect(x0 + 28, y - 11, 64, 22, stroke=INK, fill=INK, opacity=0.75, rx=4)
                f.text(x0 + 60, y + 5, "shunt", size=11, anchor="middle", color="#ffffff", weight="bold")
        f.path("M%g,%g L%g,%g" % (x0 + right, y0 + 20, x0 + right, y0 + 20 + 3 * 44), INK, 2)
        for i in range(4):
            f.path("M%g,%g L%g,%g" % (x0 + 87, y0 + 20 + i * 44, x0 + right, y0 + 20 + i * 44), INK, 1.5)
        f.text(x0 + right + 8, y0 + 20 + 1.5 * 44 + 5, right_name, size=13, weight="bold", mono=True)

    rows = [(1, 2, "-EF1"), (3, 4, "-EF2"), (5, 6, "-EF3"), (7, 8, "-EF")]
    block(230, 110, "this card: JP1", rows, 10, 140, 2, "EFOC")
    f.text(380, 330, "EFOC: IC22's open-collector", size=12, color=MUTED)
    f.text(380, 346, "output, low while KEY-READY", size=12, color=MUTED)
    block(760, 110, "CPU Rev D: JP4", rows, 10, 140, 2, "EF3")
    f.text(910, 330, "to the 1802's EF3 (pin 22)", size=12, color=MUTED)
    # the bus line between them
    f.wire([(200, 218), (150, 218), (150, 390), (700, 390), (700, 218), (730, 218)], CTRL, 2.5, arrow="end")
    f.text(425, 410, "-EF3: bus position 33, pulled up on the bus board Rev D", size=13, anchor="middle",
           weight="bold", color=CTRL)
    f.lines(24, 110, ["With both set so,", "a BN3 that branches", "to itself waits", "for a key, as on", "the 2005 machine."], size=12, gap=16,
            color=MUTED)
    f.save(os.path.join(OUT, "video-kbd-jp1.svg"))


def render():
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "video-kbd-areas.png", turn=True, frame=A.board_frame_scan)


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    memory_map()
    decode()
    write_timing()
    key_path()
    jumper()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
