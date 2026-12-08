# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/video-6845-card-intro.md: the 6845 video card Rev B, the card in the machine, drawn for
a builder or a hobbyist who has never seen System-5.

    python3 tools/figures/video_figures.py    writes docs/manual/images/video-*.svg and the tinted render

The style is cardfig.py's, shared with YACC1-D and P32W, with the memory and CPU pages' helpers. Every fact drawn here
is from the Rev B board and netlist (hardware/video-6845/kicad/rev-b: video-6845-rev-b.kicad_pcb,
reports/netlist.net, each pin's function), docs/manual/video-6845-card.md (HBIOS's register table), and the character
ROM image burned in IC12 (firmware/char-rom-fonts/goodfont).
"""
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, name_areas, AREA, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                   # noqa: E402

# the card's areas: the RAM teal and the address latch violet as on the memory card's page, the clock lime as on the
# CPU card's, the decode orange as the memory card's block decode
name_areas(latch="violet", decode="orange", vram="teal", crtc="pink", clock="lime", chars="yellow", video="brown",
           base="grey")

REPO = A.REPO
OUT = A.OUT
REV_B = os.path.join(REPO, "hardware", "video-6845", "kicad", "rev-b")
PCB = os.path.join(REV_B, "video-6845-rev-b.kicad_pcb")
RENDER = os.path.join(REV_B, "video-6845-rev-b-populated-render-top.png")
FONT = os.path.join(REPO, "firmware", "char-rom-fonts", "goodfont")


def pin(f, x, y, s, color, anchor="start", size=12):
    f.text(x, y, s, size=size, color=color, anchor=anchor, mono=True)


# ---------------------------------------------------------------------------------------------------------------
def decode():
    f = Figure(1100, 560, "The 6845 card's bus decode: the high-address latch, the block comparator and the two selects")
    f.title_block("Answering in block 7, and splitting it in two",
                  "The card answers only when A15-A12 match the jumpers and -VMA is low; A11 then picks the RAM or the 6845.")
    # the bus on the left
    f.rect(20, 100, 120, 380, stroke=INK, fill="#fafafa", rx=4)
    f.text(80, 92, "the bus", size=14, anchor="middle", weight="bold")
    # IC2: the latch
    f.chip(220, 110, 160, 110, "latch", "IC2", "74LS373", "latch: holds the high byte")
    f.wire([(140, 140), (220, 140)], ADDR, 3); pin(f, 146, 134, "A0-A7", ADDR)
    f.wire([(140, 196), (220, 196)], CTRL, 2.5); pin(f, 146, 190, "TPA", CTRL)
    f.lines(146, 240, ["copies A0-A7 while TPA is high,", "holds them once it falls"], size=11, gap=15, color=MUTED)
    # A8-A10 go on to the RAM
    f.wire([(360, 220), (360, 296)], ADDR, 2.5)
    f.lines(236, 316, ["A8-A10 on to the video RAM;", "A0-A7 reach it from the bus"], size=11, gap=15, color=ADDR)
    # IC4: the comparator
    f.chip(480, 110, 190, 150, "decode", "IC4", "74LS85", "A = B ?")
    f.wire([(380, 190), (480, 190)], ADDR, 3); pin(f, 388, 184, "A15-A12", ADDR)
    # SV1 with RN1, above
    x0, y0 = 486, 300
    for j, (bit, shunt) in enumerate((("A15", True), ("A14", False), ("A13", False), ("A12", False))):
        x = x0 + j * 46
        f.rect(x, y0, 34, 52, stroke=INK, fill="#f3f4f6", rx=3)
        f.circle(x + 17, y0 + 13, 5, stroke="#b45309", fill="#facc15", sw=1.8)
        f.circle(x + 17, y0 + 39, 5, stroke="#b45309", fill="#facc15", sw=1.8)
        if shunt:
            f.rect(x + 7, y0 + 3, 20, 46, stroke=INK, fill="#1f2937", rx=4)
        f.text(x + 17, y0 + 70, bit, size=11, anchor="middle", mono=True)
        f.text(x + 17, y0 + 88, "0" if shunt else "1", size=15, anchor="middle", weight="bold")
    f.text(575, y0 + 112, "SV1: RN1 pulls each to 1, a shunt makes it 0", size=12, anchor="middle", weight="bold")
    f.text(575, y0 + 130, "0111 = block 7 (one shunt, on pins 1-2)", size=12, anchor="middle")
    f.wire([(575, y0), (575, 260)], INK, 2)
    # -VMA through IC6F into the cascade input
    f.wire([(140, 420), (300, 420)], CTRL, 2.5); pin(f, 146, 414, "-VMA", CTRL)
    f.chip(300, 395, 100, 50, "decode", "IC6F", None, "NOT")
    f.wire([(400, 420), (440, 420), (440, 236), (480, 236)], CTRL, 2.5)
    f.text(446, 254, "A=B in", size=11, color=CTRL)
    # the equal output, and A11
    f.wire([(670, 185), (760, 185)], CTRL, 2.5)
    f.text(676, 178, "\"block 7\"", size=12, color=CTRL, weight="bold")
    f.wire([(380, 135), (420, 135), (420, 90), (745, 90), (745, 140), (790, 140)], ADDR, 2.5)
    pin(f, 388, 129, "A11", ADDR)
    f.chip(790, 115, 120, 60, "decode", "IC5A", None, "NAND")
    f.chip(790, 215, 120, 60, "decode", "IC5B", None, "NAND")
    f.wire([(760, 185), (760, 160), (790, 160)], CTRL, 2.5, arrow=None)
    f.wire([(760, 185), (760, 240), (790, 240)], CTRL, 2.5, arrow=None)
    f.dot(760, 185, CTRL)
    f.wire([(745, 140), (745, 300)], ADDR, 2); f.dot(745, 140, ADDR)
    f.chip(712, 300, 66, 48, "decode", "IC6E", None, "NOT")
    f.wire([(778, 324), (782, 324), (782, 262), (790, 262)], ADDR, 2)
    f.text(788, 300, "NOT A11", size=11, color=ADDR)
    f.wire([(910, 145), (960, 145)], CTRL, 2.5); f.text(966, 140, "-CS: the 6845", size=13, weight="bold")
    f.text(966, 158, "7800-7FFF (A11 = 1)", size=12, color=MUTED)
    f.wire([(910, 245), (960, 245)], CTRL, 2.5); f.text(966, 240, "-CE: the video RAM", size=13, weight="bold")
    f.text(966, 258, "7000-77FF (A11 = 0)", size=12, color=MUTED)
    f.lines(660, 470, ["A NAND's output is low only when both inputs are high:",
                       "each select is active low. The comparator's 'equal'",
                       "is true only while its A=B input (NOT -VMA) is true."], size=12, gap=17, color=MUTED)
    f.legend(24, 540, [("wire", ADDR, "address"), ("wire", CTRL, "control: strobes, selects")], size=12)
    f.text(420, 540, "Crossing lines are not joined; a dot joins them.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-decode.svg"))


# ---------------------------------------------------------------------------------------------------------------
def dual_port():
    f = Figure(1100, 560, "The IDT7134 dual-port video RAM: the 1802's port on the right, the display's on the left")
    f.title_block("One memory, two doors",
                  "IC1 has two complete ports. The 1802 writes and reads through the bus port; the display side only reads, through the other.")
    bx, by, bw, bh = 380, 110, 340, 360
    f.area(bx, by, bw, bh, "vram", sw=2.5, rx=8)
    f.text(bx + bw / 2, by + 26, "IC1  IDT7134, 4K × 8", size=15, anchor="middle", weight="bold")
    # the chip's 4K, as a bar of four 1K blocks; the first drawn as the 64 x 16 screen
    gx, gy, gw = bx + 30, by + 46, bw - 60
    rows = [("000-3FF", "the screen: 64 × 16", "7000-73FF"), ("400-7FF", "RAM off the screen", "7400-77FF"),
            ("800-BFF", "the bus port cannot reach", ""), ("C00-FFF", "the bus port cannot reach", "")]
    rh = 72
    for i, (rng, what, bus) in enumerate(rows):
        y = gy + i * rh
        f.rect(gx, y, gw, rh - 6, stroke=AREA["vram"][0], fill="#ffffff" if i < 2 else "#f3f4f6", sw=1.5, rx=3)
        f.text(gx + 6, y + 16, rng, size=11, mono=True, color=MUTED)
        f.text(gx + gw - 6, y + 16, bus, size=11, mono=True, anchor="end", color=ADDR if i < 2 else MUTED)
        f.text(gx + gw / 2, y + (16 if i == 0 else 40), what, size=12, anchor="middle", weight="bold" if i == 0 else "normal")
        if i == 0:      # the 64 x 16 grid
            cw, ch = (gw - 20) / 64.0, (rh - 34) / 16.0
            for r in range(16):
                for c in range(64):
                    if (r * 7 + c * 3) % 11 < 3 and r < 6:
                        f.rect(gx + 10 + c * cw, y + 26 + r * ch, cw, ch, stroke="none", fill=AREA["vram"][0], rx=0,
                               opacity=0.35)
            f.rect(gx + 10, y + 26, gw - 20, rh - 34, stroke=AREA["vram"][0], fill="none", sw=1, rx=0)
    f.text(gx + gw / 2, gy + 4 * rh + 14, "the bus port's own A11 (A11R) is tied low: it reaches the first 2K", size=11,
           anchor="middle")
    # the right door: the bus
    rx_ = bx + bw
    f.rect(rx_ - 8, by + 110, 16, 140, stroke=INK, fill="#ffffff", rx=3)
    f.text(rx_ + 150, by + 52, "the bus port", size=14, anchor="middle", weight="bold")
    f.text(rx_ + 150, by + 70, "(the chip's right port)", size=12, anchor="middle", color=MUTED)
    for k, (s, c, d, y) in enumerate((("A0-A7 from the bus, A8-A10 from IC2", ADDR, "in", 130), ("D0-D7, both ways", DATA, "both", 160),
                                       ("-MRD: output enable", CTRL, "in", 190), ("-MRW: read/write", CTRL, "in", 220),
                                       ("-CE from IC5B", CTRL, "in", 250))):
        f.wire([(rx_ + 140, by + y), (rx_ + 10, by + y)], c, 2.5, arrow="both" if d == "both" else "end")
        f.text(rx_ + 148, by + y + 4, s, size=12, color=c)
    f.text(rx_ + 24, by + 290, "reads and writes", size=12, color=MUTED)
    # the left door: the display
    f.rect(bx - 8, by + 110, 16, 140, stroke=INK, fill="#ffffff", rx=3)
    f.text(bx - 180, by + 52, "the display port", size=14, anchor="middle", weight="bold")
    f.text(bx - 180, by + 70, "(the chip's left port)", size=12, anchor="middle", color=MUTED)
    for s, c, d, y in (("MA0-MA11 from the 6845", ADDR, "in", 140), ("the code, to IC10, IC7, IC13", DATA, "out", 180),
                       ("-CE, -OE low; R/W high", CTRL, "in", 220)):
        if d == "out":
            f.wire([(bx - 10, by + y), (bx - 150, by + y)], c, 2.5)
        else:
            f.wire([(bx - 150, by + y), (bx - 10, by + y)], c, 2.5)
        f.text(bx - 158, by + y + 4, s, size=12, color=c, anchor="end")
    f.text(bx - 24, by + 290, "only reads", size=12, color=MUTED, anchor="end")
    f.lines(24, 506, ["Both ports work at once, so the 1802 never waits for the display side. Nothing in the chip stops a read on one "
                      "port and a write on the other",
                      "reaching the same byte at the same instant; then the display side may get a garbled code, at worst one wrong "
                      "character for one frame."], size=12, gap=17,
            color=MUTED)
    f.legend(24, 548, [("wire", ADDR, "address"), ("wire", DATA, "data"), ("wire", CTRL, "control")], size=12)
    f.save(os.path.join(OUT, "video-dual-port.svg"))


# ---------------------------------------------------------------------------------------------------------------
def pipeline():
    font = open(FONT, "rb").read()
    f = Figure(1180, 760, "The 6845 card's character pipeline, with the letter A followed through it")
    f.title_block("From a character code to dots",
                  "The same steps for every character position, 1.5 million times a second; two of them wait for the character clock.")
    y, h = 110, 120
    stages = [
        (24, 150, "crtc", "IC3", "HD6845", "names a position: MA0-MA11; and the line: RA0-RA2"),
        (214, 140, "vram", "IC1", "video RAM", "gives the code"),
        (394, 150, "chars", "IC10, IC7", "74LS174 ×2", "flip-flops: take bits 0-6 at the character clock"),
        (584, 140, "chars", "IC12", "2732 ROM", "code × 8 + line"),
        (764, 140, "chars", "IC11", "74LS166", "loads at the character clock; one dot out per dot clock"),
        (944, 210, "video", "IC13B, IC5D", "XOR, NAND", "reverse the cell; dark outside the text"),
    ]
    for x, w, k, ref, part, role in stages:
        f.chip(x, y, w, h, k, ref, part)
        f.lines(x + 4, y + h + 20, textwrap.wrap(role, int(w / 6.3)), size=11, gap=14, color=MUTED)
    arrows = [(174, 214, ADDR, "MA0-11"), (354, 394, DATA, "code"), (544, 584, DATA, "bits 0-6"), (724, 764, DATA, "O7-O3"),
              (904, 944, DATA, "dots")]
    for a, b, c, s in arrows:
        f.wire([(a, y + 50), (b, y + 50)], c, 3)
        f.text((a + b) / 2, y + 40, s, size=10, anchor="middle", color=c)
    f.wire([(140, y), (140, 92), (654, 92), (654, y)], ADDR, 2)
    f.text(420, 86, "RA0-RA2: the line of the character (ROM A0-A2)", size=11, color=ADDR)
    f.wire([(1154, y + 60), (1172, y + 60)], DATA, 3)
    f.text(1050, y + h + 50, "to the video driver (IC14A)", size=11, color=MUTED, anchor="middle")
    # the reverse and blanking side path
    f.lines(24, 330, [("Bit 7 skips the flip-flops and the ROM: IC13A XORs it with the 6845's CURSOR into \"reverse this cell\"; IC9 delays that, and "
                       "DISPLAY ENABLE, by two character clocks, so both line up with the dots.", {"color": INK})],
            size=12)
    # the example: A
    c = ord("A")
    ex, ey = 24, 380
    f.text(ex, ey, "Example: the letter A", size=16, weight="bold")
    f.text(ex, ey + 22, "Its code is 41. Its eight lines are the ROM's bytes 41 × 8 = 208 to 20F:", size=13)
    cell = 22
    for r in range(8):
        b = font[c * 8 + r]
        yy = ey + 44 + r * (cell + 4)
        f.text(ex, yy + 16, "%03X" % (c * 8 + r), size=12, mono=True, color=MUTED)
        f.text(ex + 44, yy + 16, "%02X" % b, size=12, mono=True, weight="bold")
        for i in range(8):
            on = b >> (7 - i) & 1
            used = i < 5
            f.rect(ex + 80 + i * cell, yy, cell - 2, cell, stroke=AREA["chars"][0] if used else "#d1d5db",
                   fill="#1f2937" if on else ("#ffffff" if used else "#f3f4f6"), sw=1, rx=2)
        if r == 3:
            f.text(ex + 80 + 8 * cell + 10, yy + 16, "<- line 3, followed at the right", size=12, color=CTRL)
    f.text(ex + 80, ey + 44 + 8 * (cell + 4) + 12, "bit 7 ... bit 0: bits 7-3 are the five dots; IC11's last three inputs are wired to 0",
           size=11, color=MUTED)
    # line 3 going out, one dot per dot clock
    b = font[c * 8 + 3]
    dx, dy = 600, ey + 70
    f.text(dx, ey + 40, "Line 3 out of IC11, one dot per dot clock (9 MHz):", size=13)
    dots = [b >> (7 - i) & 1 for i in range(5)] + [0]
    w = 70
    for i, d in enumerate(dots):
        x = dx + i * w
        f.rect(x, dy, w - 4, 40, stroke=INK, fill="#1f2937" if d else "#ffffff", sw=1.2, rx=2)
        f.text(x + w / 2 - 2, dy + 60, "dot %d" % (i + 1) if i < 5 else "gap", size=11, anchor="middle", color=MUTED)
        f.text(x + w / 2 - 2, dy + 78, ("bit %d" % (7 - i)) if i < 5 else "a zero", size=11, anchor="middle",
               color=MUTED)
    f.lines(dx, dy + 112, ["Six dot clocks make one character clock: five dots and one dark one, the",
                           "gap before the next character. A filled square is a lit dot: white on the screen."], size=12, gap=17)
    f.legend(24, 740, [("crtc", "the 6845"), ("vram", "video RAM"), ("chars", "character pipeline"),
                       ("video", "reverse, cursor, blanking, video out"), ("wire", ADDR, "address"),
                       ("wire", DATA, "data")], size=12)
    f.save(os.path.join(OUT, "video-pipeline.svg"))


# ---------------------------------------------------------------------------------------------------------------
# One scan line with HBIOS's table: R0 = 94 (95 characters a line), R1 = 64 displayed, R2 = 77 (sync from character
# 77), R3 = 8 (8 characters of sync); the character clock 1.5 MHz (9 MHz / 6), so a character is 0.667 µs.
# Levels from the network: white 5 V × 75 / (270 + 75) = 1.09 V; black 5 V × (33 || 75) / (270 + 33 || 75) = 0.39 V.
def scan_line():
    f = Figure(1180, 560, "One scan line of the 6845 card's composite video, with HBIOS's register values")
    f.title_block("One line of the picture: 63.3 µs, three levels",
                  "95 character times at 1.5 MHz. Each mark is where a character time begins: text from 0 to 64, sync from 77 to 85 (8 characters).")
    x0, x1, y1 = 120, 1140, 380
    k = (x1 - x0) / 95.0
    X = lambda ch: x0 + ch * k
    V = lambda v: y1 - v * 200
    for v, s in ((0, "sync, 0 V"), (0.39, "black, 0.4 V"), (1.09, "white, 1.1 V")):
        f.path("M%g,%g L%g,%g" % (x0, V(v), x1, V(v)), "#e5e7eb", 1, dash="4 4")
        f.text(x0 - 8, V(v) + 4, s, size=12, anchor="end", color=MUTED)
    # the waveform: dots inside 0..64, black to 77, sync 77..85, black to 95
    import random
    rnd = random.Random(5)
    pts = [(X(0), V(0.39))]
    t = 0.0
    while t < 64:
        n = rnd.choice((0.5, 1, 1, 2, 3))
        lvl = 1.09 if rnd.random() < 0.45 and t > 0.5 else 0.39
        pts += [(X(t), pts[-1][1]), (X(t), V(lvl))]
        t = min(64, t + n * 0.3)
        pts.append((X(t), V(lvl)))
    pts += [(X(64), V(0.39)), (X(77), V(0.39)), (X(77), V(0)), (X(85), V(0)), (X(85), V(0.39)), (X(95), V(0.39))]
    f.path("M" + " L".join("%g,%g" % p for p in pts), INK, 1.8)
    # spans
    for a, b, s, c in ((0, 64, "the text: 64 characters, 42.7 µs", INK), (64, 77, "right margin", MUTED),
                       (77, 85, "sync: 5.3 µs", INK), (85, 95, "left margin", MUTED)):
        f.path("M%g,%g L%g,%g" % (X(a), 420, X(b), 420), c, 2, arrow="both")
        f.text((X(a) + X(b)) / 2, 440, s, size=12, anchor="middle", color=c)
    for ch in (0, 64, 77, 85, 95):
        f.path("M%g,%g L%g,%g" % (X(ch), 130, X(ch), 412), "#d1d5db", 1, dash="2 3")
        f.text(X(ch), 124, str(ch), size=12, anchor="middle", color=MUTED, mono=True)
    f.text(x0, 104, "character", size=12, color=MUTED)
    f.lines(24, 480, ["White: the video driver (IC14A) lets go; only R6 (270 Ω to +5 V) and the monitor's 75 Ω are left. Black: it "
                      "pulls down through R5 (33 Ω).",
                      "Sync: a sync driver (IC14B, IC14C) pulls the output straight to ground. The left margin is drawn after sync: "
                      "it belongs to the next line.",
                      "The dots in the text area here are drawn at random; the real ones are 9 million a second, six to a character."],
            size=12, gap=17, color=MUTED)
    f.text(24, 544, "Registers: R0 = 94 (the 6845 counts from 0: 95 a line), R1 = 64, R2 = 77, R3 = 8. 95 × 0.667 µs = 63.3 µs.",
           size=12, mono=True)
    f.save(os.path.join(OUT, "video-scan-line.svg"))


# ---------------------------------------------------------------------------------------------------------------
GROUPS = {
    "base": ["U$1", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15",
             "LED1", "R1"],
    "latch": ["IC2"],
    "decode": ["IC4", "SV1", "RN1", "IC5"],
    "vram": ["IC1"],
    "crtc": ["IC3"],
    "clock": ["Q1", "IC6", "IC8", "R2", "R3", "R4"],
    "chars": ["IC10", "IC7", "IC12", "IC11"],
    "video": ["IC13", "IC9", "IC14", "R5", "R6", "U$4", "X1"],
}
TAG = {"U$1": "U$1 bus", "IC1": "IC1\nIDT7134\nvideo RAM", "IC2": "IC2\n74LS373", "IC3": "IC3\nHD6845",
       "IC4": "IC4\n74LS85", "IC5": "IC5\n74LS00", "IC6": "IC6\n74LS04", "IC7": "IC7\n74LS174", "IC8": "IC8\n74LS163",
       "IC9": "IC9\n74AS175", "IC10": "IC10\n74LS174", "IC11": "IC11\n74LS166", "IC12": "IC12\n2732 font",
       "IC13": "IC13\n74LS86", "IC14": "IC14\n7416", "U$4": "RCA", "X1": "X1 DE-9", "Q1": "Q1", "SV1": "SV1"}
TAG.update({"R2": "R2", "R3": "R3", "R4": "R4"})
NO_TAG = {"C%d" % i for i in range(1, 16)} | {"R1", "R5", "R6"} | {"RN1", "LED1"}
KEY = [("base", "the bus connector; places for capacitors and a power LED, none fitted"),
       ("latch", "high-address latch"), ("decode", "block decode: comparator, SV1, the selects"),
       ("vram", "video RAM (dual-port)"), ("crtc", "the 6845 CRT controller"), ("clock", "clocks: crystal, R2, R3, ÷6; R4 a pull-up"),
       ("chars", "character pipeline: flip-flops, font ROM, shift register"),
       ("video", "reverse, cursor, blanking and video out")]
NOTE = ["Drawn from the board layout, with a part at every place. On the card none of",
        "the 15 capacitors, nor LED1 and R1, is fitted, and every chip is in a socket.",
        "The labels give the chips fitted: IC4, IC8 and IC9 differ from the 2005",
        "drawing (section 2). IC5 and IC6 take the colour of their first job: IC5 gate C",
        "makes the character clock and gate D the blanking; IC6 E and F are decode."]


def main():
    os.makedirs(OUT, exist_ok=True)
    A.in_the_machine("6845 video card", "The 1802 reads and writes this card's RAM and 6845 as memory.",
                     "video-in-the-machine.svg")
    decode()
    dual_port()
    pipeline()
    scan_line()
    A.tinted_render(PCB, RENDER, GROUPS, TAG, NO_TAG, KEY, NOTE, "video-rev-b-areas.png")
    print("written to", OUT)


if __name__ == "__main__":
    main()
