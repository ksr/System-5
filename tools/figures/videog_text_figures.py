# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/video-g-text-card-intro.md: VIDEO-G TEXT (drawn, held 2026-12-02, not built), for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/videog_text_figures.py    writes docs/manual/images/video-g-text-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from the board and its netlist
(hardware/video-g/kicad/text-1.0: video-g-text.kicad_pcb, reports/netlist.net), GFX's board for its size and its
mouse socket, and firmware/video-g-chargen/video-g-chargen.bin for the letter A (code 41: 00 10 28 44 44 7C 44 44).
From the netlist: IC1 (74HCT373) latches A8-A15; IC2 (74LS85) compares A12-A15 with SV1 (RN1 pull-ups), its A=B in
VMA (IC16, -VMA inverted), out BOARDSEL; UPPER = BOARDSEL AND A11 (IC18D); -TXTCE = -BOARDSEL OR A11 (IC20D); WSEL =
UPPER AND A10 (IC19D, to J6 29); IC5/IC6/IC7 (74HCT138) G1 = UPPER, G2A = A10, A/B = A1/A2, C on ground; IC5 G2B on
ground: Y0 -CRTCCS; IC6 G2B -MRD: Y1 -RDKEY, Y2 -RDSTAT, Y3 -RDMOUSE; IC7 G2B -MRW: Y0 -WRCRTC, Y2 -WRCTL, Y3 -WRY.
The picture path: IC11 latches VD0-VD6 at the character clock; IC12 A0-A2 = RA0-RA2, A3-A9 = the code; IC13 shifts
CG0-CG7 at the dot clock; IC22A CURSOR XOR VD7, IC14 two stages, IC22B into the dots; IC23 drives VIDEO (J3 7, R4 to
the sync node) and SYNC (J2, R5 270 to +5 V). JP1: 1 ground, 2 MONITOR (RN3 10k to ground), 3 +5 V. JP2: 1 VSYNC
buffered, 2 J3 pin 9, 3 VSYNC inverted (IC17). J3: 1, 2 ground, 7 video, 8 HSYNC, 9 JP2.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                                # noqa: E402

for k, area, line in (("blue", ("#1d4ed8", "#dbeafe"), "#60a5fa"), ("purple", ("#7e22ce", "#f3e8ff"), "#c084fc"),
                      ("lilac", ("#a855f7", "#faf5ff"), "#e9d5ff"), ("green", ("#15803d", "#dcfce7"), "#4ade80"),
                      ("darkgreen", ("#14532d", "#bbf7d0"), "#16a34a"), ("red", ("#b91c1c", "#fee2e2"), "#f87171"),
                      ("rose", ("#be123c", "#fff1f2"), "#fda4af")):
    AREA.setdefault(k, area); RENDER.setdefault(k, line); A.RENDER_LINE.setdefault(k, line)
name_areas(blk="purple", reg="lilac", ram="blue", crtc="yellow", clk="orange", chr="green", out="darkgreen",
           kbd="red", stat="rose", rib="grey", gled="off")

REPO = A.REPO
OUT = A.OUT
TEXT = os.path.join(REPO, "hardware", "video-g", "kicad", "text-1.0")
PCB = os.path.join(TEXT, "video-g-text.kicad_pcb")
RENDER_PNG = os.path.join(TEXT, "video-g-text-populated-render-top.png")
CHARGEN = os.path.join(REPO, "firmware", "video-g-chargen", "video-g-chargen.bin")

GROUPS = {
    "blk": ["IC1", "IC2", "SV1", "RN1"],
    "reg": ["IC5", "IC6", "IC7", "IC17", "IC18", "IC19", "IC20", "IC21"],
    "ram": ["IC3"],
    "crtc": ["IC4"],
    "clk": ["Y1", "IC16", "IC15", "R1", "R2", "R3", "R11", "R12", "R13"],
    "chr": ["IC11", "IC12", "IC13", "IC14", "IC22"],
    "out": ["IC23", "R4", "R5", "J2", "J3", "JP1", "JP2"],
    "kbd": ["IC10", "Y2", "J4", "IC9", "IC24", "J5", "JP3", "F1", "R7", "R8", "R9", "R10", "C27", "C28", "C29"],
    "stat": ["IC8"],
    "rib": ["J6"],
    "gled": ["LED1", "R6"],
}
TAG = {"IC1": "IC1", "IC2": "IC2", "SV1": "SV1", "IC3": "IC3 text RAM", "IC4": "IC4 6845", "IC5": "IC5",
       "IC6": "IC6", "IC7": "IC7", "IC8": "IC8", "IC9": "IC9", "IC10": "IC10 ATmega", "IC11": "IC11",
       "IC12": "IC12 ROM", "IC13": "IC13", "IC14": "IC14", "IC15": "IC15", "IC16": "IC16", "IC17": "IC17",
       "IC18": "IC18", "IC19": "IC19", "IC20": "IC20", "IC21": "IC21", "IC22": "IC22", "IC23": "IC23",
       "IC24": "IC24", "J2": "J2 RCA", "J3": "J3 DE-9", "J4": "J4 PS/2", "J5": "J5", "J6": "J6 to GFX",
       "JP1": "JP1", "JP2": "JP2", "JP3": "JP3", "LED1": "PWR"}
NO_TAG = {"RN1", "Y1", "Y2", "F1", "R6"} | {"R%d" % i for i in range(1, 14)} | {"C27", "C28", "C29"}
KEY = [("blk", "block decode: is it my 4K?"),
       ("reg", "register decode and the shared gates"),
       ("ram", "the text RAM, dual-port"),
       ("crtc", "the 6845"),
       ("clk", "the 12 MHz dot clock, the character clock"),
       ("chr", "the character path: latch, ROM, shift"),
       ("out", "dot combine, the video outputs, JP1, JP2"),
       ("kbd", "the keyboard: ATmega, key latch, JP3"),
       ("stat", "the status buffer"),
       ("rib", "the ribbon header to GFX"),
       ("gled", "the power LED")]
NOTE = ["Drawn from the board layout, the card standing as in",
        "the machine (the bus connector at the bottom).",
        "The bypass capacitors, RN2 and RN3 are not tinted.",
        "IC17-IC21 are tinted with the decode, but some of",
        "their gates combine the dots or serve the keyboard."]


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    f = Figure(1100, 600, "The machine seen from the side: TEXT and GFX standing in neighbouring slots of the bus board, "
                          "the ribbon looping round their side edges between them; a monitor and a keyboard on TEXT's "
                          "top edge, a mouse on GFX's")
    f.title_block("Where TEXT sits: beside GFX, joined by a ribbon",
                  "Seen from the side, not to scale. TEXT is 188 mm tall, GFX 141 mm; the other cards are left out.")
    base = 520
    f.rect(60, base, 620, 10, stroke=INK, fill="#3f6212", rx=1)
    f.text(370, base + 32, "the bus board Rev D, lying flat", size=12, anchor="middle", color=MUTED)
    mm = 1.7

    def card(x, h_mm, name, colour):
        h = h_mm * mm
        f.rect(x - 6, base - 22, 12, 22, stroke=INK, fill="#111827", rx=1)
        f.rect(x - 3, base - 22 - h, 6, h + 14, stroke=INK, fill=colour, sw=2, rx=1)
        for dy in range(40, int(h) - 40, 70):
            f.rect(x - 33, base - 22 - h + dy, 30, 40, stroke="#4b5563", fill="#d1d5db", rx=2)
        f.text(x, base + 54, name, size=14, anchor="middle", weight="bold")
        return base - 22 - h

    tx, gx = 300, 420
    ttop = card(tx, 188, "TEXT", "#1d4ed8")
    gtop = card(gx, 141, "GFX", "#7e22ce")
    # the ribbon: J6 on TEXT and J4 on GFX, 78-138 mm from the bus edge, a loop round the side edge between them
    y0, y1 = base - 22 - 78 * mm, base - 22 - 138 * mm
    for x in (tx, gx):
        f.rect(x - 5, y1, 10, y0 - y1, stroke=INK, fill="#9ca3af", rx=2)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (tx + 5, (y0 + y1) / 2, tx + 60, (y0 + y1) / 2 - 60, gx - 60,
                                          (y0 + y1) / 2 - 60, gx - 5, (y0 + y1) / 2), "#6b7280", 7)
    f.lines(40, y1 + 10, ["the 40-way ribbon:", "J6 on TEXT to J4 on GFX,", "round the side edge",
                          "between the two slots,", "78-138 mm up each card"], size=12, gap=16)
    # TEXT's sockets and what plugs in
    f.rect(tx - 12, ttop - 16, 24, 14, stroke=INK, fill="#facc15", rx=3)
    f.text(tx - 18, ttop - 4, "J3, J2, J4", size=12, anchor="end", weight="bold")
    f.rect(gx - 12, gtop - 16, 24, 14, stroke=INK, fill="#a78bfa", rx=3)
    f.text(gx + 18, gtop - 4, "J2 MOUSE", size=12, weight="bold")
    f.rect(820, 110, 200, 120, stroke=INK, fill="#111827", rx=10)
    f.rect(836, 124, 168, 84, stroke="#4b5563", fill="#064e3b", rx=4)
    f.text(920, 172, "monitor", size=14, anchor="middle", weight="bold", color="#d1fae5")
    f.text(920, 250, "composite (J2) or 5151 (J3)", size=12, anchor="middle", color=MUTED)
    f.rect(820, 300, 200, 46, stroke=INK, fill="#f3f4f6", rx=8)
    f.text(920, 328, "PS/2 keyboard (J4)", size=14, anchor="middle", weight="bold")
    f.rect(860, 400, 120, 56, stroke=INK, fill="#f3f4f6", rx=26)
    f.text(920, 433, "PS/2 mouse", size=13, anchor="middle", weight="bold")
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (tx, ttop - 16, tx, 100, 700, 160, 820, 170), "#6b7280", 4)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (tx + 8, ttop - 10, 520, 110, 700, 323, 820, 323), "#6b7280", 4)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (gx, gtop - 16, gx + 30, gtop - 90, 760, 428, 860, 428), "#6b7280", 4)
    f.save(os.path.join(OUT, "video-g-text-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def memory_map():
    f = Figure(1100, 640, "Block 7 as a tall bar: 7000-77FF the text RAM, 7800-7BFF the registers, eight repeating, "
                          "7C00-7FFF the graphics window on GFX; and the eight registers 7800-7807 enlarged beside it")
    f.title_block("Block 7 on VIDEO-G",
                  "Addresses grow downwards. Each register is marked with the board that answers it.")
    x, y, w, k = 170, 120, 230, 110        # k: pixels a 1K
    blocks = [(0x7000, 0x77FF, ["text RAM (IC3, TEXT)", "row r, column c at", "7000 + 64r + c"], "#dbeafe", "#1d4ed8"),
              (0x7800, 0x7BFF, ["the registers", "eight, repeating"], "#f3e8ff", "#7e22ce"),
              (0x7C00, 0x7FFF, ["the graphics window", "7C00-7C3F, repeating", "(GFX)"], "#ede9fe", "#6d28d9")]
    for a, b, lab, fill, stroke in blocks:
        y0, y1 = y + (a - 0x7000) / 1024 * k, y + (b + 1 - 0x7000) / 1024 * k
        f.rect(x, y0, w, y1 - y0, stroke=stroke, fill=fill, sw=2, rx=2,
               dash="6 4" if a == 0x7C00 else None)
        for i, t in enumerate(lab):
            f.text(x + w / 2, (y0 + y1) / 2 + 5 + (i - (len(lab) - 1) / 2) * 19, t, size=13.5, anchor="middle",
                   weight="bold" if i == 0 else "normal")
        f.text(x - 10, y0 + 5, "%04X" % a, size=12.5, anchor="end", mono=True)
    f.text(x - 10, y + 4 * k + 5, "8000", size=12.5, anchor="end", mono=True, color=MUTED)
    # the close-up
    zx, zy, zh, zw = 600, 150, 44, 440
    f.text(zx + zw / 2, zy - 30, "7800-7807, close up", size=15, anchor="middle", weight="bold")
    f.text(zx + 130, zy - 8, "read", size=12, anchor="middle", color=MUTED, weight="bold")
    f.text(zx + 330, zy - 8, "write", size=12, anchor="middle", color=MUTED, weight="bold")
    rows = [("7800", "(FF)", "the 6845's address register", False),
            ("7801", "(FF)", "the 6845's data register", False),
            ("7802", "the key (TEXT)", "(nothing)", False),
            ("7803", "= 7802", "", True),
            ("7804", "status (TEXT)", "the control register (GFX)", False),
            ("7805", "= 7804", "", True),
            ("7806", "the mouse byte (GFX)", "the Y register (GFX)", False),
            ("7807", "= 7806", "", True)]
    for i, (adr, rd, wr, rep) in enumerate(rows):
        yy = zy + i * zh
        f.rect(zx, yy, zw, zh, stroke="#7e22ce", fill="#faf5ff" if rep else "#f3e8ff", sw=1.5, rx=0)
        f.text(zx + 8, yy + 16, adr, size=11, mono=True, color=MUTED)
        if rep:
            f.text(zx + zw / 2, yy + zh / 2 + 5, "repeats " + rd[2:] + " (A0 goes to the 6845 alone)", size=12,
                   anchor="middle", color=MUTED, italic=True)
        else:
            f.text(zx + 130, yy + zh / 2 + 5, rd, size=12.5, anchor="middle")
            f.path("M%g,%g L%g,%g" % (zx + 230, yy, zx + 230, yy + zh), "#c4b5fd", 1)
            f.text(zx + 330, yy + zh / 2 + 5, wr, size=12.5, anchor="middle")
    y78 = y + 2 * k
    f.path("M%g,%g L%g,%g M%g,%g L%g,%g" % (x + w, y78, zx, zy, x + w, y78 + 5, zx, zy + 8 * zh), "#7e22ce", 1.2,
           dash="5 4")
    f.lines(zx, zy + 8 * zh + 36, ["Then 7808-780F the same, and so on to 7BFF.",
                                   "With no GFX board, GFX's addresses do nothing."], size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "video-g-text-memory-map.svg"))


# ---------------------------------------------------------------------------------------------------------------
def box(f, x, y, w, h, kind, l1, l2=None, l3=None, size=13):
    f.area(x, y, w, h, kind)
    lines = [t for t in (l1, l2, l3) if t]
    for i, t in enumerate(lines):
        f.text(x + w / 2, y + h / 2 + 5 + (i - (len(lines) - 1) / 2) * 17, t, size=size if i == 0 else 11.5,
               anchor="middle", weight="bold" if i == 0 else "normal", color=INK if i == 0 else MUTED)


def decode():
    f = Figure(1100, 640, "The decode as a tree: latched A12-A15 against SV1 gives BOARDSEL; A11 splits the block into "
                          "the text RAM and UPPER; A10 splits UPPER into the registers and the window; three 74HCT138s "
                          "with A1, A2 and -MRD or -MRW pick the register")
    f.title_block("The decode, as a tree",
                  "A11, then A10, split the block; then read or write picks the decoder, and A2-A1 its output. "
                  "The gate or chip that makes each signal is under its name.")
    box(f, 400, 90, 300, 66, "blk", "BOARDSEL: block 7?", "IC1 latches A12-A15; IC2 compares with SV1",
        "only while -VMA is low")
    # A11
    box(f, 150, 210, 260, 60, "ram", "-TXTCE: 7000-77FF", "A11 = 0 (IC20D): the text RAM")
    box(f, 690, 210, 260, 60, "reg", "UPPER: 7800-7FFF", "A11 = 1 (IC18D)")
    f.wire([(550, 156), (550, 185), (280, 185), (280, 210)], CTRL, 2)
    f.wire([(550, 185), (820, 185), (820, 210)], CTRL, 2)
    f.text(560, 180, "A11", size=12.5, color=ADDR, weight="bold")
    # A10
    box(f, 560, 330, 240, 60, "reg", "7800-7BFF: registers", "A10 = 0: the three 138s")
    box(f, 850, 330, 230, 60, "off", "WSEL: 7C00-7FFF", "A10 = 1 (IC19D): to GFX")
    f.wire([(820, 270), (820, 300), (680, 300), (680, 330)], CTRL, 2)
    f.wire([(820, 300), (965, 300), (965, 330)], CTRL, 2)
    f.text(830, 295, "A10", size=12.5, color=ADDR, weight="bold")
    # the three decoders
    decs = [(40, "IC5", "always", ["7800/01: -CRTCCS"]),
            (390, "IC6", "with -MRD", ["7802: -RDKEY", "7804: -RDSTAT", "7806: -RDMOUSE (GFX)"]),
            (740, "IC7", "with -MRW", ["7800/01: -WRCRTC", "7804: -WRCTL (GFX)", "7806: -WRY (GFX)"])]
    for x, ref, also, outs in decs:
        box(f, x, 450, 320, 56, "reg", "%s 74HCT138, %s" % (ref, also), "A2, A1 pick the output")
        for i, o in enumerate(outs):
            f.text(x + 20, 532 + i * 20, o, size=12.5, mono=True, color=CTRL)
        f.wire([(680, 390), (680, 420), (x + 160, 420), (x + 160, 450)], CTRL, 1.8)
    f.text(24, 620, "IC5's output goes to the 6845's chip select; the write to it is timed by -WRCRTC (section 5). "
           "The (GFX) strobes go to GFX on the ribbon.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-g-text-decode.svg"))


# ---------------------------------------------------------------------------------------------------------------
def pipeline():
    f = Figure(1100, 560, "The character pipeline with the letter A followed through it: the 6845's address into the "
                          "RAM's second port, the code 41 latched, the ROM addressed by code and scan line, eight dots, "
                          "the shift register, and one row of the A on the screen; the two clocks underneath")
    f.title_block("Making the picture: one character, one scan line",
                  "The letter A (code 41 hex) on scan line 3, followed from the 6845 to the screen.")
    rom = open(CHARGEN, "rb").read()
    glyph = [rom[0x41 * 8 + i] for i in range(8)]
    line = 3
    stages = [(24, "crtc", "IC4 6845", "MA0-MA11: where", "on the screen"),
              (204, "ram", "IC3, second port", "reads the byte", "41 = 'A'"),
              (384, "chr", "IC11 latch", "holds 41 at the", "character clock"),
              (564, "chr", "IC12 ROM", "address 41h x 8 + 3", "= %03Xh" % (0x41 * 8 + line)),
              (744, "chr", "IC13 shift", "loads 8 dots, shifts", "one per dot clock"),
              (924, "out", "the screen", "(through IC22,", "the combine, IC23)")]
    for x, kind, a, b, c in stages:
        box(f, x, 100, 150, 74, kind, a, b, c)
    for (x, *_), (nx, *__) in zip(stages, stages[1:]):
        f.wire([(x + 150, 137), (nx, 137)], DATA, 2.5)
    f.text(639, 200, "RA0-RA2 = 3, the scan line, from the 6845", size=12, anchor="middle", color=ADDR)
    f.wire([(639, 190), (639, 174)], ADDR, 2)
    # the glyph, all eight lines, the one shown highlighted
    gx, gy, c = 560, 240, 18
    f.text(gx - 12, gy + 12, "the ROM's eight lines for 41:", size=12, anchor="end", color=MUTED)
    for r, b in enumerate(glyph):
        for k in range(8):
            on = b & (0x80 >> k)
            f.rect(gx + k * c, gy + r * c, c - 2, c - 2, stroke="#9ca3af" if not on else INK,
                   fill=(INK if on else "#ffffff") if r != line else ("#15803d" if on else "#dcfce7"), sw=1, rx=1)
        f.text(gx + 8 * c + 10, gy + r * c + 13, "%02X" % b, size=11.5, mono=True,
               color=DATA if r == line else MUTED, weight="bold" if r == line else "normal")
    f.text(gx + 8 * c + 40, gy + line * c + 13, "<- line 3: 44, bit 7 the leftmost dot", size=12, color=DATA,
           weight="bold")
    # the row as it leaves the shift register
    sx, sy = 744, 420
    f.text(sx, sy - 14, "out of IC13, one dot each 83 ns:", size=12, color=MUTED)
    b = glyph[line]
    for k in range(8):
        on = b & (0x80 >> k)
        f.rect(sx + k * 26, sy, 24, 24, stroke=INK, fill="#15803d" if on else "#ffffff", sw=1.2, rx=2)
    # the clocks
    cy = 490
    f.text(24, cy, "dot clock 12 MHz", size=13, weight="bold", color=CTRL)
    for k in range(32):
        x0 = 200 + k * 26
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (x0, cy + 6, x0, cy - 8, x0 + 13, cy - 8, x0 + 13, cy + 6,
                                                       x0 + 26, cy + 6), CTRL, 1.4)
    cy2 = 530
    f.text(24, cy2, "character clock 1.5 MHz", size=13, weight="bold", color=CTRL)
    for k in range(4):
        x0 = 200 + k * 208
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (x0, cy2 + 6, x0, cy2 - 8, x0 + 26, cy2 - 8, x0 + 26,
                                                       cy2 + 6, x0 + 208, cy2 + 6), CTRL, 1.4)
    f.text(1040, cy2 + 4, "8 dots a character", size=11.5, anchor="end", color=MUTED)
    f.lines(24, 260, ["Every stage works on a different character",
                      "at once; IC14 delays the reverse-video and",
                      "cursor bit and DE by two characters so",
                      "they meet the right dots."], size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "video-g-text-pipeline.svg"))


# ---------------------------------------------------------------------------------------------------------------
def monitors():
    f = Figure(1100, 520, "The two video outputs side by side: the RCA jack J2 to a composite monitor with JP1 on "
                          "NTSC, and the DE-9 J3 to an IBM 5151 with JP1 on 5151 and JP2 on minus, and the warning "
                          "beside the 5151")
    f.title_block("Two monitors: composite on J2, an IBM 5151 on J3",
                  "JP1 only tells the HBIOS which; the HBIOS loads the 6845's table. Pin numbers as in the netlist.")

    def jumper(x, y, title, names, shunt, side):
        f.text(x + 45, y - 12, title, size=13, anchor="middle", weight="bold")
        for i in range(3):
            f.rect(x + i * 30 + 8, y + 8, 14, 14, stroke=INK, fill="#d4a017", rx=1)
            f.text(x + i * 30 + 15, y + 40, str(i + 1), size=11, anchor="middle", color=MUTED)
            f.text(x + i * 30 + 15, y + 56, names[i], size=10.5, anchor="middle", color=MUTED)
        if shunt:
            a = (shunt - 1) * 30
            f.rect(x + a + 3, y + 3, 54, 24, stroke=INK, fill=INK, opacity=0.75, rx=4)
        f.text(x + 45, y + 76, side, size=12, anchor="middle", weight="bold")

    # the composite side
    f.rect(24, 80, 500, 300, stroke="#d0d7de", fill="#ffffff", rx=10)
    f.text(274, 108, "NTSC: a composite monitor", size=15, anchor="middle", weight="bold")
    f.circle(110, 190, 26, stroke=INK, fill="#facc15", sw=2)
    f.circle(110, 190, 8, stroke=INK, fill="#ffffff")
    f.text(110, 236, "J2 RCA", size=13, anchor="middle", weight="bold")
    f.text(110, 254, "video and sync mixed", size=11.5, anchor="middle", color=MUTED)
    jumper(230, 160, "JP1 MONITOR", ["GND", "MON", "+5V"], 1, "1-2, or no shunt")
    jumper(380, 160, "JP2 VSYNC", ["+", "J3", "-"], None, "not used")
    f.lines(50, 320, ["64 x 25 text; 15.79 kHz lines, 60.3 Hz frames (a first cut).",
                      "Status bit 4 reads 0. Any ROM drives this."], size=12.5, gap=18)
    # the 5151 side
    f.rect(560, 80, 516, 300, stroke=CTRL, fill="#fff7f7", rx=10, sw=2)
    f.text(818, 108, "IBM 5151: TTL monochrome", size=15, anchor="middle", weight="bold")
    f.path("M590,170 L680,170 L670,210 L600,210 Z", INK, 2, fill="#9ca3af")
    for i, p in enumerate((1, 2, 3, 4, 5)):
        f.circle(604 + i * 15, 182, 3.5, stroke=INK, fill="#ffffff")
    for i, p in enumerate((6, 7, 8, 9)):
        f.circle(611 + i * 15, 198, 3.5, stroke=INK, fill="#ffffff")
    f.text(635, 236, "J3 DE-9", size=13, anchor="middle", weight="bold")
    f.text(635, 254, "1, 2 ground; 7 video;", size=11.5, anchor="middle", color=MUTED)
    f.text(635, 270, "8 HSYNC; 9 VSYNC (JP2)", size=11.5, anchor="middle", color=MUTED)
    jumper(780, 160, "JP1 MONITOR", ["GND", "MON", "+5V"], 2, "2-3")
    jumper(930, 160, "JP2 VSYNC", ["+", "J3", "-"], 2, "2-3: minus")
    f.lines(590, 320, ["64 x 31 text; 18.52 kHz lines, 50.05 Hz frames.",
                       "Status bit 4 reads 1. Needs the VIDEO-G HBIOS with the 5151",
                       "table (2026-12-01), not burned yet."], size=12.5, gap=18)
    # the warning
    f.rect(560, 400, 516, 96, stroke=CTRL, fill="#fee2e2", rx=8, sw=2.5)
    f.lines(580, 428, ["Do not connect a 5151 or any MDA monitor to J3 until that HBIOS",
                       "is burned: with any earlier ROM J3 runs at TV rates (15.79 kHz)",
                       "whatever JP1 says, and a wrong line rate can damage the monitor."],
            size=13, gap=19, color=CTRL, weight="bold")
    f.lines(24, 420, ["JP1: pin 2 is MONITOR, held low by a 10k when no shunt is fitted.",
                      "JP2: pin 1 VSYNC as the 6845 makes it, pin 3 inverted,",
                      "pin 2 to J3 pin 9."], size=12, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "video-g-text-monitors.svg"))


def render():
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "video-g-text-areas.png", turn=True,
                    frame=A.board_frame_scan)


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    memory_map()
    decode()
    pipeline()
    monitors()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
