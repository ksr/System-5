# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/bus-driver-card-intro.md: the bus driver card Rev B (BUSDRV-B), with Rev C beside it,
drawn for a builder or a hobbyist who has never seen System-5.

    python3 tools/figures/busdrv_figures.py    writes docs/manual/images/busdrv-*.svg and the two tinted renders

The style is cardfig.py's, with the CPU and memory pages' helpers. The expander map is Rev B's netlist
(hardware/bus-driver/kicad/rev-b/reports/netlist.net: U1 and U2 to J1 and J2), the cycle steps the firmware's
(embedded/bus-driver/s5-bus-driver, as the page's table gives them), the 1802's times its data sheet's nominal ones at
1.76 MHz, as on the memory and IDE/CF pages. The bus driver's step time, about 0.1 ms, is the estimate in Rev C's
design notes, not a measurement.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, Timing, name_areas, AREA, ADDR, DATA, CTRL, INK, MUTED, RULE   # noqa: E402
import cpu_figures as A                                                                   # noqa: E402
from memory_figures import grid, band_label, key                                         # noqa: E402

name_areas(nano="teal", u1="yellow", u2="orange", i2c="violet", sense="pink", spare="brown", base="grey",
           new=AREA.get("lime") and "lime" or "pink")

REPO = A.REPO
OUT = A.OUT
KI = os.path.join(REPO, "hardware", "bus-driver", "kicad")

# ---------------------------------------------------------------------------------------------------------------
# the expander map (Rev B's netlist) and the bus pins (the card's own numbers: 1 = +5 V, 30 = ground)
U1 = {"GPA": ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "SPARE1"], "GPB": ["A0", "A1", "A2", "A3", "A4", "A5", "A6", "SPARE2"]}
U2 = {"GPA": ["D7", "A7", "TPA", "TPB", "-MRD", "-MRW", "-VMA", "SPARE3"],
      "GPB": ["Q", "-RESET", "-INT", "-EF", "N0", "N1", "N2", "SPARE4"]}
PIN = {"D0": 2, "D1": 3, "D2": 4, "D3": 5, "D4": 6, "D5": 7, "D6": 8, "D7": 9, "Q": 10, "TPA": 11, "TPB": 12,
       "-MRD": 13, "-MRW": 14, "A0": 15, "A1": 16, "A2": 17, "A3": 18, "A4": 19, "A5": 20, "A6": 21, "A7": 22,
       "-INT": 23, "N2": 24, "-EF": 25, "-VMA": 26, "-RESET": 27, "N1": 28, "N0": 29}
SPARE_PIN = {"SPARE1": 1, "SPARE2": 2, "SPARE3": 3, "SPARE4": 4}


def kind_of(sig):
    if sig.startswith("SPARE"): return "spare"
    if sig[0] == "D": return "data"
    if sig[0] == "A": return "addr"
    if sig in ("TPA", "TPB"): return "timing"
    if sig in ("-RESET", "-INT", "-EF"): return "oc"
    return "ctrl"


KINDS = {  # stroke, fill, dash, the key's words
    "data": (DATA, "#dcfce7", None, "data"),
    "addr": (ADDR, "#dbeafe", None, "address"),
    "timing": (CTRL, "#fee2e2", None, "timing pulse (TPA, TPB)"),
    "ctrl": (CTRL, "#ffffff", None, "control: strobes, -VMA, Q, N0-N2"),
    "oc": (CTRL, "#ffffff", "5 3", "open collector: pulled low or let go"),
    "spare": (MUTED, "#f3f4f6", "2 3", "spare: an output to J2 only"),
}


# ---------------------------------------------------------------------------------------------------------------
def laptop(f, x, y, words=("laptop",)):
    """A small laptop: screen above, keyboard base below; (x, y) the screen's top left."""
    f.rect(x, y, 110, 70, stroke=INK, fill="#ffffff", sw=2, rx=5)
    f.rect(x + 7, y + 7, 96, 56, stroke=RULE, fill="#f6f8fa", sw=1, rx=2)
    f.path("M%g,%g L%g,%g L%g,%g L%g,%g Z" % (x - 12, y + 72, x + 122, y + 72, x + 132, y + 84, x - 22, y + 84),
           INK, 2, fill="#e5e7eb")
    for j, w in enumerate(words):
        f.text(x + 55, y + 30 + j * 16, w, size=12, anchor="middle", color=MUTED)


def in_the_machine():
    f = Figure(1100, 760, "The bus driver among System-5's cards: as a monitor with the CPU card in, and as the bus "
                          "master with the CPU card out; a USB cable to a laptop in both")
    f.title_block("Where the bus driver sits in the machine",
                  "A test card: it stands in a free socket beside the others, and a laptop talks to it over USB.")
    cards = [("CPU card", ["the 1802; drives", "address and timing"]), ("Memory card", ["RAM and EPROM"]),
             ("6845 video card", ["the text screen"]), ("IO card", ["the keyboard"]), ("IDE/CF card", ["the disk"])]
    w, gap, x0 = 148, 12, 30
    lines = (ADDR, DATA, CTRL)
    for panel, (head, cpu_in) in enumerate((("With the CPU card in: the bus driver is a monitor (it only reads)", True),
                                            ("With the CPU card out: the bus driver is the master (it plays the 1802)",
                                             False))):
        top = 150 + panel * 340
        f.text(24, top - 14, head, size=15, weight="bold")
        bot = top + 120
        ly = {ADDR: bot + 30, DATA: bot + 48, CTRL: bot + 66}
        f.rect(20, bot + 16, 1060, 64, stroke=INK, fill="#fafafa", rx=4)
        for c, y in ly.items():
            f.path("M30,%g L1070,%g" % (y, y), c, 4)
        for i, (name, words) in enumerate(cards):
            x = x0 + i * (w + gap)
            if name == "CPU card" and not cpu_in:
                f.rect(x, top, w, bot - top, stroke=MUTED, fill="#ffffff", sw=1.5, rx=6, dash="6 5")
                f.text(x + w / 2, top + 28, "CPU card", size=14, anchor="middle", weight="bold", color=MUTED)
                f.lines(x + 14, top + 56, ["taken out:", "an empty socket"], size=13, gap=18, color=MUTED)
                continue
            f.area(x, top, w, bot - top, "off")
            f.text(x + w / 2, top + 28, name, size=14, anchor="middle", weight="bold")
            f.lines(x + 14, top + 56, words, size=13, gap=18)
            if name == "CPU card":
                links = [(ADDR, "out"), (DATA, "both"), (CTRL, "both")]
            elif name == "Memory card" or name == "6845 video card":
                links = [(ADDR, "in"), (DATA, "both"), (CTRL, "in")]
            elif name == "IO card":
                links = [(None, None), (DATA, "out"), (CTRL, "both")]
            else:
                links = [(None, None), (DATA, "both"), (CTRL, "in")]
            for j, (c, d) in enumerate(links):
                if c is None: continue
                lx = x + 34 + j * 40
                f.wire([(lx, bot), (lx, ly[c])] if d == "out" else [(lx, ly[c]), (lx, bot)], c, 2.5,
                       arrow="both" if d == "both" else "end")
        # the bus driver
        x = x0 + 5 * (w + gap) + 10
        bw = 1070 - x - 10
        f.rect(x, top, bw, bot - top, stroke=INK, fill="#ffffff", sw=4, rx=6)
        f.text(x + bw / 2, top + 26, "Bus driver (this page)", size=15, anchor="middle", weight="bold")
        f.lines(x + 14, top + 52, ["a Nano and two expanders;", "a pin for every bus line"] if cpu_in else
                ["it makes each cycle itself,", "one step at a time"], size=13, gap=18)
        f.text(x + bw / 2, top + 100, "MONITOR" if cpu_in else "MASTER", size=14, anchor="middle", weight="bold",
               color=CTRL)
        for j, c in enumerate(lines):
            lx = x + 40 + j * 40
            d = "in" if cpu_in else ("both" if c == DATA else "out")
            f.wire([(lx, bot), (lx, ly[c])] if d == "out" else [(lx, ly[c]), (lx, bot)], c, 2.5,
                   arrow="both" if d == "both" else "end")
        # the USB cable up to the laptop above the card
        f.path("M%g,%g L%g,%g" % (x + bw / 2, top - 28, x + bw / 2, top), INK, 3)
        laptop(f, x + bw / 2 - 55, top - 112, ("USB:", "commands"))
    f.text(30, 712, "The bus driver's connections are drawn on its right-hand side. "
           "In the lower panel the address and control lines run from the bus driver to the cards.", size=12,
           color=MUTED)
    f.legend(30, 740, [("wire", ADDR, "address"), ("wire", DATA, "data"), ("wire", CTRL, "control: strobes, selects, flags")],
             size=12)
    f.text(560, 740, "Arrowhead at a card: it reads; at the bus: it drives.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "busdrv-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def expanders():
    f = Figure(1100, 640, "The bus driver's two MCP23017 expanders as rows of 16 pins, each pin coloured by the bus "
                          "line it holds, with that line's pin on the bus connector")
    f.title_block("One expander pin for each bus line",
                  "Each square is one expander pin; the number under it is its pin on the bus connector J1 "
                  "(1 = +5 V, 30 = ground), or on the spare header J2.")
    sq, gp = 44, 6
    for r, (chip, m, kind, addr) in enumerate(((U1, "U1", "u1", "20"), (U2, "U2", "u2", "21"))):
        y = 120 + r * 210
        f.chip(24, y, 150, 150, kind, m, "MCP23017", "I²C address %s" % addr)
        for p, port in enumerate(("GPA", "GPB")):
            x0 = 200 + p * (8 * (sq + gp) + 26)
            f.text(x0, y + 10, port + "0-7", size=12, weight="bold", color=MUTED)
            for i, sig in enumerate(chip[port]):
                x = x0 + i * (sq + gp)
                st, fill, dash, _ = KINDS[kind_of(sig)]
                f.rect(x, y + 22, sq, sq, stroke=st, fill=fill, sw=2.2, rx=4, dash=dash)
                f.text(x + sq / 2, y + 22 + 13, str(i), size=9, anchor="middle", color=MUTED)
                f.text(x + sq / 2, y + 22 + 33, sig, size=10 if len(sig) < 6 else 8.5, anchor="middle",
                       weight="bold", color=st)
                if sig.startswith("SPARE"):
                    f.text(x + sq / 2, y + 22 + sq + 18, "J2.%d" % SPARE_PIN[sig], size=11, anchor="middle",
                           color=MUTED)
                else:
                    f.text(x + sq / 2, y + 22 + sq + 18, "pin %d" % PIN[sig], size=11, anchor="middle", color=INK)
        f.text(200, y + 136, "D7 and A7 are on U2 because U1's two pin-7s are output-only and are used for spares."
               if r == 1 else "Seven data and seven address lines; the two pin-7s (output-only) go to the spare header.",
               size=12, color=MUTED)
    # the key
    ky = 556
    x = 24
    for k in ("data", "addr", "timing", "ctrl", "oc", "spare"):
        st, fill, dash, words = KINDS[k]
        f.rect(x, ky - 14, 22, 18, stroke=st, fill=fill, sw=2, rx=3, dash=dash)
        f.text(x + 30, ky, words, size=12)
        x += 44 + len(words) * 6.4
        if x > 820:
            x, ky = 24, ky + 30
    f.text(24, 620, "Every bus line has its own pin, which can read it and (open-collector lines aside) drive it; "
           "no buffer or resistor sits between a pin and its line.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "busdrv-expanders.svg"))


# ---------------------------------------------------------------------------------------------------------------
T = 568.0
NS = lambda ns: ns / T


def memory_read():
    f = Figure(1100, 860, "A memory read made by the bus driver, about a millisecond long, above the same read made "
                          "by the 1802, about 4.5 microseconds long")
    f.title_block("The same memory read, slow and fast",
                  "The bus driver moves the same lines one at a time, one change per step; its read is several hundred times slower.")
    # the bus driver: one I2C write a step (11 steps as the firmware's RDMEM makes them)
    f.text(24, 104, "The bus driver's RDMEM: each step is one or two transfers over I²C, about 0.1 ms each", size=15,
           weight="bold")
    t = Timing(f, 24, 140, 70, row_h=44, name_w=150)
    n = 12
    steps = ["high byte", "TPA up", "TPA down", "low byte", "-VMA low", "-MRD low", "TPB up", "read D", "TPB down",
             "-MRD high", "-VMA high"]
    for i in range(n):
        f.path("M%g,%g L%g,%g" % (t.X(i), 134, t.X(i), 134 + 6 * 44 - 4), RULE, 1, dash="4 4")
    for i, s in enumerate(steps):
        f.text(t.X(i + 0.5), 128, s, size=10, anchor="middle", color=MUTED)
    r = t.signal("A0-A7", [(0, 0.15, "z"), (0.15, 3, "bus"), (3, 3.15, "x"), (3.15, n, "bus")], ADDR)
    band_label(t, r, 0.15, 3, "high byte", ADDR); band_label(t, r, 3.15, 11, "low byte", ADDR)
    t.signal("TPA", [(0, 1, 0), (1, 2, 1), (2, n, 0)], CTRL)
    t.signal("-VMA", [(0, 4, 1), (4, 10, 0), (10, n, 1)], CTRL)
    t.signal("-MRD", [(0, 5, 1), (5, 9, 0), (9, n, 1)], CTRL)
    t.signal("TPB", [(0, 6, 0), (6, 8, 1), (8, n, 0)], CTRL)
    r = t.signal("D0-D7", [(0, 5, "z"), (5, 5.6, "x"), (5.6, 9, "bus"), (9, n, "z")], DATA)
    band_label(t, r, 5.6, 9, "the memory's byte", DATA)
    f.dot(t.X(7.5), r[2] + 8, DATA, 5)
    f.text(t.X(7.5), r[2] + 26, "the Nano reads it here", size=11, anchor="middle", color=DATA)
    f.text(t.X(n), 134 + 6 * 44 + 22, "16 transfers: about 1.6 ms, not measured", size=12, anchor="end", color=MUTED)

    # the 1802: one cycle of 8 clocks
    top = 480
    f.text(24, top - 8, "The 1802's memory read: one machine cycle of 8 clocks at 1.76 MHz, about 4.5 µs", size=15,
           weight="bold")
    t = Timing(f, 24, top + 28, 104, row_h=44, name_w=150)
    grid(t, 8, top + 26, top + 28 + 6 * 44 - 4)
    m = 8.6
    TPA_UP, TPA_DN = 1 + NS(200), 2 + NS(200)
    TPB_UP, TPB_DN = 6.5 + NS(200), 7.5 + NS(200)
    MRD_DN, MRD_UP = 1.5 + NS(300), 8 + NS(300)
    r = t.signal("A0-A7", [(0, NS(300), "x"), (NS(300), 2.5, "bus"), (2.5, 2.5 + NS(350), "x"),
                           (2.5 + NS(350), m, "bus")], ADDR)
    band_label(t, r, NS(300), 2.5, "high byte", ADDR); band_label(t, r, 2.5 + NS(350), m, "low byte", ADDR)
    t.signal("TPA", [(0, TPA_UP, 0), (TPA_UP, TPA_DN, 1), (TPA_DN, m, 0)], CTRL)
    r = t.signal("-VMA", [(0, TPA_DN, "x"), (TPA_DN, m, 0)], CTRL)
    f.text(t.X(TPA_DN) + 10, (r[1] + r[2]) / 2 + 4, "made on the CPU card from the high byte captured at TPA", size=11, color=CTRL)
    t.signal("-MRD", [(0, MRD_DN, 1), (MRD_DN, MRD_UP, 0), (MRD_UP, m, 1)], CTRL)
    t.signal("TPB", [(0, TPB_UP, 0), (TPB_UP, TPB_DN, 1), (TPB_DN, m, 0)], CTRL)
    r = t.signal("D0-D7", [(0, MRD_DN, "z"), (MRD_DN, 3.5, "x"), (3.5, MRD_UP, "bus"), (MRD_UP, m, "z")], DATA)
    band_label(t, r, 3.5, MRD_UP, "the memory's byte", DATA)
    f.text(t.X(7), r[2] + 22, "the 1802 takes it as TPB ends", size=11, anchor="middle", color=DATA)
    key(f, 24, 842, ["bus", "x", "z"])
    f.text(640, 846, "High is up; a line whose name starts with - does its job when low.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "busdrv-memory-read.svg"))


# ---------------------------------------------------------------------------------------------------------------
def talking():
    f = Figure(1100, 360, "A laptop and the bus driver joined by a USB cable: one command goes out, the card's answer "
                          "comes back")
    f.title_block("One command, one answer",
                  "The Nano appears on the laptop as a serial port. Here: read the byte at 9034 (hex), sent as 36916 decimal.")
    laptop(f, 60, 120, ("s5busdrv.py", "or a terminal"))
    f.chip(820, 110, 240, 110, "nano", "Bus driver", "Arduino Nano", "and the two expanders")
    f.path("M190,170 L816,170", "#9ca3af", 6)
    f.text(250, 162, "USB cable", size=12, color=MUTED)
    f.wire([(250, 140), (790, 140)], INK, 2.5)
    f.rect(400, 96, 200, 30, stroke=INK, fill="#ffffff", sw=1.5, rx=4)
    f.text(500, 116, "RDMEM:36916#", size=14, anchor="middle", mono=True, weight="bold")
    f.wire([(790, 200), (250, 200)], INK, 2.5)
    f.rect(390, 212, 180, 78, stroke=INK, fill="#f6f8fa", sw=1.5, rx=4)
    f.lines(406, 234, ["Data: 82", "Complete", ">>"], size=14, gap=22, mono=True)
    f.lines(590, 236, ["the byte, in decimal (52 hex)", "the command is done", "the prompt: ready for the next"],
            size=12, gap=22, color=MUTED)
    f.text(24, 336, "Example values, not a reading from the machine. A command is a name, a colon, its operands and #; "
           "every answer ends with Complete (or Error:) and the prompt >>.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "busdrv-talking.svg"))


# ---------------------------------------------------------------------------------------------------------------
def stepping():
    f = Figure(1100, 740, "The bus driver stepping the CPU card's clock: a flying lead from J2 pin 1 (SPARE1) to the "
                          "CPU card's clock divider, and one bus cycle as 16 edges with the bus read after each")
    f.title_block("Stepping the CPU card's clock",
                  "The CPU card stays in and runs the program; the bus driver, as a monitor, supplies each clock edge.")
    # the two cards
    f.rect(40, 120, 440, 190, stroke=INK, fill="#ffffff", sw=1.5, rx=6)
    f.text(260, 144, "CPU card", size=15, anchor="middle", weight="bold")
    f.chip(70, 170, 130, 80, "off", "oscillator", "crystal can")
    f.rect(250, 226, 70, 30, stroke=INK, fill="#ffffff", sw=1.5, rx=3)
    f.text(285, 246, "jumper", size=12, anchor="middle")
    f.chip(340, 160, 120, 100, "off", "IC8", "74LS74", "divides by 2")
    f.wire([(200, 210), (230, 210), (230, 235), (250, 235)], CTRL, 2)
    f.wire([(320, 241), (336, 241), (336, 210), (340, 210)], CTRL, 2)
    f.text(338, 278, "pin 3: clock in", size=11, color=MUTED)
    f.text(400, 296, "out: the 1802's clock", size=11, anchor="middle", color=MUTED)
    f.rect(620, 120, 440, 190, stroke=INK, fill="#ffffff", sw=4, rx=6)
    f.text(640, 144, "Bus driver (monitor)", size=15, weight="bold")
    f.chip(650, 170, 160, 80, "u1", "U1", "MCP23017", "GPA7 = SPARE1")
    f.rect(900, 190, 130, 40, stroke=AREA["spare"][0], fill=AREA["spare"][1], sw=2, rx=4)
    f.text(965, 215, "J2 pin 1", size=13, anchor="middle", weight="bold")
    f.wire([(810, 210), (896, 210)], CTRL, 2)
    # the flying lead
    f.path("M965,190 C965,30 290,30 285,222", CTRL, 3, dash="8 5", arrow="end")
    f.lines(500, 160, ["flying lead:", "SPARE1 in place", "of the oscillator"], size=13, gap=17, color=CTRL,
            weight="bold")
    f.text(40, 334, "Both cards stand in the bus as usual and share the same 30 lines; the lead is the only extra wire. "
           "Since 2026-11-01 the jumper picks the oscillator or SPARE1.", size=12, color=MUTED)

    # one bus cycle as 16 SPARE1 edges
    top = 390
    f.text(24, top, "CLK:16# — sixteen rising edges on SPARE1: one 1802 machine cycle (8 clock periods)", size=15,
           weight="bold")
    t = Timing(f, 24, top + 40, 52, row_h=48, name_w=160)
    n = 16.5
    for i in range(17):
        f.path("M%g,%g L%g,%g" % (t.X(i), top + 30, t.X(i), top + 40 + 4 * 48 + 20), RULE, 1, dash="4 4")
    for i in range(1, 17):
        f.text(t.X(i - 0.5), top + 26, str(i), size=11, anchor="middle", color=MUTED)
    sp = []
    for i in range(16):
        sp += [(i, i + 0.3, 1), (i + 0.3, i + 1, 0)]
    sp = [(0, 0.0001, 0)] + sp
    t.signal("SPARE1", [(a, b, l) for a, b, l in sp if b > a] + [(16, n, 0)], CTRL)
    ck = []
    for i in range(16):
        ck.append((i, i + 1, 1 if i % 2 == 0 else 0))
    t.signal("1802 clock", ck + [(16, n, 1)], CTRL)
    t.signal("TPA", [(0, 2, 0), (2, 4, 1), (4, n, 0)], CTRL)
    r = t.signal("TPB", [(0, 13, 0), (13, 15, 1), (15, n, 0)], CTRL)
    ry = r[2] + 34
    for i in range(16):
        f.dot(t.X(i + 0.65), ry, INK, 5)
    f.text(t.X(0), ry + 26, "• the whole bus read after each edge; a line is printed when anything changed", size=12,
           color=INK)
    f.text(24, 694, "Each SPARE1 rising edge toggles IC8, so it is one edge of the 1802's clock. TPA and TPB are drawn "
           "a clock period wide, from the edges that start them (the section 5 picture draws them", size=12, color=MUTED)
    f.text(24, 712, "about 200 ns after those edges, the 1802's own delay, which does not show when the clock is stepped). The 1802 is static and waits between edges.", size=12,
           color=MUTED)
    f.save(os.path.join(OUT, "busdrv-stepping.svg"))


# ---------------------------------------------------------------------------------------------------------------
def renders():
    b = os.path.join(KI, "rev-b")
    groups = {"nano": ["A1"], "u1": ["U1"], "u2": ["U2"], "i2c": ["R1", "R2", "R3"],
              "sense": ["R4", "R5", "R6", "D1"], "spare": ["J2"], "base": ["J1"]}
    tag = {"A1": "A1 Nano", "U1": "U1\nMCP23017", "U2": "U2\nMCP23017", "J1": "J1 bus", "J2": "J2", "D1": "D1 PWR"}
    no_tag = {"R1", "R2", "R3", "R4", "R5", "R6"}
    keys = [("nano", "the Nano: USB to the laptop, I²C to the expanders"),
            ("u1", "U1, MCP23017 at 20: D0-D6, A0-A6, SPARE1, SPARE2"),
            ("u2", "U2, MCP23017 at 21: D7, A7, timing and control, SPARE3, SPARE4"),
            ("i2c", "I²C and reset: R1, R2 (4.7k pull-ups), R3 (10k)"),
            ("sense", "power sense and LED: R4, R5, R6, D1 (PWR)"),
            ("spare", "spare header J2"),
            ("base", "the bus connector J1")]
    note = ["Drawn from the board layout. C1-C3 (bypass) are not tinted.",
            "The Nano's own +5 V pin is not joined to the bus: USB never powers it."]
    A.tinted_render(os.path.join(b, "busdrv-b.kicad_pcb"), os.path.join(b, "busdrv-b-populated-render-top.png"),
                    groups, tag, no_tag, keys, note, "busdrv-b-areas.png")
    c = os.path.join(KI, "rev-c")
    groups = {"nano": ["U4"], "u1": ["U1"], "u2": ["U2"], "i2c": ["R1", "R2", "R3"],
              "sense": ["R4", "R5", "R6", "LED1"], "spare": ["J2"], "base": ["J1"],
              "new": ["U3", "J3", "J4", "R7", "R8", "R9"]}
    tag = {"U4": "U4 Nano", "U1": "U1\nMCP23017", "U2": "U2\nMCP23017", "U3": "U3\nMCP23017", "J1": "J1 bus (36)",
           "J2": "J2", "J3": "J3", "J4": "J4 DEBUG", "LED1": "PWR"}
    no_tag = {"R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9"}
    keys = [("nano", "the Nano (called U4 on Rev C)"), ("u1", "U1, as on Rev B"), ("u2", "U2, as on Rev B"),
            ("i2c", "I²C and reset, as on Rev B"), ("sense", "power sense and LED, as on Rev B"),
            ("spare", "J2: CLK OUT, PROBE1-2, SPARE1-4"), ("base", "the 36-pin bus connector J1"),
            ("new", "new on Rev C: U3 (the third expander), J3, J4 DEBUG, R7 (CLK OUT), R8, R9 (probes)")]
    note = ["Drawn from the board layout, as ordered on 2026-12-02; not built yet.",
            "C1-C4 (bypass) are not tinted."]
    A.tinted_render(os.path.join(c, "busdrv-c.kicad_pcb"), os.path.join(c, "busdrv-c-populated-render-top.png"),
                    groups, tag, no_tag, keys, note, "busdrv-c-areas.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    expanders()
    memory_read()
    talking()
    stepping()
    renders()
    print("written to", OUT)


if __name__ == "__main__":
    main()
