# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/video-g-gfx-card-intro.md: VIDEO-G GFX (drawn, held 2026-12-02, not built), for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/videog_gfx_figures.py    writes docs/manual/images/video-g-gfx-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from GFX's board and netlist
(hardware/video-g/kicad/gfx-1.0: video-g-gfx.kicad_pcb, reports/netlist.net) and TEXT's for the ribbon's timing
signals. From the netlists: NMUX = NOT QCR (IC14), QCR = QC OR RCO on TEXT (IC20), high at counts 12-15; the four
74HCT157s (IC2-IC5) pass the B inputs while NMUX is high (CPU: A0-A5, Y3-Y7, Y0-Y2, CPAGE) and the A inputs while it is
low (display: MA0-MA10, RA0-RA2, DPAGE) to GA0-GA14; WEPH = QA XOR QB on TEXT (IC22), high at counts 9, 10, 13, 14;
-WE = GWE = NAND(WRQ, NMUX, WEPH, GWR) (IC17A); WRQ = IC13A, D = GWR = WSEL AND NOT -MRW, clocked by the character
clock; IC6 (the read latch) is clocked by QC; IC8 latches the display byte at the character clock and IC9 shifts it out
at the dot clock; GDOT = GDOTRAW AND GFX-ON (IC16D). The Y register IC10 is written by -WRY (7806).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, Timing, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                                         # noqa: E402

for k, area, line in (("blue", ("#1d4ed8", "#dbeafe"), "#60a5fa"), ("purple", ("#7e22ce", "#f3e8ff"), "#c084fc"),
                      ("lilac", ("#a855f7", "#faf5ff"), "#e9d5ff"), ("green", ("#15803d", "#dcfce7"), "#4ade80"),
                      ("red", ("#b91c1c", "#fee2e2"), "#f87171")):
    AREA.setdefault(k, area); RENDER.setdefault(k, line); A.RENDER_LINE.setdefault(k, line)
name_areas(gram="blue", gmux="purple", yreg="lilac", gcpu="green", gdisp="yellow", gctl="orange", mouse="red",
           grib="grey", gpwr="off")

REPO = A.REPO
OUT = A.OUT
GFX = os.path.join(REPO, "hardware", "video-g", "kicad", "gfx-1.0")
PCB = os.path.join(GFX, "video-g-gfx.kicad_pcb")
RENDER_PNG = os.path.join(GFX, "video-g-gfx-populated-render-top.png")

GROUPS = {
    "gram": ["IC1", "RN1"],
    "gmux": ["IC2", "IC3", "IC4", "IC5"],
    "yreg": ["IC10", "R11"],
    "gcpu": ["IC6", "IC7", "IC13", "IC14", "IC16", "IC17", "R8"],
    "gdisp": ["IC8", "IC9"],
    "gctl": ["IC19", "R10"],
    "mouse": ["IC11", "Y1", "J2", "IC12", "J3", "F1", "IC15", "IC18", "R1", "R2", "R3", "R4", "R5", "R6", "R9",
              "C21", "C23", "C24"],
    "grib": ["J4"],
    "gpwr": ["LED1", "R7"],
}
TAG = {"IC1": "IC1 RAM", "IC2": "IC2", "IC3": "IC3", "IC4": "IC4", "IC5": "IC5", "IC6": "IC6", "IC7": "IC7",
       "IC8": "IC8", "IC9": "IC9", "IC10": "IC10 Y", "IC11": "IC11 ATmega", "IC12": "IC12", "IC13": "IC13",
       "IC14": "IC14", "IC15": "IC15", "IC16": "IC16", "IC17": "IC17", "IC18": "IC18", "IC19": "IC19 control",
       "J2": "J2 MOUSE", "J3": "J3", "J4": "J4 from TEXT", "LED1": "PWR"}
NO_TAG = {"RN1", "Y1", "F1", "C21", "C23", "C24"} | {"R%d" % i for i in range(1, 12)}
KEY = [("gram", "the graphics RAM, 32K"),
       ("gmux", "the address multiplexers"),
       ("yreg", "the Y register"),
       ("gcpu", "the CPU's read and write, the slot gates"),
       ("gdisp", "the display path: latch and shift"),
       ("gctl", "the control register"),
       ("mouse", "the mouse: ATmega, latch, MOUSE-READY"),
       ("grib", "the ribbon header from TEXT"),
       ("gpwr", "the power LED")]
NOTE = ["Drawn from the board layout, the card standing as in",
        "the machine (the bus connector at the bottom).",
        "The bypass capacitors are not tinted. Two chips are",
        "in two areas: IC13's A half is the write request, its",
        "B half MOUSE-READY; IC16 is tinted green, but its",
        "D gate is in the display path (it makes GDOT)."]


# ---------------------------------------------------------------------------------------------------------------
def two_layers():
    f = Figure(1100, 560, "Left: TEXT and GFX standing side by side, the ribbon round their side edges. Right: the "
                          "screen drawn as two transparent sheets, the text layer from TEXT and the graphics layer "
                          "from GFX, laid over each other")
    f.title_block("GFX beside TEXT, and the screen as two sheets",
                  "Left, seen from the side, not to scale. Right, what the two boards each put on the screen.")
    base, mm = 500, 1.5
    f.rect(40, base, 380, 10, stroke=INK, fill="#3f6212", rx=1)
    f.text(230, base + 32, "the bus board, lying flat", size=12, anchor="middle", color=MUTED)
    tops = {}
    for x, h, name, colour in ((150, 188, "TEXT", "#1d4ed8"), (290, 141, "GFX", "#7e22ce")):
        hh = h * mm
        f.rect(x - 6, base - 22, 12, 22, stroke=INK, fill="#111827", rx=1)
        f.rect(x - 3, base - 22 - hh, 6, hh + 14, stroke=INK, fill=colour, sw=2, rx=1)
        for dy in range(30, int(hh) - 30, 62):
            f.rect(x - 31, base - 22 - hh + dy, 28, 36, stroke="#4b5563", fill="#d1d5db", rx=2)
        f.text(x, base + 52, name, size=14, anchor="middle", weight="bold")
        tops[name] = base - 22 - hh
    y0, y1 = base - 22 - 78 * mm, base - 22 - 138 * mm
    for x in (150, 290):
        f.rect(x - 5, y1, 10, y0 - y1, stroke=INK, fill="#9ca3af", rx=2)
    f.path("M%g,%g C%g,%g %g,%g %g,%g" % (155, (y0 + y1) / 2, 200, (y0 + y1) / 2 - 50, 245, (y0 + y1) / 2 - 50,
                                          285, (y0 + y1) / 2), "#6b7280", 7)
    f.lines(310, y0 + 24, ["the ribbon: the screen", "timing and the decoded", "strobes to GFX, the", "dots back"],
            size=12, gap=16)
    f.rect(278, tops["GFX"] - 16, 24, 14, stroke=INK, fill="#f87171", rx=3)
    f.text(306, tops["GFX"] - 4, "J2 MOUSE", size=12, weight="bold")

    # the two sheets
    def sheet(dx, dy, fill, stroke, label):
        pts = [(560 + dx, 160 + dy), (900 + dx, 160 + dy), (960 + dx, 300 + dy), (620 + dx, 300 + dy)]
        f.path("M" + " L".join("%g,%g" % p for p in pts) + " Z", stroke, 2, fill=fill)
        f.text(965 + dx, 300 + dy, label, size=13, weight="bold", color=stroke)
        return pts

    sheet(0, 170, "#f3e8ff", "#7e22ce", "")
    f.text(560, 500, "graphics layer, GFX: 512 x 200 dots, two pages", size=13, weight="bold", color="#7e22ce")
    # a circle and a line on the graphics sheet
    f.path("M%g,%g a40,18 0 1,0 80,0 a40,18 0 1,0 -80,0" % (700, 400), "#7e22ce", 2.5)
    f.path("M650,440 L880,380", "#7e22ce", 2.5)
    pts = sheet(0, 0, "#dbeafe", "#1d4ed8", "")
    f.raw('<path d="M%s Z" fill="#dbeafe" fill-opacity="0.55" stroke="none"/>' % " L".join("%g,%g" % p for p in pts))
    f.text(560, 148, "text layer, TEXT: 64 x 25 characters", size=13, weight="bold", color="#1d4ed8")
    for i, t in enumerate(["TEXT ON ONE SHEET,", "GRAPHICS ON THE OTHER", "AND BOTH ON THE SCREEN"]):
        f.text(600 + i * 10, 200 + i * 26, t, size=13, mono=True, color="#1d4ed8")
    f.wire([(1000, 240), (1040, 240), (1040, 350)], INK, 2)
    f.wire([(1000, 400), (1040, 400), (1040, 360)], INK, 2)
    f.lines(840, 520, ["On the screen: either layer, both (OR),", "or both by XOR: control bits 0-2 (section 3)."],
            size=12, gap=16, color=MUTED)
    f.text(1050, 362, "screen", size=12, weight="bold")
    f.save(os.path.join(OUT, "video-g-gfx-layers.svg"))


# ---------------------------------------------------------------------------------------------------------------
def window():
    f = Figure(1100, 560, "The screen with pixel line y highlighted, the Y register holding y, and the 64-byte window "
                          "7C00-7C3F drawn as a strip of bytes laid on that line, one byte enlarged with bit 7 as its "
                          "leftmost dot")
    f.title_block("Drawing through a window: the Y register picks the line",
                  "Write y to 7806, then the 64 bytes at 7C00-7C3F are that pixel line of the page CPAGE picks.")
    sx, sy, sw, sh = 300, 110, 768, 300      # the screen, 512 x 200 at 1.5 px a dot
    f.rect(sx, sy, sw, sh, stroke=INK, fill="#111827", sw=2, rx=4)
    y = 120
    ly = sy + y * 1.5
    f.rect(sx, ly - 2, sw, 5, stroke="#4ade80", fill="#4ade80", sw=0.5, rx=0)
    f.text(sx + sw - 8, sy + 20, "512 x 200 dots", size=12, anchor="end", color="#d1d5db")
    f.text(sx - 10, ly + 5, "y = 120", size=13, anchor="end", weight="bold", color=DATA)
    f.text(sx - 10, sy + 12, "y = 0", size=12, anchor="end", color=MUTED)
    f.text(sx - 10, sy + sh, "y = 199", size=12, anchor="end", color=MUTED)
    # the Y register
    f.chip(24, 160, 170, 74, "yreg", "IC10", "the Y register", "written at 7806", size=13)
    f.text(109, 258, "holds 120 (78 hex)", size=12.5, anchor="middle", weight="bold")
    f.wire([(194, 197), (212, 197), (212, ly), (230, ly)], DATA, 2)
    # the window strip under the screen, mapped up to the line
    wy = 450
    for n in range(64):
        x = sx + n * 12
        f.rect(x, wy, 12, 24, stroke="#7e22ce", fill="#f3e8ff" if n != 5 else "#c084fc", sw=0.8, rx=0)
    f.text(sx, wy - 8, "7C00", size=11.5, mono=True)
    f.text(sx + sw, wy - 8, "7C3F", size=11.5, mono=True, anchor="end")
    f.text(sx - 10, wy + 17, "the window", size=13, anchor="end", weight="bold", color="#7e22ce")
    f.path("M%g,%g L%g,%g M%g,%g L%g,%g" % (sx, wy, sx, ly + 3, sx + sw, wy, sx + sw, ly + 3), "#7e22ce", 1,
           dash="4 4")
    # byte 5 enlarged: dots 40-47
    bx = sx + 5 * 12
    f.path("M%g,%g L%g,%g M%g,%g L%g,%g" % (bx, wy + 24, 300, 506, bx + 12, wy + 24, 540, 506), "#7e22ce", 1)
    for k in range(8):
        on = k in (1, 2)
        f.rect(300 + k * 30, 506, 28, 28, stroke=INK, fill="#15803d" if on else "#ffffff", sw=1.2, rx=2)
        f.text(314 + k * 30, 552, str(7 - k), size=11, anchor="middle", color=MUTED)
    f.lines(560, 520, ["7C05 = 60 hex: dots 41 and 42 of line 120 lit.",
                       "Bit 7 is the leftmost of the byte's eight dots."], size=12.5, gap=18)
    f.lines(24, 300, ["To set dot (x, y):", "write y to 7806,", "read 7C00 + x/8,", "OR in 80 >> (x mod 8),",
                      "write it back."], size=12.5, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "video-g-gfx-window.svg"))


# ---------------------------------------------------------------------------------------------------------------
def slots():
    f = Figure(1100, 590, "One character time as eight dot clocks, counts 8 to 15: the CPU's half at counts 8-11 and "
                          "the display's at 12-15; NMUX switching the multiplexers between the two addresses; WEPH; "
                          "and the RAM's write pulse -WE at counts 9-10 when a write is waiting")
    f.title_block("One RAM, two users: the halves of a character time",
                  "Eight dot clocks of 83 ns each (12 MHz), the counts of TEXT's character counter. High is up.")
    t = Timing(f, 24, 160, 96, row_h=54, name_w=200)
    t.steps(8, ["count %d" % c for c in range(8, 16)], 150, 490)
    f.rect(t.X(0), 100, t.X(4) - t.X(0), 16, stroke="#15803d", fill="#dcfce7", rx=3)
    f.text((t.X(0) + t.X(4)) / 2, 112, "the CPU's half", size=12, anchor="middle", weight="bold", color="#15803d")
    f.rect(t.X(4), 100, t.X(8) - t.X(4), 16, stroke="#a16207", fill="#fef08a", rx=3)
    f.text((t.X(4) + t.X(8)) / 2, 112, "the display's half", size=12, anchor="middle", weight="bold", color="#a16207")
    t.signal("QCR (TEXT)", [(0, 4, 0), (4, 8, 1)], CTRL)
    t.signal("NMUX", [(0, 4, 1), (4, 8, 0)], CTRL)
    _, hi, lo = t.signal("RAM address", [(0, 4, "bus"), (4, 8, "bus")], ADDR)
    f.text((t.X(0) + t.X(4)) / 2, (hi + lo) / 2 + 5, "CPAGE, Y, A0-A5", size=12, anchor="middle", color=ADDR)
    f.text((t.X(4) + t.X(8)) / 2, (hi + lo) / 2 + 5, "DPAGE, RA, MA", size=12, anchor="middle", color=ADDR)
    t.signal("WEPH (TEXT)", [(0, 1, 0), (1, 3, 1), (3, 5, 0), (5, 7, 1), (7, 8, 0)], CTRL)
    t.signal("-WE (a write waiting)", [(0, 1, 1), (1, 3, 0), (3, 8, 1)], CTRL)
    _, hi, lo = t.signal("RAM data", [(0, 4, "bus"), (4, 8, "bus")], DATA)
    f.text((t.X(0) + t.X(4)) / 2, (hi + lo) / 2 + 5, "the CPU's byte", size=12, anchor="middle", color=DATA)
    f.text((t.X(4) + t.X(8)) / 2, (hi + lo) / 2 + 5, "the display's byte", size=12, anchor="middle", color=DATA)
    # the latch points
    for x, lab in ((t.X(4), "IC6 latches the CPU's byte"), (t.X(8), "IC8 latches the display's byte")):
        f.path("M%g,%g L%g,%g" % (x, 150, x, 500), CTRL, 1.5, dash="3 3")
        f.text(x, 518, lab, size=12, anchor="end" if x == t.X(8) else "middle", weight="bold")
    f.text(24, 556, "-WE = NAND(WRQ, NMUX, WEPH, GWR): low at counts 9-10 (167 ns) only when a write to the window is "
           "waiting; IC7 drives the RAM only then.", size=12, color=MUTED)
    f.text(24, 576, "IC8 takes the display's byte at the next character clock, as the count goes from 15 to 8.",
           size=12, color=MUTED)
    f.save(os.path.join(OUT, "video-g-gfx-slots.svg"))


def render():
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "video-g-gfx-areas.png", turn=True,
                    frame=A.board_frame_scan)


def main():
    os.makedirs(OUT, exist_ok=True)
    two_layers()
    window()
    slots()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
