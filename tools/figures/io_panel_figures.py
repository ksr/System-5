# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/io-panel-intro.md: the IO panel Rev A (ordered 2026-12-02, not built), drawn for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/io_panel_figures.py    writes docs/manual/images/io-panel-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from the Rev A board and netlist (hardware/io-panel/kicad/rev-a:
io-panel-rev-a.kicad_pcb, reports/netlist.net), its DESIGN.md and docs/manual/bus.md: JP1/JP2 row n = port n (pins
2n-1, 2n), JP4 rows 2/4/6 to the address port and 3/5/7 to the data port; SW1-SW8 common to U3 and RN3 (10k down),
throws +5 V and ground; U18 latched by TPA, U19 by TPB; U22 latches D7 and D2-D0 on RTC_AS, SEL_UART to the 16C550's
CS0 (pin 12, active high) and the DS12885's -CS (pin 13).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
from memory_figures import tag                                                       # noqa: E402
import cpu_figures as A                                                              # noqa: E402

# one colour this page needs beyond the shared palette: sky, for the serial port
AREA.setdefault("sky", ("#0369a1", "#e0f2fe"))
RENDER.setdefault("sky", "#38bdf8")
A.RENDER_LINE.setdefault("sky", "#38bdf8")
# on the render the shared pale brown and grey read as white: this page's render takes them stronger
A.RENDER_LINE["brown"] = "#c48a5a"
A.RENDER_LINE["grey"] = "#9ca3af"
name_areas(decode="orange", outp="yellow", inp="lime", adr="violet", elf="pink", rst="brown", rtc="teal",
           uart="sky", glue="off", hdr="grey")

REPO = A.REPO
OUT = A.OUT
REV_A = os.path.join(REPO, "hardware", "io-panel", "kicad", "rev-a")
PCB = os.path.join(REV_A, "io-panel-rev-a.kicad_pcb")
RENDER_PNG = os.path.join(REV_A, "io-panel-rev-a-populated-render-top.png")

GROUPS = {
    "decode": ["U1", "JP1", "JP2", "RN1"],
    "outp": ["U2", "RN2", "U7", "U8"] + ["LED%d" % i for i in range(1, 9)],
    "inp": ["U3", "RN3"] + ["SW%d" % i for i in range(1, 9)],
    "adr": ["U18", "U19", "U14", "U15", "U16", "U17"],
    "elf": ["SW9", "SW10", "SW11", "U10", "U11", "U9", "D1", "JP3", "R1", "C1", "R5", "R6"],
    "rst": ["SW12", "U23", "R4"],
    "rtc": ["U13", "Y1", "BT1", "JP5"],
    "uart": ["U20", "X1", "U22", "U21", "J2", "JP6", "JP7", "C22", "C23", "C24", "C25"],
    "glue": ["U4", "U5", "U6", "U12", "JP4", "LED9", "LED10", "R2", "R3"],
    "hdr": ["J1", "J3"],
}
TAG = {"U1": "U1\n74HCT138", "U2": "U2\n74HCT374", "U3": "U3\n74HCT244", "U4": "U4\n74HCT14", "U5": "U5\n74HCT10",
       "U6": "U6\n74HCT00", "U9": "U9\n74HC03", "U10": "U10\n74HCT74", "U11": "U11\n74HCT74", "U12": "U12\n74HCT02",
       "U13": "U13\nDS12885", "U18": "U18\n'573", "U19": "U19\n'573", "U20": "U20\n16C550", "U21": "U21\nMAX232",
       "U22": "U22\n'573", "U23": "U23\n74HCT03", "J1": "J1 bus", "J2": "J2 DE-9", "J3": "J3 FRONT PANEL",
       "JP1": "JP1", "JP2": "JP2", "JP3": "JP3", "JP4": "JP4", "BT1": "BT1", "X1": "X1",
       "U7": "U7", "U8": "U8", "U14": "U14", "U15": "U15", "U16": "U16", "U17": "U17"}
NO_TAG = ({"C%d" % i for i in range(1, 27)} | {"R%d" % i for i in range(1, 7)} | {"LED%d" % i for i in range(1, 11)} |
          {"SW%d" % i for i in range(1, 13)} | {"RN1", "RN2", "RN3", "D1", "Y1", "JP5", "JP6", "JP7"})
KEY = [("decode", "port select: 74HCT138, JP1 IN PORT, JP2 OUT PORT"),
       ("outp", "output port: latch, eight LEDs, two hex displays"),
       ("inp", "input port: eight toggles and their buffer"),
       ("adr", "address display: two latches, four hex displays"),
       ("elf", "ELF controls and loading: INPUT, RUN/RESET, LOAD"),
       ("rst", "RESET button and its two gates"),
       ("rtc", "clock: DS12885, crystal, battery"),
       ("uart", "serial port: 16C550, MAX232, DE-9"),
       ("glue", "shared gates, JP4; the Q and PWR LEDs"),
       ("hdr", "the bus connector and the front panel header")]
NOTE = ["Drawn from the board layout, turned to stand as in",
        "the machine: bus connector at the bottom, front panel",
        "header, displays, toggles and buttons along the top.",
        "U11 and U23 serve two areas each and take the colour",
        "of their first job: U11's second half makes the serial",
        "port's read strobe; U23's third and fourth gates pass",
        "the serial interrupt and make the front panel's ROM LED."]


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    f = Figure(1180, 580, "The IO panel among the 2026 machine's cards: what it reads from the bus and what it puts on it")
    f.title_block("Where the IO panel sits in the machine",
                  "Eight cards can stand in the bus board Rev D. The IO panel reads the bus to show it, and pulls a few lines to drive it.")
    others = [("CPU Rev D", "the 1802, boot ROM"), ("Memory", "RAM and EPROM"), ("6845 video", "screen, keyboard"),
              ("IDE/CF", "the disk")]
    # the IO panel, large, in the middle
    px, py, pw, ph = 380, 92, 420, 170
    f.rect(px, py, pw, ph, stroke=INK, fill="#ffffff", sw=4, rx=6)
    f.text(px + pw / 2, py + 26, "IO panel (this page)", size=16, anchor="middle", weight="bold")
    f.lines(px + 16, py + 54, ["toggles, LEDs and hex displays on port 4;", "RUN/RESET, LOAD, INPUT and RESET;",
                               "a clock and a serial port on ports 6 and 7;", "J3 to the front panel"], size=13, gap=19)
    for i, (n, w) in enumerate(others[:2]):
        x = 24 + i * 176
        f.area(x, 140, 164, 76, "off"); f.text(x + 82, 168, n, size=14, anchor="middle", weight="bold")
        f.text(x + 82, 190, w, size=12, anchor="middle", color=MUTED)
    for i, (n, w) in enumerate(others[2:4]):
        x = 828 + i * 176
        f.area(x, 140, 164, 76, "off"); f.text(x + 82, 168, n, size=14, anchor="middle", weight="bold")
        f.text(x + 82, 190, w, size=12, anchor="middle", color=MUTED)
    # the bus, as named groups
    groups = [("address A0-A7", ADDR, "in"), ("data D0-D7", DATA, "both"), ("N0-N2, -MRD, -MRW, TPA, TPB", CTRL, "in"),
              ("Q, -VMA, SC0", CTRL, "in"), ("-EF1 (INPUT)", CTRL, "out"), ("-RESET", CTRL, "both"),
              ("-PAUSE", CTRL, "both"), ("-DMAIN", CTRL, "out")]
    by, bh = 300, 150
    f.rect(14, by, 1152, bh, stroke=INK, fill="#fafafa", rx=4)
    for k, (name, c, d) in enumerate(groups):
        y = by + 16 + k * 17
        f.path("M24,%g L1156,%g" % (y, y), c, 3 if c != CTRL else 2)
        tag(f, 1150, y + 4, name, color=c, size=11, anchor="end", weight="bold")
        lx = px + 30 + k * 48
        if d == "in":
            f.wire([(lx, y), (lx, py + ph)], c, 2.2); f.dot(lx, y, c)
        elif d == "out":
            f.wire([(lx, py + ph), (lx, y)], c, 2.2)
        else:
            f.wire([(lx, y), (lx, py + ph)], c, 2.2, arrow="both"); f.dot(lx, y, c)
    f.text(24, by + bh + 28, "The bus board Rev D: eight 36-pin slots. The IO panel uses positions 31 (-EF1), 34 (-DMAIN), "
           "35 (SC0) and 36 (-PAUSE), which the 2005 bus did not have.", size=13, weight="bold")
    f.lines(24, by + bh + 52, ["Arrow into the card: it reads the line. Out of it: it pulls the line. Both ways: on data, the "
                               "toggles, clock and serial port drive it and the output latch, clock and serial port read it.",
                               "-RESET, -PAUSE, -DMAIN and -EF1 are open collector: the card only pulls them low, with "
                               "RUN/RESET, LOAD, INPUT and the RESET button.",
                               "JP4 row 7 and JP7, open as set, can put the clock's or the serial port's interrupt on -INT."],
            size=12, gap=18)
    f.save(os.path.join(OUT, "io-panel-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def jumper_block(f, x, y, title, rows, shunts, label_right, pitch=26):
    """A 2 x n jumper block drawn as rows of pin pairs; rows: labels at the left; shunts: row indices fitted."""
    f.text(x + 32, y - 14, title, size=14, anchor="middle", weight="bold")
    f.rect(x, y, 64, pitch * len(rows) + 8, stroke=INK, fill="#f3f4f6", rx=4)
    for i, lab in enumerate(rows):
        cy = y + 4 + pitch * i + pitch / 2
        if i in shunts:
            f.rect(x + 8, cy - 10, 48, 20, stroke=INK, fill="#1f2937", rx=5)
        for dx in (20, 44):
            f.circle(x + dx, cy, 5, stroke="#b45309", fill="#facc15", sw=1.5)
        f.text(x - 10, cy + 4, lab, size=12, anchor="end", color=CTRL, mono=True)
    f.text(x + 76, y + 4 + pitch * len(rows) / 2 + 4, label_right, size=12, color=CTRL, mono=True)


def ports():
    f = Figure(1100, 560, "The IO panel's port select: U1 decodes N0-N2 and three jumper blocks give the card its ports")
    f.title_block("Which ports the card answers",
                  "U1 pulls one line low for the port number on N0-N2; a shunt on a jumper block hands that line to a part of the card.")
    # the decoder
    f.chip(40, 150, 170, 230, "decode", "U1", "74HCT138", "3-to-8 decoder")
    for i, n in enumerate(("N0", "N1", "N2")):
        y = 210 + i * 40
        f.wire([(0 + 4, y), (40, y)], CTRL, 2)
        f.text(8, y - 6, n, size=12, color=CTRL, mono=True)
    ys = [165 + i * 30 for i in range(7)]
    for i, y in enumerate(ys):
        f.text(216, y + 4, "Y%d_L" % (i + 1), size=12, color=CTRL, mono=True)
        f.path("M262,%g L330,%g" % (y, y), CTRL, 1.6)
    f.text(125, 420, "Y0 (N = 0, no I/O) is not used", size=12, anchor="middle", color=MUTED)
    f.path("M330,%g L330,%g" % (ys[0], ys[-1]), CTRL, 1.2, dash="3 3")
    f.text(216, ys[-1] + 30, "Y1-Y7 go to JP1 and JP2, Y2-Y7 to JP4 too", size=12, color=MUTED)
    rows = ["port %d" % n for n in range(1, 8)]
    jumper_block(f, 470, 130, "JP1 IN PORT", rows, {3}, "PORTIN_L")
    jumper_block(f, 720, 130, "JP2 OUT PORT", rows, {3}, "PORTOUT_L")
    f.text(595, 340, "as set: both on port 4", size=13, anchor="middle", weight="bold")
    # JP4: the clock and serial port's pair
    jr = ["port 2", "port 4", "port 6", "port 3", "port 5", "port 7", "INT (IRQ)"]
    f.text(470, 420, "JP4 RTC + UART: rows 1-3 pick the address port (2, 4 or 6), rows 4-6 the data port (3, 5 or 7),",
           size=13)
    f.text(470, 440, "row 7 puts the clock's interrupt on -INT. As set: 6 and 7, row 7 open.", size=13)
    xs = 470
    for i, lab in enumerate(jr):
        x = xs + i * 74
        fitted = lab in ("port 6", "port 7")
        f.rect(x, 456, 60, 34, stroke=INK, fill="#f3f4f6", rx=4)
        if fitted:
            f.rect(x + 6, 463, 48, 20, stroke=INK, fill="#1f2937", rx=5)
        for dx in (18, 42):
            f.circle(x + dx, 473, 5, stroke="#b45309", fill="#facc15", sw=1.5)
        f.text(x + 30, 508, lab, size=12, anchor="middle", color=CTRL, mono=True)
    f.text(24, 540, "A shunt (the black bar) joins the two pins of a row. With no shunt, RN1 holds the output line high: "
           "the card has no such port.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "io-panel-ports.svg"))


# ---------------------------------------------------------------------------------------------------------------
def toggle():
    f = Figure(1100, 470, "One data toggle of the IO panel, wired to the 74HCT244 that puts it on the data lines")
    f.title_block("One toggle, one data line",
                  "SW1 (BIT 0) as an example; SW2-SW8 are the same for D1-D7.")
    # the switch
    sx, sy = 150, 230
    f.text(sx - 100, sy - 92, "+5 V", size=13, weight="bold", color=CTRL)
    f.path("M%g,%g L%g,%g L%g,%g" % (sx - 70, sy - 96, sx - 20, sy - 96, sx - 20, sy - 46), INK, 2)
    f.path("M%g,%g L%g,%g L%g,%g" % (sx - 70, sy + 96, sx - 20, sy + 96, sx - 20, sy + 46), INK, 2)
    f.text(sx - 100, sy + 100, "ground", size=13, weight="bold")
    f.circle(sx - 20, sy - 40, 5); f.circle(sx - 20, sy + 40, 5); f.circle(sx + 30, sy, 5)
    f.path("M%g,%g L%g,%g" % (sx + 30, sy, sx - 16, sy - 36), INK, 3)
    f.path("M%g,%g L%g,%g" % (sx + 30, sy, sx - 16, sy + 36), MUTED, 1.5, dash="4 4")
    f.text(sx - 6, sy - 58, "up: 1", size=13, weight="bold")
    f.text(sx - 6, sy + 70, "down: 0", size=13, weight="bold", color=MUTED)
    f.text(sx - 30, sy + 140, "SW1 BIT 0", size=13, weight="bold")
    # the line to the 244
    lx = 400
    f.path("M%g,%g L%g,%g" % (sx + 35, sy, lx, sy), INK, 2)
    f.text(sx + 60, sy - 8, "SW0", size=12, mono=True)
    f.dot(260, sy); f.path("M260,%g L260,%g" % (sy, sy + 60), INK, 1.5)
    f.rect(250, sy + 60, 20, 44, stroke=INK, fill="#ffffff", rx=2); f.path("M260,%g L260,%g" % (sy + 104, sy + 130), INK, 1.5)
    f.text(278, sy + 88, "RN3, 10k to ground", size=12)
    f.dot(330, sy); f.path("M330,%g L330,%g" % (sy, sy - 80), INK, 1.5)
    f.text(330, sy - 88, "to J3: the front panel's BIT 0", size=12, color=MUTED, anchor="middle")
    # the buffer
    bx = lx
    f.area(bx - 20, sy - 70, 190, 140, "inp")
    f.text(bx + 75, sy - 46, "U3 74HCT244", size=13, anchor="middle", weight="bold")
    f.path("M%g,%g L%g,%g L%g,%g Z" % (bx + 30, sy - 26, bx + 30, sy + 26, bx + 90, sy), INK, 2, fill="#ffffff")
    f.path("M%g,%g L%g,%g" % (lx, sy, bx + 30, sy), INK, 2)
    f.circle(bx + 60, sy + 20, 5)
    f.path("M%g,%g L%g,%g" % (bx + 60, sy + 25, bx + 60, sy + 120), CTRL, 2)
    f.wire([(bx + 90, sy), (760, sy)], DATA, 3)
    f.text(770, sy + 5, "D0", size=14, weight="bold", color=DATA)
    f.text(bx + 135, sy + 56, "one of eight", size=11, color=MUTED, anchor="middle")
    # the enable gate
    gx, gy = bx + 60, sy + 150
    f.path("M%g,%g L%g,%g" % (gx, sy + 120, gx, gy - 4), CTRL, 2)
    f.text(gx + 10, gy - 14, "OE244_L", size=12, mono=True, color=CTRL)
    f.lines(gx + 120, sy + 100, ["Enabled (OE244_L low) only when -MRD is high", "AND the card asks for the toggles:",
                                 ("an INP 4, or while loading a byte (section 7).", {}),
                                 ("Otherwise its outputs float: the bus never sees", {"color": MUTED}),
                                 ("the toggles in a memory read.", {"color": MUTED})], size=13, gap=19)
    f.save(os.path.join(OUT, "io-panel-toggle.svg"))


# ---------------------------------------------------------------------------------------------------------------
def address():
    f = Figure(1100, 520, "The IO panel's address display: U18 holds the high byte as TPA falls, U19 the low byte as TPB falls")
    f.title_block("Two latches, four hex digits",
                  "One bus cycle at address 9234: the 1802 puts 92 on A0-A7 first, during TPA, then 34.")
    x0, x1 = 200, 1060
    X = lambda t: x0 + (x1 - x0) * t / 8
    for i in range(9):
        f.path("M%g,94 L%g,320" % (X(i), X(i)), "#e5e7eb", 1, dash="4 4")
        f.text(X(i), 88, str(i), size=12, anchor="middle", color=MUTED)
    rows = [("A0-A7", ADDR), ("TPA", CTRL), ("TPB", CTRL), ("U18 (high)", ADDR), ("U19 (low)", ADDR)]
    ys = [110 + k * 44 for k in range(len(rows))]
    for (n, c), y in zip(rows, ys):
        f.text(24, y + 22, n, size=13, weight="bold", color=c)
    hi = lambda y: y + 6; lo = lambda y: y + 32

    def band(y, a, b, s, c):
        m = (hi(y) + lo(y)) / 2
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g Z" % (a, m, a + 6, hi(y), b - 6, hi(y), b, m, b - 6, lo(y), a + 6, lo(y)),
               c, 2, fill="#ffffff")
        f.text((a + b) / 2, m + 4, s, size=12, anchor="middle", color=c, weight="bold", mono=True)

    band(ys[0], X(0), X(2.5), "92 (A15-A8)", ADDR)
    band(ys[0], X(2.5), X(8), "34 (A7-A0)", ADDR)
    f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (X(0), lo(ys[1]), X(1), lo(ys[1]), X(1), hi(ys[1]), X(2), hi(ys[1]),
                                                   X(2), lo(ys[1])) + " L%g,%g" % (X(8), lo(ys[1])), CTRL, 2)
    f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (X(0), lo(ys[2]), X(6), lo(ys[2]), X(6), hi(ys[2]), X(7), hi(ys[2]),
                                                         X(7), lo(ys[2]), X(8), lo(ys[2])), CTRL, 2)
    band(ys[3], X(0), X(1), "old", MUTED)
    band(ys[3], X(1), X(2), "follows", ADDR)
    band(ys[3], X(2), X(8), "92, held", ADDR)
    band(ys[4], X(0), X(6), "old", MUTED)
    band(ys[4], X(6), X(7), "follows", ADDR)
    band(ys[4], X(7), X(8), "34", ADDR)
    f.path("M%g,%g L%g,%g" % (X(2), ys[1], X(2), lo(ys[3])), CTRL, 1.5, dash="3 3")
    f.path("M%g,%g L%g,%g" % (X(7), ys[2], X(7), lo(ys[4])), CTRL, 1.5, dash="3 3")
    f.text(X(2) + 8, ys[1] + 22, "TPA falls: U18 holds", size=12, color=CTRL)
    f.text(X(6) - 8, ys[2] + 22, "TPB falls: U19 holds", size=12, color=CTRL, anchor="end")
    # the four digits
    dx, dy = 360, 360
    for i, d in enumerate("9234"):
        x = dx + i * 70
        f.rect(x, dy, 56, 80, stroke="#7f1d1d", fill="#1f1f1f", rx=6)
        f.text(x + 28, dy + 60, d, size=48, anchor="middle", color="#ef4444", mono=True, weight="bold")
        f.text(x + 28, dy + 100, ("U14", "U15", "U16", "U17")[i], size=12, anchor="middle", color=MUTED)
        f.text(x + 28, dy + 116, ("A15-A12", "A11-A8", "A7-A4", "A3-A0")[i], size=11, anchor="middle", color=MUTED)
    f.lines(680, 384, ["Four TIL311s: each takes four bits and", "shows one hex digit. Running, the digits",
                       "are a blur; stopped or stepped, they show", "exactly where the processor is."], size=13, gap=19)
    f.text(24, 506, "One bus cycle is eight clocks: TPA comes early in it, TPB late (clock 6-7). Drawn to show the order of events, not exact times.",
           size=12, color=MUTED)
    f.save(os.path.join(OUT, "io-panel-address.svg"))


# ---------------------------------------------------------------------------------------------------------------
def digits(f, x, y, s, size=30, color="#ef4444"):
    w = size * 0.75
    for i, d in enumerate(s):
        f.rect(x + i * (w + 6), y, w, size * 1.4, stroke="#7f1d1d", fill="#1f1f1f", rx=4)
        f.text(x + i * (w + 6) + w / 2, y + size * 1.1, d, size=size, anchor="middle", color=color, mono=True,
               weight="bold")


def lever(f, x, y, up, label, top, bottom):
    f.rect(x - 22, y - 30, 44, 60, stroke=INK, fill="#e5e7eb", rx=6)
    f.circle(x, y, 9, stroke=INK, fill="#9ca3af")
    f.path("M%g,%g L%g,%g" % (x, y, x, y - 46 if up else y + 46), INK, 6)
    f.text(x, y - 62, top, size=12, anchor="middle", weight="bold" if up else "normal", color=INK if up else MUTED)
    f.text(x, y + 74, bottom, size=12, anchor="middle", weight="normal" if up else "bold", color=MUTED if up else INK)
    f.text(x, y + 96, label, size=12, anchor="middle", color=MUTED)


def load():
    f = Figure(1100, 560, "Toggling a program in on the IO panel: RUN/RESET, LOAD and INPUT, and what the address display shows")
    f.title_block("Loading three bytes by hand",
                  "The ELF's way: set the toggles, press INPUT, and the byte goes into memory at the next address.")
    steps = [("1", "RUN/RESET to RESET,", "then LOAD on.", "1802 in LOAD mode,", "waiting; R0 = 0000", False, True, "--FF"),
             ("2", "Toggles to the first", "byte, press INPUT:", "it is written at 0000", "", False, True, "0000"),
             ("3", "Next byte, INPUT:", "written at 0001;", "a third at 0002", "", False, True, "0002"),
             ("4", "LOAD off, RUN/RESET", "to RUN: the program", "runs from 0000", "", True, False, "run")]
    for i, (n, a, b, c, d, run, ld, disp) in enumerate(steps):
        x = 24 + i * 268
        f.area(x, 96, 250, 400, "elf" if i < 3 else "off")
        f.circle(x + 26, 122, 15, stroke=INK, fill="#ffffff", sw=2)
        f.text(x + 26, 127, n, size=15, anchor="middle", weight="bold")
        f.lines(x + 50, 120, [a, b, c, d], size=13, gap=18)
        lever(f, x + 60, 290, run, "SW10", "RUN", "RESET")
        lever(f, x + 140, 290, ld, "SW11", "LOAD", "off")
        bx = x + 215
        f.circle(bx, 290, 16, stroke=INK, fill="#dc2626" if i in (1, 2) else "#fca5a5", sw=2)
        f.text(bx, 340, "INPUT", size=12, anchor="middle", weight="bold" if i in (1, 2) else "normal")
        f.text(bx, 356, "pressed" if i in (1, 2) else "", size=11, anchor="middle", color=CTRL)
        if disp != "run":
            digits(f, x + 52, 420, disp, size=26)
            f.text(x + 125, 476, "address display", size=11, anchor="middle", color=MUTED)
        else:
            f.lines(x + 30, 430, ["the address display", "now follows the program"], size=12, gap=17, color=MUTED)
    f.lines(24, 516, ["In LOAD mode the display shows the address of the byte just loaded (the 1802's idle cycles read it "
                      "back at R0 - 1). That is from the 1802 data sheet,",
                      "to be seen on the card once it is built. Before the first byte the right two digits read FF; the left two keep what they last showed."],
            size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "io-panel-load.svg"))


# ---------------------------------------------------------------------------------------------------------------
def clock():
    f = Figure(1100, 470, "The IO panel's clock: the DS12885 with its battery and crystal, and reading the hour in two steps")
    f.title_block("Reading the hour: two port instructions",
                  "Write the register number to the address port, then read the data port. As set, ports 6 and 7.")
    f.chip(420, 150, 220, 200, "rtc", "U13", "DS12885", "clock and 114 bytes of RAM")
    f.circle(530, 410, 26, stroke=INK, fill="#e5e7eb", sw=2)
    f.text(530, 415, "BT1", size=12, anchor="middle", weight="bold")
    f.text(570, 415, "CR2032: keeps it running with the power off", size=12, color=MUTED)
    f.rect(660, 210, 60, 26, stroke=INK, fill="#e5e7eb", rx=10)
    f.text(690, 228, "Y1", size=12, anchor="middle", weight="bold")
    f.path("M640,223 L660,223", INK, 1.5)
    f.text(730, 228, "32.768 kHz", size=12, color=MUTED)
    f.path("M530,350 L530,384", INK, 1.5)
    # step 1
    f.circle(60, 150, 15, stroke=INK, fill="#ffffff", sw=2); f.text(60, 155, "1", size=15, anchor="middle", weight="bold")
    f.text(84, 155, "OUT 6 with 04", size=16, weight="bold", mono=True)
    f.lines(84, 180, ["04 is the hour register.", "RTC_AS pulses: the chip", "latches 04 as its address."], size=13, gap=19)
    f.wire([(300, 190), (420, 190)], DATA, 3)
    f.text(360, 182, "04", size=14, anchor="middle", color=DATA, weight="bold", mono=True)
    # step 2
    f.circle(60, 290, 15, stroke=INK, fill="#ffffff", sw=2); f.text(60, 295, "2", size=15, anchor="middle", weight="bold")
    f.text(84, 295, "INP 7", size=16, weight="bold", mono=True)
    f.lines(84, 320, ["RTC_RD pulses: the chip puts", "the hour on D0-D7; the 1802", "takes it into D and memory."],
            size=13, gap=19)
    f.wire([(420, 310), (300, 310)], DATA, 3)
    f.text(360, 302, "0E", size=14, anchor="middle", color=DATA, weight="bold", mono=True)
    f.text(360, 334, "14 = 2 pm", size=12, anchor="middle", color=MUTED)
    f.text(360, 350, "(binary, 24-hour:", size=11, anchor="middle", color=MUTED)
    f.text(360, 364, "as HBIOS sets it)", size=11, anchor="middle", color=MUTED)
    f.lines(800, 150, ["Registers 00-09: seconds, minutes, hours,", "day, date, month, year (with alarms).",
                       "0A-0D: control and status.", "0E-7F: 114 bytes of RAM.", "",
                       ("A shunt on JP5 RAM CLR clears the RAM", {"color": MUTED}),
                       ("while the power is off.", {"color": MUTED})], size=13, gap=19)
    f.save(os.path.join(OUT, "io-panel-clock.svg"))


# ---------------------------------------------------------------------------------------------------------------
def select():
    f = Figure(1100, 530, "The byte written to port 6 picks the chip: bit 7 = 1 the serial port, 0 the clock")
    f.title_block("One address port, two chips",
                  "U22 latches bit 7 and bits 2-0 of every byte written to port 6, on the clock's own strobe RTC_AS.")
    bx, by, bw = 220, 120, 70
    f.text(24, by + 34, "OUT 6 with 83", size=15, weight="bold", mono=True)
    for i in range(8):
        b = 7 - i
        x = bx + i * bw
        v = (0x83 >> b) & 1
        kind = "uart" if b in (7, 2, 1, 0) else "off"
        f.area(x, by, bw - 6, 50, kind)
        f.text(x + (bw - 6) / 2, by + 34, str(v), size=22, anchor="middle", weight="bold", mono=True)
        f.text(x + (bw - 6) / 2, by - 8, "D%d" % b, size=12, anchor="middle", color=MUTED)
    f.text(bx + 32, by + 76, "1 = serial port", size=13, anchor="middle", weight="bold")
    f.text(bx + 32, by + 94, "0 = clock", size=13, anchor="middle", weight="bold")
    f.text(bx + 5.5 * bw + 30, by + 76, "the UART's register: 3", size=13, anchor="middle", weight="bold")
    f.text(bx + 3 * bw, by + 76, "for the clock: D6-D0 are", size=12, anchor="middle", color=MUTED)
    f.text(bx + 3 * bw, by + 92, "the register, 00-7F", size=12, anchor="middle", color=MUTED)
    # the latch and the two chips
    f.chip(240, 260, 200, 110, "uart", "U22", "74HCT573", "latched on RTC_AS")
    f.wire([(bx + 32, by + 104), (bx + 32, 260)], DATA, 2)
    f.chip(640, 260, 200, 80, "uart", "U20", "16C550", "serial port")
    f.chip(640, 370, 200, 80, "rtc", "U13", "DS12885", "clock")
    f.wire([(440, 300), (560, 300), (560, 290), (640, 290)], CTRL, 2.5)
    f.wire([(560, 300), (560, 410), (640, 410)], CTRL, 2.5)
    f.text(450, 292, "SEL_UART", size=12, color=CTRL, mono=True, weight="bold")
    f.text(850, 294, "CS0: selected when SEL_UART is high", size=12, color=CTRL)
    f.text(850, 414, "-CS: selected when SEL_UART is low", size=12, color=CTRL)
    f.wire([(440, 345), (600, 345), (600, 320), (640, 320)], ADDR, 2)
    f.text(450, 362, "UA0-UA2", size=12, color=ADDR, mono=True, weight="bold")
    f.wire([(bx + 6 * bw + 32, by + 100), (bx + 6 * bw + 32, 240), (420, 240), (420, 260)], DATA, 2)
    f.lines(24, 486, ["So OUT 6 with 80-87 picks UART register 0-7, and OUT 6 with 00-7F one of the clock's registers; "
                      "then port 7 reads or writes it.",
                      "The clock chip takes its register number from the same byte, on the same strobe."],
            size=12, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "io-panel-select.svg"))


def render():
    # the six hex displays filled solid, so that their yellow and violet read true over the red LEDs
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "io-panel-areas.png",
                    solid=("U7", "U8", "U14", "U15", "U16", "U17"))


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    ports()
    toggle()
    address()
    load()
    clock()
    select()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
