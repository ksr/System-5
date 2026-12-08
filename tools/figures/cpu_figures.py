# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/cpu-card-intro.md: the CPU card Rev A, as built, drawn for a builder or a hobbyist who
has never seen System-5.

    python3 tools/figures/cpu_figures.py      writes docs/manual/images/cpu-*.svg and the tinted render

The style is cardfig.py, shared with YACC1-D and P32W; the small helpers (clock grid, tags on white, the waveform key)
are memory_figures.py's. Every fact drawn here is from docs/manual/cpu-card.md, the Rev A board and netlist
(hardware/cpu/kicad/rev-a: cpu-rev-a.kicad_pcb, reports/netlist.net), the rework and bring-up notes
(hardware/cpu/eagle/rev-a/rework, bringup), and the 1802 bus timing as software/s5emu/s5emu/timing.py uses it.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import (Figure, name_areas, Timing, AREA, RENDER as RENDER_LINE, ADDR, DATA, CTRL, INK, MUTED,  # noqa: E402
                     RULE)
from memory_figures import grid, band_label, key, board_frame, block, edge_window, edge_key   # noqa: E402

# "lime", as YACC1-D's cardfig.py has it since its 7e620b5f (same name, same values on every system)
AREA.setdefault("lime", ("#4d7c0f", "#ecfccb"))
RENDER_LINE.setdefault("lime", "#a3e635")

# the CPU card's areas and their colours (the key of the page's table in section 2); ROM yellow and LEDs brown as on
# the memory card's page, the address latch violet as the memory card's address latches
name_areas(cpu="grey", clock="lime", reset="orange", latch="violet", rom="yellow", vma="pink", led="brown")

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "docs", "manual", "images")
REV_A = os.path.join(REPO, "hardware", "cpu", "kicad", "rev-a")
PCB = os.path.join(REV_A, "cpu-rev-a.kicad_pcb")
RENDER = os.path.join(REV_A, "cpu-rev-a-populated-render-top.png")


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine(this="CPU card", sub="The 1802 on this card runs every cycle.", out_name="cpu-in-the-machine.svg"):
    """The 2005 machine's five cards on the bus, one of them (this) marked; every 2005 card's page uses it."""
    f = Figure(1100, 430, "The %s among System-5's cards on the bus" % this)
    f.title_block("Where the %s sits in the machine" % this,
                  "Five cards stand in the backplane, all wired to the same 30 lines. " + sub)
    cards = [
        ("CPU card", ["the 1802 processor,", "its clock and reset,", "the 4K boot ROM", "at F000-FFFF;",
                                  "it drives -VMA"], [(ADDR, "out"), (DATA, "both"), (CTRL, "both")], "off"),
        ("Memory card", ["RAM at 0000-6FFF,", "EPROM at 8000-EFFF"], [(ADDR, "in"), (DATA, "both"), (CTRL, "in")], "off"),
        ("6845 video card", ["the text screen:", "its video RAM and", "the controller chip", "at 7000-7FFF"],
         [(ADDR, "in"), (DATA, "both"), (CTRL, "in")], "off"),
        ("IO card", ["the keyboard, read", "through input port 1;", "a key waiting: -EF low"], [(DATA, "out"), (CTRL, "both")], "off"),
        ("IDE/CF card", ["the disk: a", "CompactFlash card in", "an IDE adapter, on", "ports 2 and 3"],
         [(DATA, "both"), (CTRL, "in")], "off"),
    ]
    lines = {ADDR: 292, DATA: 310, CTRL: 328}
    w, gap, x0, top, bot = 196, 14, 30, 92, 260
    f.rect(20, 278, 1060, 64, stroke=INK, fill="#fafafa", rx=4)
    for c, y in lines.items():
        f.path("M30,%g L1070,%g" % (y, y), c, 4)
    for i, (name, words, links, kind) in enumerate(cards):
        x = x0 + i * (w + gap)
        if name == this:
            name, kind = name + " (this page)", "this"
        if kind == "this":          # this card: a heavy outline, not an area colour
            f.rect(x, top, w, bot - top, stroke=INK, fill="#ffffff", sw=4, rx=6)
        else:
            f.area(x, top, w, bot - top, kind)
        if len(name) > 22:          # a long name and "(this page)" on two lines
            head, _, tail = name.partition(" (")
            f.text(x + w / 2, top + 24, head, size=15, anchor="middle", weight="bold")
            f.text(x + w / 2, top + 42, "(" + tail, size=12, anchor="middle", color=MUTED)
            f.lines(x + 14, top + 66, words, size=13, gap=18)
        else:
            f.text(x + w / 2, top + 26, name, size=15 if kind == "this" else 14, anchor="middle", weight="bold")
            f.lines(x + 14, top + 56, words, size=13, gap=18)
        for j, (c, d) in enumerate(links):
            lx = x + 48 + j * 50
            y1, y2 = bot, lines[c]
            f.wire([(lx, y1), (lx, y2)] if d == "out" else [(lx, y2), (lx, y1)], c, 2.5,
                   arrow="both" if d == "both" else "end")
    f.text(30, 366, "The bus: one row of 30 pins along the bottom edge of every card; pin n of one card is wired to pin n "
           "of every other.", size=13, weight="bold")
    f.text(30, 385, "Address: A0-A7, a 16-bit address in two halves, high byte first. Data: D0-D7, both ways. Control: TPA, TPB, -MRD, "
           "-MRW, -VMA, N0-N2, -RESET, -INT, -EF, Q. Power: +5 V, ground.", size=13)
    f.legend(30, 412, [("wire", ADDR, "address"), ("wire", DATA, "data"), ("wire", CTRL, "control: strobes, selects, flags")],
             size=12)
    f.text(540, 412, "Arrowhead at a card: it reads; at the bus: it drives. Crossing lines are not joined.", size=12,
           color=MUTED)
    f.save(os.path.join(OUT, out_name))


# ---------------------------------------------------------------------------------------------------------------
# The LEDs as they sit along the top edge with the card standing, left to right (LED5 ... LED1)
LEDS = [("LED5", "VMA"), ("LED4", "Q"), ("LED3", "CLEAR"), ("LED2", "WAIT"), ("LED1", "PWR")]
LIT, DARK, DEPENDS = "lit", "dark", "depends"


def led(f, x, y, state, name):
    if state == LIT:
        f.circle(x, y, 13, stroke="#991b1b", fill="#ef4444", sw=2)
        f.circle(x - 4, y - 4, 3.5, stroke="none", fill="#fecaca", sw=0)
    elif state == DARK:
        f.circle(x, y, 13, stroke="#7f1d1d", fill="#4b1d1d", sw=2)
    else:
        f.circle(x, y, 13, stroke="#991b1b", fill="#ffffff", sw=2)
        f.text(x, y + 5, "?", size=14, anchor="middle", weight="bold", color="#991b1b")
    f.text(x, y + 30, name, size=11, anchor="middle", weight="bold")


def modes():
    f = Figure(1060, 650, "The 1802's four modes as the CPU card sets them, with the card's five LEDs in each")
    f.title_block("Four modes from two lines: CLEAR and WAIT",
                  "Each square is one mode: the levels that select it, the command line that selects it in the 2005 design, and how the LEDs look.")
    cx0, cy0, cw, chh = 200, 140, 420, 200
    # the column and row heads
    for j, (lv, s) in enumerate(((1, "WAIT high"), (0, "WAIT low"))):
        f.text(cx0 + j * cw + cw / 2 - 4 * j, cy0 - 16, s, size=15, anchor="middle", weight="bold", color=CTRL)
    for i, (lv, s) in enumerate(((1, "CLEAR high"), (0, "CLEAR low"))):
        f.text(cx0 - 16, cy0 + i * chh + chh / 2 + 5, s, size=15, anchor="end", weight="bold", color=CTRL)
    cells = {
        (1, 1): ("run", "runs the program", "-RUN", {"VMA": DEPENDS, "Q": DEPENDS, "CLEAR": LIT, "WAIT": LIT, "PWR": LIT}),
        (1, 0): ("pause", "stops where it is and holds", "-PAUSE",
                 {"VMA": DEPENDS, "Q": DEPENDS, "CLEAR": LIT, "WAIT": DARK, "PWR": LIT}),
        (0, 1): ("reset", "stops; sets Q, P, X and R0 to 0", "-RESET",
                 {"VMA": LIT, "Q": DARK, "CLEAR": DARK, "WAIT": LIT, "PWR": LIT}),
        (0, 0): ("load", "waits for bytes by DMA", "-LOAD",
                 {"VMA": DEPENDS, "Q": DEPENDS, "CLEAR": DARK, "WAIT": DARK, "PWR": LIT}),
    }
    for (clear, wait), (name, what, cmd, leds) in cells.items():
        x = cx0 + (0 if wait else cw)
        y = cy0 + (0 if clear else chh)
        f.rect(x + 6, y + 6, cw - 12, chh - 12, stroke=INK, fill="#fafafa" if name != "run" else "#ffffff",
               sw=3 if name == "run" else 1.5, rx=8)
        f.text(x + 26, y + 40, name.upper(), size=20, weight="bold")
        f.text(x + 26, y + 64, what, size=13)
        f.text(x + 26, y + 86, "in the 2005 design: a low pulse on %s" % cmd, size=12, color=CTRL)
        for k, (ref, lab) in enumerate(LEDS):
            led(f, x + 50 + k * 76, y + 130, leds[lab], lab)
    # what the LEDs mean
    led(f, 40, 582, LIT, ""); f.text(60, 587, "lit", size=13)
    led(f, 120, 582, DARK, ""); f.text(140, 587, "dark", size=13)
    led(f, 214, 582, DEPENDS, ""); f.text(234, 587, "depends on the program", size=13)
    f.lines(430, 572, ["The LEDs left to right as they sit along the top edge with the card standing.",
                       "VMA is lit in reset: a reset clears the boot flip-flop, so the boot ROM answers (section 7)."],
            size=12, gap=17, color=MUTED)
    f.lines(24, 614, ["In the machine only reset (at power-on) and run are used: nothing is plugged into the front panel header,",
                      "and on the card as built a low -RESET does not reset the 1802 (section 5)."], size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "cpu-modes.svg"))


# ---------------------------------------------------------------------------------------------------------------
# The bus cycle in clocks of T = 568 ns (1.76 MHz), from software/s5emu/s5emu/timing.py (the 1802 data sheet's
# figure 4): the high byte on A0-A7 valid by 850 ns (typically 600); TPA rises 200-300 ns after clock 1 and falls
# 200-300 ns after clock 2; the low byte changes from 2.5T + 175 ns and is valid by 2.5T + 350 ns.
# IC1: 74LS374 (as built) clock to Q 28 ns, setup 20 ns; 74LS373 (as drawn) D to Q 18 ns, enable to Q 30 ns.
T = 568.0
NS = lambda ns: ns / T
HI_BUS, HI_TYP = NS(850), NS(600)
TPA_UP, TPA_UP_LATE = 1 + NS(200), 1 + NS(300)
TPA_DN, TPA_DN_LATE = 2 + NS(200), 2 + NS(300)
LO_CHG, LO_BUS = 2.5 + NS(175), 2.5 + NS(350)
SETUP_374 = NS(20)


def address_latch():
    f = Figure(1100, 560, "The CPU card's high address latch IC1: the 74LS374 fitted, against the 74LS373 drawn")
    f.title_block("Capturing the high byte: IC1 as built, and as designed",
                  "1.76 MHz assumed (crystal unread): a cycle is 8 clocks, about 4.5 µs; the numbers count clocks from its start. "
                  "Worst case, from the 1802's data sheet.")
    t = Timing(f, 24, 124, 96, row_h=60, name_w=250)
    n = 5
    grid(t, n, 108, 376)
    r = t.signal("A0-A7 (bus)", [(0, HI_BUS, "x"), (HI_BUS, LO_CHG, "bus"), (LO_CHG, LO_BUS, "x"), (LO_BUS, n, "bus")], ADDR)
    band_label(t, r, HI_BUS, LO_CHG, "high byte", ADDR); band_label(t, r, LO_BUS, n, "low byte", ADDR)
    r = t.signal("TPA", [(0, TPA_UP, 0), (TPA_UP_LATE, TPA_DN, 1), (TPA_DN_LATE, n, 0)], CTRL)
    edge_window(t, r, TPA_UP, TPA_UP_LATE, True); edge_window(t, r, TPA_DN, TPA_DN_LATE, False)
    q374 = TPA_UP_LATE + NS(28)
    r = t.signal("IC1 74LS374 (built)", [(0, TPA_UP, "bus"), (TPA_UP, q374, "x"), (q374, n, "bus")], ADDR)
    band_label(t, r, 0, TPA_UP, "old", ADDR); band_label(t, r, q374, n, "what A0-A7 held as TPA rose", ADDR)
    q373 = HI_BUS + NS(18)
    r = t.signal("74LS373 (2005 schematic)", [(0, TPA_UP, "bus"), (TPA_UP, q373, "x"), (q373, n, "bus")], ADDR, label_color=MUTED)
    band_label(t, r, 0, TPA_UP, "old", ADDR); band_label(t, r, q373, n, "the high byte: copied while TPA is high, then held", ADDR)
    # the race: TPA may rise before the high byte is valid (plus the 374's setup time)
    ya, yb = 112, 298
    xa, xb = t.X(TPA_UP), t.X(HI_BUS + SETUP_374)
    f.rect(xa - 3, ya, xb - xa + 6, yb - ya, stroke=CTRL, fill="none", sw=2, rx=3, dash="6 4")
    f.wire([(xa, 392), (xa, 368)], CTRL, 2)
    f.lines(xa - 6, 410, ["TPA rises as early as 768 ns: the 374 captures A0-A7 here.",
                          "The high byte is valid by 850 ns, and the 374 wants it 20 ns before its edge:",
                          "worst case 102 ns short. Typically the byte is there by 600 ns: 148 ns to spare."],
            size=13, weight="bold", color=CTRL, gap=19)
    f.lines(24, 486, ["The 373 the 2005 schematic calls for copies A0-A7 while TPA is high and holds what it has when TPA falls (from 1336 ns),",
                      "almost 500 ns after the byte is valid. The dashed box is the worst-case race (the timing review has the numbers).",
                      ("Only clocks 0-5 are drawn: IC1 holds its byte to the next cycle's TPA.", {"color": MUTED})],
            size=12, gap=17)
    key(f, 24, 546, ["bus", "x"])
    edge_key(f, 470, 546)
    f.save(os.path.join(OUT, "cpu-address-latch.svg"))


# ---------------------------------------------------------------------------------------------------------------
def boot_map():
    f = Figure(1060, 770, "The memory map just after a reset, and once the boot ROM answers only at F000-FFFF")
    f.title_block("The boot ROM below 8000 and at F000-FFFF, then only at F000-FFFF",
                  "IC8B, the boot flip-flop, makes the switch: a reset clears it, and the first address with A15 = 1 sets it (as built).")
    top, bot, w = 130, 690, 230
    k = (bot - top) / 16.0

    def Y(a): return bot - a / 0x1000 * k
    xs = (150, 640)
    heads = (("Just after a reset", "IC8B clear: -VMA high below 8000 and at F000-FFFF"),
             ("After the first address of 8000 or above", "IC8B set: -VMA high only at F000-FFFF"))
    others = {0x7: "the 6845 video card", 0xF: None}
    for col, x in enumerate(xs):
        f.text(x + w / 2, top - 34, heads[col][0], size=15, anchor="middle", weight="bold")
        f.text(x + w / 2, top - 14, heads[col][1], size=12, anchor="middle", color=CTRL)
        for b in range(16):
            y0 = Y((b + 1) * 0x1000)
            rom = (col == 0 and b < 8) or b == 0xF
            block(f, x, y0, w, k, "rom" if rom else None)
            if rom:
                f.text(x + w / 2, y0 + k / 2 + 5, "boot ROM, its bytes 000-FFF", size=12, anchor="middle",
                       color=AREA["rom"][0], weight="bold" if b in (0, 0xF) else "normal")
            else:
                who = "the 6845 video card" if b == 7 else ("memory card: RAM" if b < 7 else "memory card: EPROM")
                if col == 0: who = "memory card: EPROM *"
                f.text(x + w / 2, y0 + k / 2 + 5, who, size=12, anchor="middle", color=MUTED)
        f.rect(x, top, w, bot - top, stroke=INK, sw=2, rx=0)
        for b in range(16):
            f.text(x - 10, Y(b * 0x1000) - k / 2 + 5, "%X000" % b, size=12, anchor="end", mono=True)
    # the step from one to the other
    ax, ay = xs[0] + w + 20, Y(0x8000)
    f.wire([(ax, ay), (xs[1] - 70, ay)], INK, 3)
    f.lines(ax + 8, ay - 84, ["The 1802 starts at 0000.", "HBIOS's first bytes, F8 F0 B0,", "load F0 into the high byte of",
                              "R0, the program counter: the", "next fetch is from F003."], size=12, gap=16)
    f.lines(ax + 8, ay + 26, [("F003: A15 goes to 1 for the first", {"weight": "bold"}),
                              ("time and sets IC8B. The ROM", {"weight": "bold"}),
                              ("answers there too: its byte 003,", {"weight": "bold"}),
                              ("the program's very next byte.", {"weight": "bold"})], size=12, gap=16)
    f.lines(ax + 8, ay + 110, ["The 2732 sees only A0-A11, so", "0003 and F003 are the same byte", "of the chip."],
            size=12, gap=16, color=MUTED)
    f.lines(24, 712, ["* An address of 8000-EFFF has A15 = 1: it sets IC8B as TPA rises, early in that cycle, so the memory card answers it, never the boot ROM."],
            size=12, color=MUTED)
    f.legend(24, 738, [("rom", "the boot ROM (IC2) answers; -VMA high, the bus cards keep off"),
                       ("off", "a bus card answers; -VMA low")], size=13)
    f.text(1036, 756, "Grey lettering: the block belongs to another card (the memory card's jumpers as set in the machine).", size=11, color=MUTED,
           anchor="end")
    f.save(os.path.join(OUT, "cpu-boot-map.svg"))


# ---------------------------------------------------------------------------------------------------------------
def vma_logic():
    """The ROM window, the boot flip-flop and -VMA, as built (the rework of IC8B as worked out from photographs)."""
    pin = lambda x, y, t, c, a="start": f.text(x, y, t, size=12, color=c, anchor=a, mono=True)
    f = Figure(1100, 690, "The CPU card's -VMA logic: the ROM window, the boot flip-flop and the jumpers, as built")
    f.title_block("Who answers: the boot ROM or the bus cards",
                  "-VMA high: the boot ROM has the bus and the other cards keep off. Jumpers as set in the machine.")
    # the bus
    f.rect(20, 96, 110, 470, stroke=INK, fill="#fafafa", rx=4)
    f.text(75, 88, "the bus", size=14, anchor="middle", weight="bold")
    # IC1, the latch
    f.chip(190, 110, 150, 110, "latch", "IC1", "74LS374", "captures A0-A7 as TPA rises")
    f.wire([(130, 140), (190, 140)], ADDR, 3); pin(136, 133, "A0-A7", ADDR)
    f.wire([(130, 196), (190, 196)], CTRL, 2.5); pin(136, 189, "TPA", CTRL)
    # IC9 and SV2
    f.chip(520, 110, 150, 110, "vma", "IC9", "74ALS138", "one output per 4K")
    f.wire([(340, 140), (520, 140)], ADDR, 3); pin(350, 133, "A12-A14 (latched)", ADDR)
    f.wire([(340, 196), (400, 196)], ADDR, 3, arrow=None); pin(346, 189, "A15", ADDR)
    f.dot(400, 196, ADDR)
    f.rect(420, 180, 64, 32, stroke=AREA["vma"][0], fill=AREA["vma"][1], rx=4)
    f.text(452, 201, "SV2: H", size=12, anchor="middle", weight="bold")
    f.wire([(400, 196), (420, 196)], ADDR, 3, arrow=None); f.wire([(484, 196), (520, 196)], ADDR, 3)
    f.text(452, 232, "enable: A15 = 1", size=11, anchor="middle", color=MUTED)
    # SV4: the window
    f.wire([(670, 165), (720, 165)], CTRL, 2.5, arrow=None)
    f.rect(720, 149, 72, 32, stroke=AREA["vma"][0], fill=AREA["vma"][1], rx=4)
    f.text(756, 170, "SV4: 7", size=12, anchor="middle", weight="bold")
    f.wire([(792, 165), (880, 165), (880, 300)], CTRL, 2.5)
    f.text(800, 156, "window: low at F000-FFFF", size=12, color=CTRL, weight="bold")
    f.text(700, 200, "Y7: block 7 of the half", size=11, color=MUTED)
    # IC8B, the boot flip-flop
    f.chip(480, 290, 190, 120, "vma", "IC8B", "74LS74, half", "the boot flip-flop")
    f.wire([(400, 196), (400, 320), (480, 320)], ADDR, 2.5); f.text(472, 314, "CLK", size=11, anchor="end", color=ADDR)
    f.text(575, 432, "D and PRE on +5 V: the first rising A15 sets it", size=11, anchor="middle", color=MUTED)
    f.wire([(130, 386), (480, 386)], CTRL, 2.5); pin(136, 379, "-RESET", CTRL)
    f.text(472, 380, "CLR", size=11, anchor="end", color=CTRL)
    f.wire([(670, 330), (830, 330)], CTRL, 2.5); f.text(680, 322, "Q = 1: boot over", size=12, color=CTRL)
    # IC7D, the NAND
    f.chip(830, 300, 100, 70, "vma", "IC7D", "NAND", None)
    f.wire([(930, 335), (960, 335)], CTRL, 2.5, arrow=None)
    f.rect(960, 319, 90, 32, stroke=AREA["vma"][0], fill=AREA["vma"][1], rx=4)
    f.text(1005, 340, "SV5: 3-4", size=12, anchor="middle", weight="bold")
    f.text(1005, 311, "Boot/REMAP", size=11, anchor="middle", color=MUTED)
    # -VMA: out to the bus, to the ROM, to the LED
    f.wire([(1005, 351), (1005, 380)], CTRL, 3, arrow=None)
    f.wire([(1005, 380), (1005, 480), (130, 480)], CTRL, 3)
    pin(136, 473, "-VMA", CTRL); f.text(136, 498, "pin 26, to every card", size=11, color=MUTED)
    f.text(1000, 470, "-VMA", size=14, anchor="end", weight="bold", color=CTRL)
    for x, (ref, role, dest) in ((640, ("IC6B", "NOT, open collector", "IC2 /CE")), (330, ("IC6D", "NOT", "LED5 VMA"))):
        f.dot(x, 480, CTRL)
        f.wire([(x, 480), (x, 520)], CTRL, 2.5)
        f.chip(x - 70, 520, 140, 46, "vma", ref, None, role, size=13)
        f.wire([(x + 70, 543), (x + 120, 543)], CTRL, 2.5)
    f.chip(760, 522, 170, 44, "rom", "IC2: the boot ROM", None, None, size=13)
    f.text(845, 584, "on while -VMA is high (R13 pull-up)", size=11, anchor="middle", color=MUTED)
    f.chip(450, 522, 110, 44, "led", "LED5", None, None, size=13)
    f.text(505, 584, "lit while -VMA is high", size=11, anchor="middle", color=MUTED)
    f.lines(24, 612, ["-VMA = NAND(window, Q): low only outside F000-FFFF once the boot is over; so high at F000-FFFF always, and everywhere until the boot is over.",
                      ("SV5's other positions: 1-2 Boot only (-VMA = NOT Q: the ROM until the boot is over, then never); 5-6 no ROM (-VMA on ground).",
                       {"color": MUTED}),
                      ("In the 2005 design IC8B was set by the window (PRE) with D and CLK on ground; the rework, worked out from photographs, gives what is drawn here.",
                       {"color": MUTED})], size=12, gap=18)
    f.legend(24, 676, [("wire", ADDR, "address"), ("wire", CTRL, "control: strobes, selects, flags")], size=12)
    f.save(os.path.join(OUT, "cpu-vma-logic.svg"))


# ---------------------------------------------------------------------------------------------------------------
GROUPS = {
    "cpu": ["U$1", "U$2", "JP1", "JP2", "JP3", "JP4", "SV3", "SV6", "R7", "R11", "R12", "C14"] +
           ["C%d" % i for i in range(3, 14)],
    "clock": ["Q1", "IC7", "IC8", "R8", "R9", "R10", "C2"],
    "reset": ["U1", "S1", "SV1", "R6", "IC5", "R5", "C1", "IC3", "IC4", "R1", "R2", "R3", "R4"],
    "latch": ["IC1"],
    "rom": ["IC2"],
    "vma": ["IC9", "IC6", "SV2", "SV4", "SV5", "R13"],
    "led": ["LED1", "LED2", "LED3", "LED4", "LED5", "R14", "R15", "R16", "R17", "R18"],
}
TAG = {"U$1": "U$1\nHC1802A", "U$2": "U$2 bus", "IC1": "IC1\n74LS374", "IC2": "IC2\n2732 ROM", "IC7": "IC7\n7400",
       "IC8": "IC8\n74LS74", "U1": "U1\nDS1232", "IC9": "IC9\n74ALS138", "IC6": "IC6\n74x05", "IC5": "IC5\n74LS123",
       "IC3": "IC3\n74LS20", "IC4": "IC4\n74LS20", "Q1": "Q1"}
NO_TAG = {"R%d" % i for i in range(1, 19)} | {"C%d" % i for i in range(1, 15)} | \
         {"JP1", "JP2", "JP3", "JP4", "SV1", "SV2", "SV3", "SV4", "SV5", "SV6", "S1", "LED1", "LED2", "LED3", "LED4", "LED5"}
KEY = [("cpu", "the 1802, the bus connector, flag jumpers, headers, capacitors"), ("clock", "clock: crystal, oscillator, ÷2"),
       ("reset", "reset and run control"), ("latch", "high address latch"), ("rom", "boot ROM"),
       ("vma", "ROM window and -VMA"), ("led", "LEDs")]


def pad_boxes(pcb=PCB):
    """Each footprint's pads as board coordinates (mm): {ref: (xmin, ymin, xmax, ymax)}."""
    import math
    s = open(pcb, encoding="utf-8").read()
    out = {}
    for blk in s.split("\n\t(footprint ")[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
        at = re.search(r'\(uuid "[^"]+"\)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', blk)
        x, y, r = float(at.group(1)), float(at.group(2)), math.radians(float(at.group(3) or 0))
        pts = []
        for m in re.finditer(r'\(pad "[^"]*" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([\d.]+) ([\d.]+)\)', blk):
            px, py, w, h = map(float, m.groups())
            ax, ay = x + px * math.cos(r) + py * math.sin(r), y - px * math.sin(r) + py * math.cos(r)
            pts += [(ax - w / 2, ay - h / 2), (ax + w / 2, ay + h / 2)]
        if pts:
            out[ref] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    return out


NOTE = ["Drawn from the 2005 board layout; the tags give the chips fitted (the 2005",
        "design: CDP1802, 74LS373 at IC1, CM1232 at U1, 74LS00, 74S138). The card",
        "also has rework (hand wiring) at the boot flip-flop and the reset circuit,",
        "and a clock-select jumper at IC8, added in 2026, on no drawing. A shared chip",
        "has the colour of the area that uses most of it: IC7's fourth gate and IC8's",
        "second half are the -VMA logic; IC6 gate A is reset, gate F the Q LED. The",
        "3D model draws the bypass capacitors tan: they are grey, with the processor."]


def board_frame_scan(im):
    """The board's edges in a render, the green found along several rows and columns: for a render where the middle
    row or column alone crosses a part or a silkscreen line at an edge (the 6845 keyboard card's, VIDEO-G's)."""
    px = im.convert("RGB").load()
    w, h = im.size
    green = lambda c: c[1] > 40 and c[1] > c[0] + 10 and c[1] > c[2]
    xs = [x for row in range(h // 4, 3 * h // 4, h // 20) for x in range(w) if green(px[x, row])]
    ys = [y for col in range(w // 4, 3 * w // 4, w // 20) for y in range(h) if green(px[col, y])]
    return min(xs), max(xs), min(ys), max(ys)


def tinted_render(pcb=PCB, render=RENDER, groups=GROUPS, tag=TAG, no_tag=NO_TAG, keys=KEY, note=NOTE,
                  out_name="cpu-rev-a-areas.png", solid=(), turn=True, frame=None):
    """A card's render (Rev A's by default), turned to stand as the card stands in the bus, every area outlined and
    tinted, parts tagged."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(render).convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, 255)), im)   # a transparent render on white
    s = open(pcb, encoding="utf-8").read()
    xs, ys = [], []
    for g in re.findall(r'\(gr_(?:line|rect)[^\n]*(?:\n[^\n]*){0,8}?Edge\.Cuts', s):
        for a, b in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)', g):
            xs.append(float(a)); ys.append(float(b))
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    l, r_, t, b = frame(im) if frame else board_frame(im)      # frame: a card's own finder, where the middle
    sx, sy = (r_ - l) / (bx1 - bx0), (b - t) / (by1 - by0)     # row or column crosses a part
    P = lambda x, y: (l + (x - bx0) * sx, t + (y - by0) * sy)
    boxes = pad_boxes(pcb)
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    tags, missing = [], []
    for kind, refs in groups.items():
        line = RENDER_LINE[kind]
        for ref in refs:
            if ref not in boxes:
                missing.append(ref); continue
            x0, y0, x1, y1 = boxes[ref]
            (ax, ay), (cx, cy) = P(x0 - 0.8, y0 - 0.8), P(x1 + 0.8, y1 + 0.8)
            box = [min(ax, cx), min(ay, cy), max(ax, cx), max(ay, cy)]
            d.rounded_rectangle(box, 5, fill=hexrgb(line) + (200 if ref in solid else 70,),
                                outline=hexrgb(line) + (255,), width=3)
            if ref not in no_tag:
                tags.append((ref, (x0 + x1) / 2, (y0 + y1) / 2, line))
    if missing: print("not on the board:", missing)
    im = Image.alpha_composite(im, over)
    W0, H0 = Image.open(render).size
    if turn:
        im = im.rotate(90, expand=True)             # stand the card up: the bus connector (left) to the bottom
        rot = lambda p: (p[1], W0 - p[0])
    else:                                           # a board that lies flat (the bus board): as drawn
        rot = lambda p: p
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 19)
    for ref, x, y, line in tags:
        px, py = rot(P(x, y))
        rows = tag.get(ref, ref).split("\n")
        tw = max(d.textlength(r, font=font) for r in rows)
        hh = 22 * len(rows)
        d.rounded_rectangle([px - tw / 2 - 6, py - hh / 2 - 3, px + tw / 2 + 6, py + hh / 2 + 3], 5,
                            fill=(255, 255, 255, 235), outline=hexrgb(line) + (255,), width=3)
        for i, r in enumerate(rows):
            rw = d.textlength(r, font=font)
            d.text((px - rw / 2, py - hh / 2 + i * 22), r, fill=(31, 35, 40, 255), font=font)
    (ax, ay), (cx, cy) = rot(P(bx0, by0)), rot(P(bx1, by1))
    m = 40
    im = im.crop((int(min(ax, cx)) - m, int(min(ay, cy)) - m, int(max(ax, cx)) + m, int(max(ay, cy)) + m))
    kh = 32 * len(keys) + 25 * len(note) + 46
    out = Image.new("RGB", (im.size[0], im.size[1] + kh), (255, 255, 255))
    out.paste(im.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    y0 = im.size[1] + 18
    for i, (kind, text) in enumerate(keys):
        x, y = 30, y0 + i * 32
        d.rounded_rectangle([x, y, x + 38, y + 22], 5, fill=hexrgb(RENDER_LINE[kind]), outline=(60, 60, 60), width=1)
        d.text((x + 50, y), text, fill=(31, 35, 40), font=font)
    for j, row in enumerate(note):
        d.text((30, y0 + len(keys) * 32 + 8 + j * 25), row, fill=(87, 96, 106), font=small)
    out.save(os.path.join(OUT, out_name))


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    modes()
    address_latch()
    boot_map()
    vma_logic()
    tinted_render(solid={"C%d" % i for i in range(3, 14)})
    print("written to", OUT)


if __name__ == "__main__":
    main()
