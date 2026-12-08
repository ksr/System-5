# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/memory-card-intro.md: the memory card Rev E drawn for a builder or a hobbyist who has
never seen System-5.

    python3 tools/figures/memory_figures.py      writes docs/manual/images/memory-*.svg and the tinted render

The style is cardfig.py, shared with YACC1-D and P32W. Every fact drawn here is from docs/manual/memory-card.md,
docs/manual/bus.md, docs/manual/system.md, the 1802 data sheet's timing as tools/timing_review.py uses it, and the
Rev E board itself (hardware/memory/kicad/rev-e: memory-rev-e.kicad_pcb for the part positions, reports/netlist.net
for the jumper wiring).
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import (Figure, name_areas, Timing, AREA, RENDER as RENDER_LINE, ADDR, DATA, CTRL, INK, MUTED,  # noqa: E402
                     RULE, PAPER)

# the memory card's areas and their colours (the key of the page's table in section 2)
name_areas(addr="violet", decode="orange", enable="pink", ram="teal", rom="yellow", led="brown", power="grey")

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, "docs", "manual", "images")
REV_E = os.path.join(REPO, "hardware", "memory", "kicad", "rev-e")
PCB = os.path.join(REV_E, "memory-rev-e.kicad_pcb")
RENDER = os.path.join(REV_E, "memory-rev-e-populated-render-top.png")

# the jumpers as set in the machine (memory-card.md, "As set in the machine"): block -> the chip it is given to
BLOCKS = {0x0: "ram", 0x1: "ram", 0x2: "ram", 0x3: "ram", 0x4: "ram", 0x5: "ram", 0x6: "ram", 0x7: None,
          0x8: "rom", 0x9: "rom", 0xA: "rom", 0xB: "rom", 0xC: "rom", 0xD: "rom", 0xE: "rom", 0xF: None}
LIGHTBLUE = "#dbeafe"


def block(f, x, y, w, h, kind):
    """One block of a memory map: an area colour, or a dashed white box for another card."""
    if kind: f.area(x, y, w, h, kind, rx=0)
    else: f.rect(x, y, w, h, stroke=MUTED, fill="#ffffff", rx=0, dash="5 4")


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    f = Figure(1100, 430, "The memory card among System-5's cards on the bus")
    f.title_block("Where the memory card sits in the machine",
                  "Five cards stand in the backplane, all wired to the same 30 lines. The 1802 on the CPU card runs every bus cycle.")
    cards = [
        ("CPU card", ["the 1802 processor,", "its clock and reset,", "the 4K boot ROM", "at F000-FFFF;",
                      "it drives -VMA"],
         [(ADDR, "out"), (DATA, "both"), (CTRL, "both")], "off"),
        ("Memory card (this page)", ["RAM at 0000-6FFF,", "EPROM at 8000-EFFF,", "jumpers that give", "each 4K block to",
                                     "a chip"], [(ADDR, "in"), (DATA, "both"), (CTRL, "in")], "this"),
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
        if kind == "this":          # this card: a heavy outline, not an area colour (teal is the RAM's)
            f.rect(x, top, w, bot - top, stroke=INK, fill="#ffffff", sw=4, rx=6)
        else:
            f.area(x, top, w, bot - top, kind)
        f.text(x + w / 2, top + 26, name, size=15 if kind == "this" else 14, anchor="middle", weight="bold")
        f.lines(x + 14, top + 56, words, size=13, gap=18)
        for j, (c, d) in enumerate(links):
            lx = x + 48 + j * 50
            y1, y2 = bot, lines[c]
            f.wire([(lx, y1), (lx, y2)] if d == "out" else [(lx, y2), (lx, y1)], c, 2.5,
                   arrow="both" if d == "both" else "end")
    f.text(30, 366, "The bus: one row of 30 pins along the bottom edge of every card; pin n of one card is wired to pin n "
           "of every other.", size=13, weight="bold")
    f.text(30, 385, "Address: A0-A7 (the high byte, then the low byte) and TPA. Control: -MRD, -MRW, -VMA, TPB, N0-N2. "
           "Data: D0-D7, both ways.", size=13)
    f.legend(30, 412, [("wire", ADDR, "address"), ("wire", DATA, "data"), ("wire", CTRL, "control: strobes, selects, flags")],
             size=12)
    f.text(540, 412, "arrow into a card: it listens; out of it: it drives. Crossing lines are not joined.", size=12,
           color=MUTED)
    f.save(os.path.join(OUT, "memory-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def memory_map():
    f = Figure(940, 760, "The 64K memory map of System-5, with the memory card's jumpers as set in the machine")
    f.title_block("The 64K address space, with the jumpers as set in the machine",
                  "Sixteen 4K blocks. A15 picks the bank; a jumper per block gives the block to the RAM, the EPROM or neither.")
    x, w, top, bot = 170, 230, 100, 700
    k = (bot - top) / 16.0

    def Y(a): return bot - a / 0x1000 * k

    for b in range(16):
        kind = BLOCKS[b]
        y0 = Y((b + 1) * 0x1000)
        block(f, x, y0, w, k, kind)
        if kind == "ram":
            label, sub = "RAM  IC1", "its bytes %X000-%XFFF" % (b, b)
        elif kind == "rom":
            label, sub = "EPROM  IC5", "its bytes %X000-%XFFF" % (b - 8, b - 8)
        elif b == 7:
            label, sub = "not this card", "the 6845 video card"
        else:
            label, sub = "not this card", "the CPU card's boot ROM"
        f.text(x + w / 2, y0 + k / 2 - 2, label, size=13, anchor="middle", weight="bold",
               color=AREA[kind][0] if kind else MUTED)
        f.text(x + w / 2, y0 + k / 2 + 13, sub, size=11, anchor="middle", color=INK if kind else MUTED)
    f.rect(x, top, w, bot - top, stroke=INK, sw=2, rx=0)
    f.path("M%g,%g L%g,%g" % (x - 12, Y(0x8000), x + w + 12, Y(0x8000)), INK, 3)
    for b in range(16):
        f.text(x - 14, Y(b * 0x1000) - k / 2 + 5, "%X000" % b, size=13, anchor="end", mono=True)
    f.text(x - 14, top - 12, "block starts at", size=11, anchor="end", color=MUTED)
    # the banks
    bx = x + w + 24
    for lo, hi, name in ((0x8000, 0x10000, "HIGH BANK"), (0x0000, 0x8000, "LOW BANK")):
        y0, y1 = Y(hi) + 4, Y(lo) - 4
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g" % (bx - 6, y0, bx, y0, bx, y1, bx - 6, y1), INK, 1.6)
        f.text(bx + 10, (y0 + y1) / 2 - 8, name, size=13, weight="bold")
        f.text(bx + 10, (y0 + y1) / 2 + 9, "A15 = %d" % (1 if lo else 0), size=12, mono=True, color=ADDR)
    # what the machine keeps there
    nx = bx + 140
    f.text(nx, top - 12, "In the machine", size=13, weight="bold")
    notes = [(0xF, ["HBIOS: the monitor and the BIOS", "(on the CPU card, not here)"], True),
             (0xB, ["Mike Riley's Elf/OS v5 installer", "(in IC5 since 2026-11-15)"], False),
             (0x7, ["7000-77FF the screen's characters,", "7800 the video controller"], True),
             (0x3, ["Elf/OS and its programs,", "and the monitor's stack"], False)]
    for b, rows, other in notes:
        yy = Y(b * 0x1000) - k / 2
        f.lines(nx, yy - 2, rows, size=12, color=MUTED if other else INK)
    for b, chip in ((0xF, "IC5"), (0x7, "IC1")):
        f.text(nx, Y(b * 0x1000) - k / 2 + 30, "%s's bytes 7000-7FFF: unused, no jumper here" % chip, size=11,
               color=MUTED, italic=True)
    f.legend(24, 742, [("ram", "RAM (IC1, 62256)"), ("rom", "EPROM (IC5, 27C256)"), ("off", "answered by another card")],
             size=13)
    f.text(916, 742, "grey notes: another card's", size=12, color=MUTED, anchor="end")
    f.save(os.path.join(OUT, "memory-map.svg"))


# ---------------------------------------------------------------------------------------------------------------
# The 1802's bus cycle, worst case, in clocks of T = 568 ns (1.76 MHz). The figures are those of tools/timing_review.py
# and s5emu.timing (the 1802 data sheet's figure 4 and the parts' data sheets):
#   the high byte valid on A0-A7 by 850 ns; TPA high from clock 1 to clock 2 (each edge 200-300 ns after its clock); the low byte changes from 2.5T + 175 ns, and is
#   valid by 2.5T + 350 ns; -MRD low by 1.5T + 300 ns, back high after clock 8; -MWR low from 5T to 7T (+300 ns);
#   TPB high from 6.5T to 7.5T (each edge 200-300 ns after its clock), the 1802 takes a byte it reads at 7.5T;
#   write data valid by 2T + 450 ns.
#   On the card: CD4050B 140 ns, CD4042B 220 / 300 ns, 74HCT151 43 ns, 74LS32 22 ns, 27C256-20 200 ns (-OE 75 ns).
T = 568.0
NS = lambda ns: ns / T                                  # nanoseconds to clocks
HI_BUS = NS(850)                                        # the high byte valid on the bus
LO_CHG, LO_BUS = 2.5 + NS(175), 2.5 + NS(350)           # the low byte: changes (2.5T + 175 ns), valid
TPA_UP, TPA_UP_LATE, TPA_DN, TPA_DN_LATE = 1 + NS(200), 1 + NS(300), 2 + NS(200), 2 + NS(300)   # TPA's edges
TPB_UP, TPB_UP_LATE, TPB_DN, TPB_DN_LATE = 6.5 + NS(200), 6.5 + NS(300), 7.5 + NS(200), 7.5 + NS(300)
LATCH_Q = max(NS(850 + 140 + 220), 1 + NS(300 + 300))   # IC6 / IC9 outputs valid: 2.13 clocks
VMA = NS(952)                                           # -VMA settled (the CPU card's decode): 1.68 clocks
CE = max(LATCH_Q + NS(43), VMA + NS(22)) + NS(22)       # a chip's -CE settled: 2.24 clocks (1275 ns)
MRD = 1.5 + NS(300)                                     # -MRD low at the latest
OE = MRD + NS(140)                                      # -OE (through IC8)
EPROM_D = max(LO_BUS + NS(140 + 200), CE + NS(200), OE + NS(75))   # IC5's byte valid: 3.71 clocks (2110 ns)
DRIVE = max(CE, OE)                                     # from here the chip drives D0-D7
MRD_UP = 8 + NS(300)                                    # -MRD back high (the start of the next cycle)
LO_CHIP = LO_BUS + NS(140)                              # the low byte at the chips


def grid(t, n, y_top, y_bot):
    """Clock lines 0..n with each number on its line: clock k begins at line k."""
    f = t.f
    for i in range(n + 1):
        f.path("M%g,%g L%g,%g" % (t.X(i), y_top, t.X(i), y_bot), RULE, 1, dash="4 4")
        f.text(t.X(i), y_top - 8, str(i), size=13, anchor="middle", color=MUTED, weight="bold")


def tag(f, x, y, s, color=INK, size=12, anchor="start", weight="normal", italic=False):
    """Text on a white ground, so a grid line does not run through it."""
    w = 0.56 * size * len(s) + 8
    x0 = x - 4 if anchor == "start" else (x - w + 4 if anchor == "end" else x - w / 2)
    f.rect(x0, y - size, w, size + 6, stroke="none", fill="#ffffff", rx=2)
    f.text(x, y, s, size=size, color=color, anchor=anchor, weight=weight, italic=italic)


def band_label(t, row, a, b, s, color):
    """A value written inside a band of a waveform row."""
    y, hi, lo = row
    t.f.text((t.X(a) + t.X(b)) / 2, (hi + lo) / 2 + 4, s, size=11, anchor="middle", color=color, weight="bold",
             mono=len(s) <= 2)


def key(f, x, y, shapes):
    """The key to only the waveform shapes a picture uses."""
    e = 6
    hexa = lambda x: "M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g Z" % (x, y, x + e, y - 9, x + 40 - e, y - 9, x + 40, y,
                                                                    x + 40 - e, y + 9, x + e, y + 9)
    for s in shapes:
        if s == "bus":
            f.path(hexa(x), INK, 1.8); f.text(x + 48, y + 5, "a value on the lines", size=12); x += 190
        elif s == "x":
            f.path(hexa(x), INK, 1.8, fill="#e5e7eb"); f.text(x + 48, y + 5, "changing: not valid yet", size=12); x += 215
        elif s == "z":
            f.path("M%g,%g L%g,%g" % (x, y, x + 40, y), MUTED, 1.6, dash="5 4")
            f.text(x + 48, y + 5, "nobody drives the lines", size=12); x += 215
        elif s == "hl":
            f.path("M%g,%g L%g,%g L%g,%g L%g,%g" % (x, y - 9, x + 14, y - 9, x + 14, y + 9, x + 40, y + 9), CTRL, 2)
            f.text(x + 48, y + 5, "high, then low", size=12); x += 170


def edge_window(t, row, a, b, rising):
    """A one-bit line's edge that comes somewhere between a and b: the window shaded, the earliest and the latest
    edge drawn, the line at its old level up to the latest and at its new level from the earliest."""
    f = t.f
    y, hi, lo = row
    xa, xb = t.X(a), t.X(b)
    f.rect(xa, hi - 4, xb - xa, lo - hi + 8, stroke="none", fill=CTRL, rx=0, opacity=0.15)
    old, new = (lo, hi) if rising else (hi, lo)
    f.path("M%g,%g L%g,%g" % (xa, old, xb, old), CTRL, 2.2, dash="3 3")
    f.path("M%g,%g L%g,%g" % (xa, new, xb, new), CTRL, 2.2, dash="3 3")
    for x in (xa, xb):
        f.path("M%g,%g L%g,%g" % (x, hi, x, lo), CTRL, 2.2)


def edge_key(f, x, y):
    f.rect(x + 8, y - 13, 24, 26, stroke="none", fill=CTRL, rx=0, opacity=0.15)
    f.path("M%g,%g L%g,%g L%g,%g" % (x, y + 9, x + 8, y + 9, x + 8, y - 9), CTRL, 2)
    f.path("M%g,%g L%g,%g L%g,%g" % (x + 8, y + 9, x + 32, y + 9, x + 32, y - 9), CTRL, 2)
    f.path("M%g,%g L%g,%g" % (x + 8, y - 9, x + 40, y - 9), CTRL, 2)
    f.text(x + 48, y + 5, "an edge, somewhere in the shaded window", size=12)


def address_latch():
    f = Figure(1060, 450, "The start of a bus cycle: the high byte of the address is caught by the latches during TPA")
    f.title_block("Sixteen address bits on eight wires",
                  "One bus cycle is 8 clocks (about 4.5 µs). The numbers count clocks: clock k starts at line k. Worst-case times.")
    t = Timing(f, 24, 124, 92, row_h=56, name_w=230)
    grid(t, 8, 108, 352)
    r = t.signal("A0-A7 (bus)", [(0, HI_BUS, "x"), (HI_BUS, LO_CHG, "bus"), (LO_CHG, LO_BUS, "x"), (LO_BUS, 8, "bus")], ADDR)
    band_label(t, r, HI_BUS, LO_CHG, "high byte", ADDR); band_label(t, r, LO_BUS, 8, "low byte", ADDR)
    r = t.signal("TPA", [(0, TPA_UP, 0), (TPA_UP_LATE, TPA_DN, 1), (TPA_DN_LATE, 8, 0)], CTRL)
    edge_window(t, r, TPA_UP, TPA_UP_LATE, True); edge_window(t, r, TPA_DN, TPA_DN_LATE, False)
    r = t.signal("A8-A15 (latches)", [(0, TPA_UP, "bus"), (TPA_UP, LATCH_Q, "x"), (LATCH_Q, 8, "bus")], ADDR)
    band_label(t, r, 0, 1, "old", ADDR); band_label(t, r, LATCH_Q, 8, "the high byte, held", ADDR)
    r = t.signal("A0-A7 to the chips", [(0, HI_BUS + NS(140), "x"), (HI_BUS + NS(140), LO_CHG + NS(140), "bus"),
                                        (LO_CHG + NS(140), LO_CHIP, "x"), (LO_CHIP, 8, "bus")], ADDR)
    band_label(t, r, HI_BUS + NS(140), LO_CHG + NS(140), "high", ADDR); band_label(t, r, LO_CHIP, 8, "low byte", ADDR)
    tag(f, t.X(TPA_DN_LATE) + 12, 124 + 56 + 28, "TPA falls: IC6 and IC9 hold A8-A15 to the next cycle's TPA", CTRL, 13,
        weight="bold")
    f.lines(24, 380, ["The chips see the high byte on A0-A7 too, for a moment; nothing is enabled until the decode has "
                      "settled, and the 1802 takes its byte long after the low byte is there.",
                      ("A8-A15 follow the bus while TPA is high (\"old\": the last cycle's high byte).", {"color": MUTED})],
            size=12, gap=18)
    key(f, 24, 428, ["bus", "x"])
    edge_key(f, 470, 428)
    f.save(os.path.join(OUT, "memory-address-latch.svg"))


def timing(write):
    if write:
        f = Figure(1060, 680, "A write cycle on the System-5 bus to the memory card's RAM")
        f.title_block("A write: the 1802 stores a byte at 2345 (IC1, the RAM)",
                      "8 clocks, about 4.5 µs; clock k starts at line k. Worst-case times. A name starting with - is active when low.")
        hi, lo, chip = "23", "45", "IC1 -CE (RAM LO)"
    else:
        f = Figure(1060, 680, "A read cycle on the System-5 bus from the memory card's EPROM")
        f.title_block("A read: the 1802 reads the byte at 9234 (IC5, the EPROM)",
                      "8 clocks, about 4.5 µs; clock k starts at line k. Worst-case times. A name starting with - is active when low.")
        hi, lo, chip = "92", "34", "IC5 -CE (EPROM HI)"
    t = Timing(f, 24, 120, 82, row_h=50, name_w=230)
    n = 9
    grid(t, n, 104, 520)
    r = t.signal("A0-A7 (bus)", [(0, HI_BUS, "x"), (HI_BUS, LO_CHG, "bus"), (LO_CHG, LO_BUS, "x"), (LO_BUS, 8, "bus"),
                                 (8, n, "x")], ADDR)
    band_label(t, r, HI_BUS, LO_CHG, hi, ADDR); band_label(t, r, LO_BUS, 8, lo, ADDR)
    r = t.signal("TPA", [(0, TPA_UP, 0), (TPA_UP_LATE, TPA_DN, 1), (TPA_DN_LATE, n, 0)], CTRL)
    edge_window(t, r, TPA_UP, TPA_UP_LATE, True); edge_window(t, r, TPA_DN, TPA_DN_LATE, False)
    r = t.signal("A8-A15 (latches)", [(0, TPA_UP, "bus"), (TPA_UP, LATCH_Q, "x"), (LATCH_Q, n, "bus")], ADDR)
    band_label(t, r, LATCH_Q, n, hi, ADDR)
    t.signal("-VMA", [(0, VMA, "x"), (VMA, n, 0)], CTRL)
    t.signal(chip, [(0, CE, "x"), (CE, n, 0)], CTRL)
    if write:
        t.signal("-MRD", [(0, n, 1)], CTRL)
        t.signal("-MRW (to -WE)", [(0, 5, 1), (5, 5 + NS(300), "x"), (5 + NS(300), 7, 0), (7, 7 + NS(300), "x"),
                                   (7 + NS(300), n, 1)], CTRL)
        r = t.signal("D0-D7", [(0, 2 + NS(200), "z"), (2 + NS(200), 2 + NS(450), "x"), (2 + NS(450), 8, "bus"),
                               (8, n, "x")], DATA)
        band_label(t, r, 2 + NS(450), 8, "the byte, driven by the 1802", DATA)
        m, y_m = 7 + NS(300 + 140), 470
        f.wire([(t.X(m), 534), (t.X(m), y_m)], CTRL, 2.5)
        f.lines(t.X(m) - 8, 550, ["the RAM takes the byte as -WE goes back high", "(-MRW through IC8, about clock 7.8)"],
                size=13, weight="bold", color=CTRL, anchor="end")
        notes = ["-MRD stays high, so no chip drives D0-D7: the 1802 does, from just after clock 2 to the end of the cycle.",
                 "-CE has settled by clock 2.2, long before -WE goes low at clock 5."]
        src = "The cycle in which an instruction such as STR (store D at the address in a register) writes its byte."
    else:
        t.signal("-MRD (to -OE)", [(0, 1.5, 1), (1.5, MRD, "x"), (MRD, 8, 0), (8, MRD_UP, "x"), (MRD_UP, n, 1)], CTRL)
        r = t.signal("D0-D7", [(0, DRIVE, "z"), (DRIVE, EPROM_D, "x"), (EPROM_D, MRD_UP, "bus"), (MRD_UP, MRD_UP + 0.3, "x"),
                               (MRD_UP + 0.3, n, "z")], DATA)
        band_label(t, r, EPROM_D, 7.5, "IC5's byte 1234", DATA)
        r = t.signal("TPB", [(0, TPB_UP, 0), (TPB_UP_LATE, TPB_DN, 1), (TPB_DN_LATE, n, 0)], CTRL)
        edge_window(t, r, TPB_UP, TPB_UP_LATE, True); edge_window(t, r, TPB_DN, TPB_DN_LATE, False)
        f.wire([(t.X(7.5), 534), (t.X(7.5), 470)], CTRL, 2.5)
        f.lines(t.X(7.5) - 8, 550, ["the 1802 takes the byte at clock 7.5;", "TPB falls 200-300 ns later"], size=13,
                weight="bold", color=CTRL, anchor="end")
        notes = ["IC5 starts to drive D0-D7 once -CE and -OE are both low (about clock 2.3); its byte is valid by clock 3.7",
                 "(2.1 µs), some 2.1 µs before the 1802 takes it. It lets go when -MRD rises after clock 8."]
        src = "The cycle in which an instruction such as LDN (load D from the address in a register) reads its byte."
    if not write:
        src += " TPB: the 1802's second timing pulse, near the end of every cycle."
    f.lines(24, 590, notes + [(src, {"color": MUTED})], size=12, gap=17)
    key(f, 24, 660, ["bus", "x", "z"])
    edge_key(f, 650, 660)
    f.save(os.path.join(OUT, "memory-%s-cycle.svg" % ("write" if write else "read")))


# ---------------------------------------------------------------------------------------------------------------
def address_walk():
    f = Figure(1120, 520, "Three addresses followed through the memory card's decoding")
    f.title_block("Following an address",
                  "A15 picks the bank. A14-A12 pick the 4K block, and the block's jumper picks the chip. The chip gets A0-A14.")
    ex = [(0x9234, "rom", False, ["A15 = 1: the high bank.", "A14-A12 = 001: block 9 (9000-9FFF). Its",
                                  "shunt joins ROM to GND: IC13's Y is 0."],
           "IC5 (EPROM) enabled: its byte 1234", "LED5 EPROM HI lights"),
          (0x7123, None, False, ["A15 = 0: the low bank.", "A14-A12 = 111: block 7 (7000-7FFF). No",
                                 "shunt: both low-bank muxes' Y stay 1."],
           "nothing on this card: the 6845 card answers", ""),
          (0x0000, None, True, ["Just after a reset: block 0 is given to", "the RAM, but the CPU card holds -VMA",
                                "high, so both bank selects stay high."], "nothing on this card: the boot ROM answers",
           "")]
    for r, (a, kind, vma_high, why, res, note) in enumerate(ex):
        y = 96 + r * 136
        f.text(24, y + 30, "%04X" % a, size=22, mono=True, weight="bold")
        for i in range(16):
            bit = (a >> (15 - i)) & 1
            x = 110 + i * 26 + (i // 4) * 6
            grp = "bank" if i == 0 else ("block" if i < 4 else "rest")
            fill = {"bank": LIGHTBLUE, "block": AREA["decode"][1], "rest": "#f3f4f6"}[grp]
            stroke = {"bank": ADDR, "block": AREA["decode"][0], "rest": "#9ca3af"}[grp]
            f.rect(x, y + 8, 24, 30, stroke=stroke, fill=fill, rx=3, sw=1.8)
            f.text(x + 12, y + 29, str(bit), size=15, anchor="middle", mono=True, weight="bold")
            if r == 0:
                f.text(x + 12, y + 1, str(15 - i), size=11, anchor="middle")
        if vma_high:
            f.text(110, y + 60, "-VMA = 1 (high)", size=13, mono=True, weight="bold", color=CTRL)
        if r == 0:                  # what the chip itself sees: A0-A14
            x1, x2 = 110 + 1 * 26, 110 + 15 * 26 + 3 * 6 + 24     # bit 14's left edge to bit 0's right edge
            f.path("M%g,%g L%g,%g L%g,%g L%g,%g" % (x1, y + 44, x1, y + 50, x2, y + 50, x2, y + 44), INK, 1.4)
            f.text((x1 + x2) / 2, y + 66, "IC5 sees A14-A0: 001 0010 0011 0100 = its byte 1234", size=12,
                   anchor="middle", mono=True)
        f.wire([(556, y + 23), (596, y + 23)], INK, 2)
        f.lines(606, y + 18, why, size=13, gap=18)
        if kind:
            f.area(606, y + 74, 330, 30, kind, rx=6)
            f.text(616, y + 94, "→ " + res, size=14, weight="bold", color=AREA[kind][0])
        else:
            f.rect(606, y + 74, 330, 30, stroke=MUTED, fill="#ffffff", rx=6, dash="5 4")
            f.text(616, y + 94, "→ " + res, size=14, weight="bold", color=MUTED)
        if note:
            f.text(946, y + 94, note, size=12, color=MUTED)
    f.text(110, 78, "bit", size=11, anchor="end", color=MUTED)
    for i, (fill, stroke, t) in enumerate([(LIGHTBLUE, ADDR, "A15: which bank"),
                                           (AREA["decode"][1], AREA["decode"][0], "A14-A12: which 4K block in the bank"),
                                           ("#f3f4f6", "#9ca3af", "the rest: the byte inside the block")]):
        x = 110 + [0, 180, 510][i]
        f.rect(x, 495, 22, 16, stroke=stroke, fill=fill, rx=3)
        f.text(x + 28, 508, t, size=12)
    f.save(os.path.join(OUT, "memory-address-walk.svg"))


# ---------------------------------------------------------------------------------------------------------------
def jumpers():
    f = Figure(1000, 720, "The memory card's two jumper fields as set in the machine, drawn with the card standing")
    f.title_block("The jumpers as set in the machine",
                  "Drawn as they sit with the card standing in the bus (connector down). Three pins per block: ROM, GND, RAM.")
    PIN = "#9ca3af"
    pitch, top = 46, 172

    def field(x0, name, blocks, sv_rom, sv_ram, mux_rom, mux_ram):
        cx = {"rom": x0, "gnd": x0 + 50, "ram": x0 + 100}
        f.rect(x0 - 30, top - 30, 160, 8 * pitch + 14, stroke=INK, fill="#f6f8fa", rx=6)
        f.text(x0 + 50, top - 76, name, size=17, anchor="middle", weight="bold")
        f.text(cx["rom"], top - 42, "ROM", size=13, anchor="middle", weight="bold", color=AREA["rom"][0])
        f.text(cx["gnd"], top - 42, "GND", size=13, anchor="middle", weight="bold")
        f.text(cx["ram"], top - 42, "RAM", size=13, anchor="middle", weight="bold", color=AREA["ram"][0])
        for i, b in enumerate(blocks):                  # the top block first: 8000 / 0000 is at the top
            y = top + i * pitch
            for c in cx.values():
                f.rect(c - 7, y - 7, 14, 14, stroke=INK, fill=PIN, rx=2, sw=1)
            kind = BLOCKS[b]
            if kind:
                a, z = (cx["rom"], cx["gnd"]) if kind == "rom" else (cx["gnd"], cx["ram"])
                f.rect(a - 14, y - 12, z - a + 28, 24, stroke="#111", fill="#222", rx=6, sw=1)
                f.text((a + z) / 2, y + 4, "shunt", size=10, anchor="middle", color="#fff")
            f.text(x0 - 40, y + 5, "%X000" % b, size=14, anchor="end", mono=True, weight="bold",
                   color=AREA[kind][0] if kind else MUTED)
            res = {"rom": "EPROM", "ram": "RAM", None: "neither: free"}[kind]
            f.text(x0 + 142, y + 5, res, size=13, weight="bold", color=AREA[kind][0] if kind else MUTED)
        yb = top + 8 * pitch + 18
        f.lines(x0 - 30, yb, ["ROM pins: %s, into %s" % (sv_rom, mux_rom), "GND pins: %s's even pins" % sv_ram,
                              "RAM pins: %s's odd pins, into %s" % (sv_ram, mux_ram)], size=12, gap=17)

    field(170, "HI 32K  (8000-FFFF)", [0x8 + i for i in range(8)], "SV4", "SV1", "IC13 (EPROM HI's mux)", "IC4 (RAM HI's mux)")
    field(600, "LO 32K  (0000-7FFF)", list(range(8)), "SV3", "SV2", "IC15 (EPROM LO's mux)", "IC2 (RAM LO's mux)")
    f.lines(24, 664, ["Each ROM and RAM pin is pulled up to +5 V by a 4.7 kΩ resistor (RN1-RN4). A shunt pulls one of them to ground, "
                      "and that 0 gives the block to the chip.",
                      ("The field on the left is HI 32K, as in the photo; the board's own labels were printed to be read "
                       "with the card lying flat.", {"color": MUTED})], size=12, gap=18)
    f.save(os.path.join(OUT, "memory-jumpers.svg"))


# ---------------------------------------------------------------------------------------------------------------
def stub(f, x, y, label, color, side="left", length=34, arrow="end", size=12):
    """A short wire into a box with the signal's name on it (instead of a long wire across the drawing)."""
    if side == "left":
        f.wire([(x - length, y), (x, y)], color, 2, arrow)
        f.text(x - length - 4, y + 4, label, size=size, anchor="end", color=color)
    else:
        f.wire([(x, y), (x + length, y)], color, 2, arrow)
        f.text(x + length + 4, y + 4, label, size=size, color=color)


def block_diagram():
    f = Figure(1260, 830, "Block diagram of the memory card Rev E: address path, block decode, chip enables, data")
    f.title_block("The memory card Rev E: block diagram",
                  "Signals flow left to right from the bus connector. Chip types as the drawing calls for them.")
    f.rect(24, 96, 52, 660, stroke=MUTED, fill="#f3f4f6", rx=4)
    f.text(56, 426, "U$1: the bus connector, 30 pins", size=14, anchor="middle", weight="bold", rotate=-90)

    # ---- address in: buffers and latches ----
    f.chip(140, 120, 130, 74, "addr", "IC7, IC8", "CD4050B x2", "buffers")
    f.wire([(76, 140), (140, 140)], ADDR, 4)
    f.text(82, 132, "A0-A7", size=12, color=ADDR, weight="bold")
    f.wire([(76, 166), (140, 166)], CTRL, 2.5)
    f.text(82, 160, "-MRD", size=11, color=CTRL, weight="bold")
    f.wire([(76, 184), (140, 184)], CTRL, 2.5)
    f.text(82, 198, "-MRW", size=11, color=CTRL, weight="bold")
    f.chip(330, 200, 140, 74, "addr", "IC6, IC9", "CD4042B x2", "latches")
    f.wire([(76, 250), (330, 250)], CTRL, 2.5)
    f.text(82, 242, "TPA: the latches' clock (no buffer)", size=12, color=CTRL, weight="bold")
    f.wire([(270, 140), (300, 140), (300, 216), (330, 216)], ADDR, 3)
    f.dot(300, 140, ADDR)
    f.wire([(300, 140), (300, 108), (1140, 108)], ADDR, 4, arrow=None)
    f.text(520, 102, "A0-A7, buffered: the high byte, then the low byte, to every socket", size=12, color=ADDR, weight="bold")
    f.wire([(470, 222), (500, 222), (500, 88), (1140, 88)], ADDR, 4, arrow=None)
    f.text(520, 82, "A8-A14: from the latches, to every memory socket", size=12, color=ADDR, weight="bold")
    f.wire([(500, 222), (560, 222)], ADDR, 3)
    f.dot(500, 222, ADDR)
    f.text(506, 240, "A12-A14", size=11, color=ADDR, weight="bold")
    f.wire([(470, 262), (486, 262), (486, 460), (560, 460)], ADDR, 2.5)
    f.text(480, 456, "A15, inverted A15", size=11, anchor="end", color=ADDR, weight="bold")

    # ---- block decode ----
    f.area(560, 150, 230, 250, "decode")
    f.text(675, 172, "Block decode", size=14, anchor="middle", weight="bold")
    for i, (ref, chip) in enumerate((("IC13", "EPROM HI"), ("IC4", "RAM HI"), ("IC15", "EPROM LO"), ("IC2", "RAM LO"))):
        y = 186 + i * 52
        f.rect(574, y, 120, 42, stroke=AREA["decode"][0], fill=PAPER, rx=4)
        f.text(634, y + 18, ref + "  74HCT151", size=12, anchor="middle", weight="bold")
        f.text(634, y + 34, "the mux for " + chip, size=11, anchor="middle", color=MUTED)
    f.rect(706, 186, 72, 198, stroke=AREA["decode"][0], fill=PAPER, rx=4)
    f.lines(742, 208, [("SV1-SV4", {"weight": "bold"}), "jumpers:", "one per", "block and", "chip", "",
                       ("RN1-RN4", {"weight": "bold"}), "4.7 kΩ", "pull-ups"], size=11, anchor="middle",
            color=INK, gap=15)

    # ---- bank selects ----
    f.chip(560, 430, 230, 76, "enable", "IC14 A, B  74LS32", None, "-VMA OR A15, -VMA OR inverted A15", size=13)
    f.wire([(76, 492), (560, 492)], CTRL, 2.5)
    f.text(82, 484, "-VMA (no buffer)", size=12, color=CTRL, weight="bold")

    # ---- the chip enables ----
    f.area(830, 150, 100, 356, "enable")
    f.lines(880, 176, [("IC14 C, D", {"weight": "bold"}), ("IC12 A, B", {"weight": "bold"}), "74LS32"], size=13,
            anchor="middle", gap=18)
    f.lines(880, 250, ["one OR gate", "per chip:", "its mux's Y", "with its", "bank select.", "", "-CE is low", "only when",
                       "both are low"], size=11, anchor="middle", color=MUTED, gap=15)
    f.wire([(790, 270), (830, 270)], CTRL, 4)
    f.text(796, 262, "4 x Y", size=11, color=CTRL, weight="bold")
    f.wire([(790, 468), (830, 468)], CTRL, 3)
    f.text(793, 446, "2 bank", size=10, color=CTRL, weight="bold")
    f.text(793, 460, "selects", size=10, color=CTRL, weight="bold")

    # ---- the chips ----
    chips = [("IC5", "27C256 EPROM", "high bank, fitted", "rom", 190, "-CE EPROM HI"),
             ("IC11", "62256 RAM", "high bank, empty", "ram", 290, "-CE RAM HI"),
             ("IC3", "27C256 EPROM", "low bank, empty", "rom", 390, "-CE EPROM LO"),
             ("IC1", "62256 RAM", "low bank, fitted", "ram", 490, "-CE RAM LO")]
    cx0, cw, ch = 1010, 140, 80
    for ref, part, role, kind, y, ce in chips:
        f.area(cx0, y - ch / 2, cw, ch, kind, dash="6 4" if "empty" in role else None)
        f.text(cx0 + cw / 2, y - 12, ref, size=14, anchor="middle", weight="bold")
        f.text(cx0 + cw / 2, y + 6, part, size=12, anchor="middle", color=AREA[kind][0])
        f.text(cx0 + cw / 2, y + 24, role, size=11, anchor="middle", color=MUTED, italic=True)
        f.wire([(930, y), (cx0, y)], CTRL, 2.5)
        f.text(936, y - 6, "-CE", size=11, color=CTRL, weight="bold")
        f.wire([(990, y + 26), (cx0, y + 26)], CTRL, 2)            # the strobe: -OE (and -WE on a RAM)
        f.wire([(1180, y - 18), (cx0 + cw, y - 18)], ADDR, 2.5)
        f.wire([(1214, y + 18), (cx0 + cw, y + 18)], DATA, 2.5, arrow="both")
    f.wire([(1140, 88), (1180, 88), (1180, 472)], ADDR, 4, arrow=None)
    f.wire([(1140, 108), (1180, 108)], ADDR, 4, arrow=None)
    f.dot(1180, 108, ADDR, 5)
    f.text(1186, 140, "A0-A14", size=11, color=ADDR, weight="bold")
    f.text(830, 528, "each -CE also lights its", size=11, color=CTRL)
    f.text(830, 542, "chip's LED (LED2-LED5)", size=11, color=CTRL)

    # ---- the strobes ----
    f.wire([(270, 182), (286, 182), (286, 640), (990, 640), (990, 216)], CTRL, 2.5, arrow=None)
    for y in (216, 316, 416, 516):
        if y > 216: f.dot(990, y, CTRL)
    f.text(300, 632, "the strobes: -MRD to every chip's -OE; -MRW to the two RAMs' -WE (both through IC8)", size=12,
           color=CTRL, weight="bold")
    f.text(300, 660, "The EPROMs' VPP pin is tied to +5 V: they are written in a programmer, off the card.", size=11,
           color=MUTED)

    # ---- the data path ----
    f.wire([(1214, 508), (1214, 700), (76, 700)], DATA, 4, arrow="end")   # both ways: an arrow at each end
    f.wire([(1214, 220), (1214, 172)], DATA, 4, arrow="end")
    f.wire([(1214, 172), (1214, 508)], DATA, 4, arrow=None)
    f.text(82, 692, "D0-D7, both ways: straight from the bus to the data pins of all four sockets, with no buffer", size=12,
           color=DATA, weight="bold")
    f.text(82, 722, "A chip drives D0-D7 only while its -CE and -OE are both low; with the jumpers as set, at most one of this card's -CE is low at a time.",
           size=11, color=MUTED)

    f.legend(24, 794, [("wire", ADDR, "address"), ("wire", DATA, "data"), ("wire", CTRL, "control and enables"),
                       ("addr", "address in"), ("decode", "block decode"), ("enable", "bank selects and chip enables"),
                       ("ram", "RAM"), ("rom", "EPROM")], size=12)
    f.text(1236, 812, "a dot joins two lines; lines that only cross are not joined. Dashed: socket empty.", size=11,
           color=MUTED, anchor="end")
    f.save(os.path.join(OUT, "memory-block-diagram.svg"))


# ---------------------------------------------------------------------------------------------------------------
def or_gate(f, x, y, w=76, h=60, kind="enable"):
    """An OR gate's shape; returns its two inputs and its output."""
    line, fill = AREA[kind]
    f.path("M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (
        x, y, x + w * 0.28, y + h / 2, x, y + h, x + w * 0.62, y + h, x + w, y + h / 2, x + w * 0.62, y, x, y),
        line, 2, fill=fill)
    return (x + 10, y + h * 0.28), (x + 10, y + h * 0.72), (x + w, y + h / 2)


def level(f, x, y, v, color=INK):
    """A 0 or 1 in a small round tag on a wire."""
    f.circle(x, y, 10, stroke=color, fill="#ffffff", sw=1.5)
    f.text(x, y + 5, str(v), size=13, anchor="middle", mono=True, weight="bold", color=color)


def enable_chain():
    """IC5's enable, gate by gate, for the address 9234 (the netlist of Rev E: SV4 -> IC13 -> IC12B <- IC14B)."""
    f = Figure(1160, 600, "How the memory card enables IC5 for the address 9234, gate by gate")
    f.title_block("One chip's enable, gate by gate: IC5 at 9234",
                  "Every signal here is active low: 0 means yes. A 74LS32 OR gate gives 0 only when both its inputs are 0.")
    # the jumper field and the pull-ups
    f.area(24, 104, 236, 330, "decode")
    f.text(142, 128, "HI 32K field, ROM pins", size=13, anchor="middle", weight="bold")
    f.lines(40, 150, ["SV4: one pin per block,", "each pulled up to +5 V", "by RN4 (4.7 kΩ)."], size=12, gap=16)
    ix, iy0, ip = 420, 214, 26         # IC13's D inputs
    for i in range(8):
        b, y = 8 + i, iy0 + i * ip
        shunt = BLOCKS[b] == "rom"
        f.text(40, y + 4, "%X000" % b, size=12, mono=True, weight="bold", color=AREA["rom"][0] if shunt else MUTED)
        f.text(92, y + 4, "shunt to GND" if shunt else "open: pulled up", size=11, color=INK if shunt else MUTED)
        f.wire([(212, y), (ix, y)], CTRL if i == 1 else RULE, 2.5 if i == 1 else 1.5)
        f.text(ix - 6, y - 4, "D%d" % i, size=10, anchor="end", color=MUTED)
        level(f, 236, y, 0 if shunt else 1, CTRL if i == 1 else MUTED)
    # IC13, the mux
    f.chip(ix, 186, 120, 226, "decode", "IC13", "74HCT151", "EPROM HI's mux")
    f.text(ix + 60, 400, "Y = the D picked", size=11, anchor="middle", color=MUTED)
    for j, (nm, v) in enumerate((("A12", 1), ("A13", 0), ("A14", 0))):
        x = ix + 24 + j * 36
        f.wire([(x, 470), (x, 412)], ADDR, 2)
        f.text(x, 488, nm, size=11, anchor="middle", color=ADDR, weight="bold")
        level(f, x, 446, v, ADDR)
    f.text(ix + 60, 512, "A14-A12 = 001: block 9 picks D1", size=12, anchor="middle", color=ADDR)
    # IC14B, the high-bank select
    a1, a2, out = or_gate(f, 780, 470)
    f.wire([(650, a1[1]), a1], CTRL, 2.5); f.text(646, a1[1] + 4, "-VMA", size=12, anchor="end", color=CTRL, weight="bold")
    level(f, 710, a1[1], 0, CTRL)
    f.wire([(650, a2[1]), a2], ADDR, 2.5)
    f.text(646, a2[1] + 4, "inverted A15", size=12, anchor="end", color=ADDR, weight="bold")
    level(f, 710, a2[1], 0, ADDR)
    f.text(812, 556, "IC14B 74LS32", size=12, anchor="middle", weight="bold")
    f.text(812, 572, "the high-bank select", size=11, anchor="middle", color=MUTED)
    f.text(24, 584, "-VMA comes from the CPU card (0 in a memory cycle); inverted A15 from the latch IC9's -Q3 (0 when A15 = 1).",
           size=12, color=MUTED)
    # IC12B, the chip enable
    b1, b2, o2 = or_gate(f, 900, 240)
    f.wire([(ix + 120, 266), (880, 266), (880, b1[1]), b1], CTRL, 2.5)
    level(f, 620, 266, 0, CTRL)
    f.text(572, 258, "Y", size=12, color=CTRL, weight="bold")
    f.wire([out, (880, out[1]), (880, 330), (870, 330), (870, b2[1]), b2], CTRL, 2.5)
    level(f, 880, 420, 0, CTRL)
    f.text(932, 330, "IC12B 74LS32", size=12, anchor="middle", weight="bold")
    # IC5 and its LED
    f.wire([o2, (1030, o2[1])], CTRL, 3)
    f.dot(1000, o2[1], CTRL, 5)
    f.text(990, o2[1] + 24, "-CE", size=12, anchor="middle", color=CTRL, weight="bold")
    f.area(1030, o2[1] - 44, 116, 88, "rom")
    f.text(1088, o2[1] - 16, "IC5", size=15, anchor="middle", weight="bold")
    f.text(1088, o2[1] + 4, "27C256, pin 20", size=12, anchor="middle")
    f.text(1088, o2[1] + 24, "enabled", size=12, anchor="middle", weight="bold", color=AREA["rom"][0])
    f.wire([(1000, o2[1]), (1000, 214)], CTRL, 2, arrow=None)
    f.area(976, 168, 48, 46, "led"); f.text(1000, 196, "R5", size=12, anchor="middle", weight="bold")
    f.text(1032, 196, "470 Ω", size=11)
    f.wire([(1000, 168), (1000, 150)], INK, 2, arrow=None)
    f.circle(1000, 134, 16, stroke=AREA["led"][0], fill=AREA["led"][1], sw=2)
    f.text(1000, 139, "LED5", size=9, anchor="middle", weight="bold")
    f.wire([(1000, 118), (1000, 100)], INK, 2, arrow=None)
    f.text(1014, 104, "+5 V", size=12, weight="bold")
    f.lines(1032, 132, ["lit while -CE", "is 0: \"EPROM HI\""], size=11, color=MUTED, gap=14)
    f.save(os.path.join(OUT, "memory-enable-chain.svg"))


# ---------------------------------------------------------------------------------------------------------------
GROUPS = {
    "addr": ["IC7", "IC8", "IC6", "IC9"],
    "decode": ["IC2", "IC4", "IC13", "IC15", "RN1", "RN2", "RN3", "RN4", "SV1", "SV2", "SV3", "SV4"],
    "enable": ["IC14", "IC12"],
    "ram": ["IC1", "IC11"],
    "rom": ["IC5", "IC3"],
    "led": ["LED1", "LED2", "LED3", "LED4", "LED5", "R1", "R2", "R3", "R4", "R5"],
    "power": ["U$1"] + ["C%d" % i for i in range(1, 17)],
}
TAG = {"IC1": "IC1\nRAM LO", "IC11": "IC11\nRAM HI\n(empty)", "IC5": "IC5\nEPROM HI", "IC3": "IC3\nEPROM LO\n(empty)",
       "U$1": "U$1 bus"}
# no tag over the jumper fields, the resistor networks or the small parts: the page's table names them
NO_TAG = {"R1", "R2", "R3", "R4", "R5", "SV1", "SV2", "SV3", "SV4", "RN1", "RN2", "RN3", "RN4", "C8"} | \
         {"C%d" % i for i in range(1, 17)}
EMPTY = {"IC3", "IC11"}                         # sockets with no chip in the machine: a dashed outline
KEY = [("addr", "address in: buffers and latches"), ("decode", "block decode: muxes, jumpers, pull-ups"),
       ("enable", "bank selects and chip enables"), ("ram", "RAM"), ("rom", "EPROM"), ("led", "LEDs"),
       ("power", "bus connector and capacitors")]


def pad_boxes():
    """Each footprint's pads as board coordinates (mm): {ref: (xmin, ymin, xmax, ymax)}."""
    s = open(PCB, encoding="utf-8").read()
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


def board_frame(im):
    """The board's edges in the render, in pixels: the dark green against the black background."""
    px = im.convert("RGB").load()
    w, h = im.size
    green = lambda c: c[1] > 40 and c[1] > c[0] + 10 and c[1] > c[2]
    row, col = h // 2, w // 2
    xs = [x for x in range(w) if green(px[x, row])]
    ys = [y for y in range(h) if green(px[col, y])]
    return xs[0], xs[-1], ys[0], ys[-1]


def tinted_render():
    """The Rev E render, turned to stand as the card stands in the bus, every area outlined and tinted, parts tagged."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(RENDER).convert("RGBA")
    s = open(PCB, encoding="utf-8").read()
    xs, ys = [], []
    for g in re.findall(r'\(gr_(?:line|rect)[^\n]*(?:\n[^\n]*){0,8}?Edge\.Cuts', s):
        for a, b in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)', g):
            xs.append(float(a)); ys.append(float(b))
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    l, r_, t, b = board_frame(im)
    sx, sy = (r_ - l) / (bx1 - bx0), (b - t) / (by1 - by0)
    P = lambda x, y: (l + (x - bx0) * sx, t + (y - by0) * sy)
    boxes = pad_boxes()
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    tags = []
    for kind, refs in GROUPS.items():
        line = RENDER_LINE[kind]
        for ref in refs:
            if ref not in boxes:        # Rev E has no C3
                continue
            x0, y0, x1, y1 = boxes[ref]
            (ax, ay), (cx, cy) = P(x0 - 1.0, y0 - 1.0), P(x1 + 1.0, y1 + 1.0)
            box = [min(ax, cx), min(ay, cy), max(ax, cx), max(ay, cy)]
            if ref in EMPTY:
                d.rectangle(box, fill=hexrgb(line) + (40,))
                dashed(d, box, hexrgb(line) + (255,))
            else:
                d.rounded_rectangle(box, 6, fill=hexrgb(line) + (70,), outline=hexrgb(line) + (255,), width=4)
            if ref not in NO_TAG:
                tags.append((ref, (x0 + x1) / 2, (y0 + y1) / 2, line))
    im = Image.alpha_composite(im, over)
    # stand the card up: the bus connector (the render's left edge) to the bottom
    im = im.rotate(90, expand=True)
    W0, H0 = Image.open(RENDER).size
    rot = lambda p: (p[1], W0 - p[0])
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    for ref, x, y, line in tags:
        px, py = rot(P(x, y))
        rows = TAG.get(ref, ref).split("\n")
        tw = max(d.textlength(r, font=font) for r in rows)
        hh = 28 * len(rows)
        d.rounded_rectangle([px - tw / 2 - 7, py - hh / 2 - 3, px + tw / 2 + 7, py + hh / 2 + 3], 6,
                            fill=(255, 255, 255, 235), outline=hexrgb(line) + (255,), width=3)
        for i, r in enumerate(rows):
            rw = d.textlength(r, font=font)
            d.text((px - rw / 2, py - hh / 2 + i * 28), r, fill=(31, 35, 40, 255), font=font)
    # crop to the board with a margin
    (ax, ay), (cx, cy) = rot(P(bx0, by0)), rot(P(bx1, by1))
    m = 60
    im = im.crop((int(min(ax, cx)) - m, int(min(ay, cy)) - m, int(max(ax, cx)) + m, int(max(ay, cy)) + m))
    # the key, on white under the picture: one column (the standing card is narrow)
    items = KEY + [("empty", "dashed: a socket empty in the machine")]
    note = ["Capacitors: places for fourteen 0.1 µF and C8 (10 µF). On the card in", "the machine only C5, C6, C9, C12, C13, "
            "C16 and C8 are fitted; the render", "shows every place filled."]
    kh = 36 * len(items) + 26 * len(note) + 50
    out = Image.new("RGB", (im.size[0], im.size[1] + kh), (255, 255, 255))
    out.paste(im.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(out)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 19)
    y0 = im.size[1] + 20
    for i, (kind, text) in enumerate(items):
        x, y = 40, y0 + i * 36
        if kind == "empty":
            dashed(d, [x, y, x + 40, y + 24], (120, 120, 120), dash=8, gap=5, width=3)
        else:
            d.rounded_rectangle([x, y, x + 40, y + 24], 5, fill=hexrgb(RENDER_LINE[kind]), outline=(60, 60, 60), width=1)
        d.text((x + 54, y), text, fill=(31, 35, 40), font=font)
    for j, row in enumerate(note):
        d.text((40, y0 + len(items) * 36 + 8 + j * 26), row, fill=(87, 96, 106), font=small)
    out.save(os.path.join(OUT, "memory-rev-e-areas.png"))


def dashed(d, box, color, dash=14, gap=9, width=4):
    """A dashed rectangle (PIL draws no dashes)."""
    x0, y0, x1, y1 = box
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        n = max(1, int(math.hypot(bx - ax, by - ay) // (dash + gap)))
        for k in range(n + 1):
            t0 = k * (dash + gap) / math.hypot(bx - ax, by - ay)
            t1 = min(1.0, t0 + dash / math.hypot(bx - ax, by - ay))
            if t0 >= 1: break
            d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)],
                   fill=color, width=width)


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    memory_map()
    address_latch()
    address_walk()
    jumpers()
    block_diagram()
    enable_chain()
    timing(False)
    timing(True)
    tinted_render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
