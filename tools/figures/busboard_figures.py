# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/bus-board-rev-d-intro.md: the bus board Rev D (ordered 2026-12-02, not built), drawn for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/busboard_figures.py    writes docs/manual/images/bus-board-d-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from the Rev D board and netlist (hardware/bus/kicad/rev-d:
s5bus-d.kicad_pcb, reports/netlist.net) and its README.md: the slots' centres at x = 46.0 + 25.4 k mm (k = 0..6) and
230.15 mm (slot 8, 31.75 mm from slot 7); positions from tools/s5bus.py (POS of gen/netlist.py: GND 1 ... +5V 30, -EF1
31, -EF2 32, -EF3 33, -DMAIN 34, SC0 35, -PAUSE 36); J9 pin 1 -> D2 (anode 2, cathode 1) -> C10 + and U1 pin 1; U1 pin 3
-> JP1 pin 1 (REG); J10 pin 1 -> JP1 pin 3 (EXT); JP1 pin 2 -> SW1 common (pin 2); SW1 pin 3 -> +5V, with C1, R1 and D1.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cardfig import Figure, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                              # noqa: E402
import s5bus                                                                          # noqa: E402

# colours this page needs beyond the shared palette: red and a lighter red for power, green for the resistors
for k, area, line in (("red", ("#b91c1c", "#fee2e2"), "#f87171"), ("rose", ("#e11d48", "#fff1f2"), "#fda4af"),
                      ("green", ("#15803d", "#dcfce7"), "#4ade80")):
    AREA.setdefault(k, area); RENDER.setdefault(k, line); A.RENDER_LINE.setdefault(k, line)
# the shared pale grey reads as white on the render: this page's render takes it stronger
A.RENDER_LINE["grey"] = "#9ca3af"
name_areas(pin="red", ext="rose", sel="orange", slots="grey", pulls="green")

REPO = A.REPO
OUT = A.OUT
REV_D = os.path.join(REPO, "hardware", "bus", "kicad", "rev-d")
PCB = os.path.join(REV_D, "s5bus-d.kicad_pcb")
RENDER_PNG = os.path.join(REV_D, "s5bus-d-populated-render-top.png")

SLOT_X = [46.0 + 25.4 * k for k in range(7)] + [230.15]           # mm, the sockets' centres
BOARD_W, BOARD_H = 244.35, 116.0

GROUPS = {
    "pin": ["J9", "D2", "C10", "U1"],
    "ext": ["J10"],
    "sel": ["JP1", "SW1", "C1", "D1", "R1"],
    "slots": ["J%d" % i for i in range(1, 9)] + ["C%d" % i for i in range(2, 10)],
    "pulls": ["RN1", "RN2", "RN3", "RN4"],
}
TAG = {"J9": "J9", "U1": "U1", "J10": "J10", "JP1": "JP1", "SW1": "SW1", "RN1": "RN1", "RN2": "RN2",
       "RN3": "RN3", "RN4": "RN4"}
TAG.update({"C%d" % i: "C%d" % i for i in range(2, 10)})
NO_TAG = {"D2", "C10", "C1", "D1", "R1"} | {"J%d" % i for i in range(1, 9)}
KEY = [("pin", "power in: barrel jack J9, diode D2, C10, regulator U1"),
       ("ext", "or an outside 5 V supply: screw terminals J10"),
       ("sel", "the choice and the switch: JP1 5V SOURCE, SW1 POWER, C1, the PWR LED"),
       ("slots", "the eight slots J1-J8, each with its 0.1 µF capacitor"),
       ("pulls", "the pull resistors RN1-RN4 (10k packs)")]
NOTE = ["Drawn from the board layout, seen from above as the board lies in the machine; the eight mounting holes",
        "are not tinted. The slots' names and their lines are printed on the board beside each socket."]


# ---------------------------------------------------------------------------------------------------------------
def in_the_machine():
    k = 3.9                                   # px per mm
    x0, base = 60, 470                        # the board's left edge, the top of the board
    X = lambda mm: x0 + mm * k
    f = Figure(1100, 590, "The machine seen from its front edge: the bus board lying flat, a card standing in each slot "
                          "with its parts facing the power end, and an adapter plugged in at the left")
    f.title_block("The bus board in the machine, seen from the front edge",
                  "The board lies flat; each card stands in a slot, its parts facing left, towards the power end.")
    # the board and its sockets
    f.rect(X(0), base, BOARD_W * k, 6.4, stroke=INK, fill="#3f6212", rx=1)
    for i, sx in enumerate(SLOT_X):
        f.rect(X(sx) - 5, base - 33, 10, 33, stroke=INK, fill="#111827", rx=1)          # the socket, 8.5 mm tall
        # the card: 1.6 mm board, its parts on the left (component) side
        ch = 300
        f.rect(X(sx) - 3, base - 33 - ch, 6, ch + 20, stroke=INK, fill="#15803d", rx=1)
        for j, (dy, h, d) in enumerate([(40, 46, 9), (110, 60, 7), (196, 40, 12), (250, 30, 5)]):
            f.rect(X(sx) - 3 - d * k, base - 33 - ch + dy, d * k, h, stroke="#4b5563", fill="#d1d5db", rx=2)
        f.text(X(sx), base + 30, "slot %d" % (i + 1), size=12, anchor="middle", color=MUTED)
    f.text(X(SLOT_X[3]), base - 33 - 300 - 8, "a card in each slot (their heights differ: drawn alike here)", size=13,
           anchor="middle", color=MUTED)
    # the power section, seen from the front edge: J9, U1, SW1 and C1 overlap along the board (they stand one behind
    # another), each drawn at its place and width along the board; heights about 10-11 mm
    for x_a, x_b, h, kind, name, ly in ((2.7, 14.5, 11, "pin", "J9", 90), (7.2, 14.8, 10.2, "pin", "U1", 120),
                                        (10.9, 19.5, 10, "sel", "SW1", 150), (16.85, 23.15, 11, "sel", "C1", 180)):
        f.rect(X(x_a), base - h * k, (x_b - x_a) * k, h * k, stroke=AREA[{"pin": "red", "sel": "orange"}[kind]][0],
               fill="none", sw=1.6, rx=2)
        cx = X((x_a + x_b) / 2)
        f.path("M%g,%g L%g,%g" % (cx, base - h * k, cx, base - 11 * k - ly + 20), MUTED, 1)
        f.text(cx, base - 11 * k - ly + 14, name, size=12, anchor="middle", weight="bold")
    f.text(X(14), base + 30, "power", size=12, anchor="middle", color=MUTED)
    f.lines(10, 150, ["the power parts stand", "one behind another,", "all left of 23.7 mm:", "clear of slot 1's card"],
            size=11.5, gap=14, color=MUTED)
    f.wire([(8, base - 5.5 * k), (X(2.7), base - 5.5 * k)], CTRL, 4)
    f.lines(8, base - 5.5 * k - 50, ["a 7-15 V", "adapter"], size=12, gap=15, color=CTRL)
    # dimensions
    def dim(xa, xb, y, label):
        f.wire([(xa, y), (xb, y)], INK, 1.4, arrow="both")
        f.text((xa + xb) / 2, y - 8, label, size=12, anchor="middle")
    dim(X(SLOT_X[0]), X(SLOT_X[1]), 100, "25.4 mm (1.0 in)")
    dim(X(SLOT_X[6]), X(SLOT_X[7]), 100, "31.75 mm (1.25 in)")
    f.text(X(SLOT_X[3]) + 30, 100 - 8, "the other slots 25.4 mm too", size=12, anchor="middle", color=MUTED)
    f.lines(24, base + 62, ["Every card's parts face the power end (the arrow COMPONENT SIDE under each slot). With the "
                            "slots 25.4 mm apart, a card's parts have 21.3 mm before the next card;",
                            "slots 7 and 8 are 31.75 mm apart, so the card in slot 8 has 27.6 mm, for taller parts. The "
                            "board is 244.35 mm long and 116 mm deep, and has no chips on it."],
            size=12, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "bus-board-d-in-the-machine.svg"))


# ---------------------------------------------------------------------------------------------------------------
def slot():
    pos = s5bus.positions()
    rh, top = 15, 120
    Y = lambda p: top + (36 - p) * rh + rh / 2               # position 1 at the bottom
    f = Figure(1100, 740, "One slot of the bus board Rev D, positions 1 to 36 from the ground end, with a 30-pin card "
                          "and a 36-pin card in it")
    f.title_block("A slot, position by position",
                  "Seen from above, as in the render: position 1 (ground) at the bottom. A card stands over the positions it uses.")
    for n, (sx, title, cpins) in enumerate([(360, "a 30-pin card", 30), (820, "a 36-pin card", 36)]):
        f.text(sx, top - 40, title, size=15, anchor="middle", weight="bold")
        # the socket
        f.rect(sx - 8, top - 4, 16, 36 * rh + 8, stroke=INK, fill="#111827", rx=2)
        for p in range(1, 37):
            f.dot(sx, Y(p), "#facc15", 3)
        # the card seen from above: a strip over its positions, its parts on the left
        y_hi, y_lo = Y(cpins) - rh / 2 - 3, Y(1) + rh / 2 + 3
        f.rect(sx - 4, y_hi, 8, y_lo - y_hi, stroke="#14532d", fill="#15803d", rx=1, opacity=0.55)
        f.rect(sx - 84, y_hi + 30, 56, y_lo - y_hi - 60, stroke="#4b5563", fill="#d1d5db", rx=4, opacity=0.8)
        f.text(sx - 56, (y_hi + y_lo) / 2, "parts", size=12, anchor="middle", color=MUTED, rotate=-90)
        # the silkscreen bracket round 1-30, the triangle at the +5 V end
        bx = sx - 18
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g" % (bx + 4, Y(30) - rh / 2, bx, Y(30) - rh / 2, bx, Y(1) + rh / 2,
                                                bx + 4, Y(1) + rh / 2), INK, 1.6)
        f.path("M%g,%g L%g,%g L%g,%g z" % (bx - 6, Y(30) - rh / 2 - 2, bx + 6, Y(30) - rh / 2 - 2, bx,
                                           Y(30) - rh / 2 - 12), INK, 1, fill=INK)
        # names
        for p in range(1, 37):
            name = pos[p]
            col = MUTED if p > cpins else INK
            f.text(sx + 18, Y(p) + 4, "%2d  %s" % (p, name), size=11, mono=True, color=col)
        if cpins == 30:
            f.lines(sx - 150, Y(33), ["31-36 stay empty"], size=12, color=MUTED)
            f.lines(sx - 230, Y(8), ["flush with the", "ground end: its", "pin 30 (GND) on", "position 1, its",
                                      "pin 1 (+5 V) on", "position 30"], size=12, gap=16)
        else:
            f.lines(sx - 210, Y(8), ["fills the slot:", "positions 1-36"], size=12, gap=16)
    f.lines(24, top + 36 * rh + 40, ["The bracket round positions 1-30 and its triangle at the +5 V end are printed beside "
                                     "every slot, for a 30-pin card. A card's parts face the power end (left here).",
                                     "Each position is one bus line, joined to the same position of every other slot by one "
                                     "straight track."], size=12, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "bus-board-d-slot.svg"))


# ---------------------------------------------------------------------------------------------------------------
def power():
    f = Figure(1100, 500, "The bus board Rev D's power path: barrel jack, diode and regulator to JP1's REG pin; screw "
                          "terminals to its EXT pin; JP1's middle pin through the switch to every slot")
    f.title_block("Power: two sources, one shunt, one switch",
                  "Top to bottom as on the board. The shunt on JP1 picks REG or EXT; the switch then feeds every slot's +5 V.")
    y1, y2 = 150, 300
    f.text(40, y1 - 52, "7-15 V adapter", size=13, color=MUTED)
    f.wire([(40, y1), (100, y1)], CTRL, 3)
    f.chip(100, y1 - 35, 120, 70, "pin", "J9", "barrel jack", "centre +")
    f.chip(270, y1 - 35, 120, 70, "pin", "D2", "SB540", "Schottky diode")
    f.chip(440, y1 - 35, 140, 70, "pin", "U1", "TSR 3-2450N", "5 V, 3 A")
    f.chip(380, y1 + 55, 100, 46, "pin", "C10", "47 µF", None, size=13)
    f.wire([(220, y1), (270, y1)], CTRL, 3); f.wire([(390, y1), (440, y1)], CTRL, 3)
    f.wire([(415, y1), (415, y1 + 55)], CTRL, 2, arrow=None); f.dot(415, y1, CTRL)
    f.chip(100, y2 - 35, 120, 70, "ext", "J10", "screw terminals", "regulated 5 V")
    f.text(40, y2 - 52, "outside 5 V supply", size=13, color=MUTED)
    f.wire([(40, y2), (100, y2)], CTRL, 3)
    # JP1, three pins upright: 1 REG at the top, 2 the middle, 3 EXT
    jx, jy = 650, 180
    f.area(jx, jy, 100, 110, "sel", rx=4)
    f.text(jx + 50, jy - 12, "JP1 5V SOURCE", size=13, anchor="middle", weight="bold")
    for i, lab in enumerate(["1 REG", "2", "3 EXT"]):
        cy = jy + 20 + i * 35
        f.circle(jx + 24, cy, 6, stroke="#b45309", fill="#facc15")
        if lab == "2":
            f.text(jx + 8, cy + 4, lab, size=12, mono=True, anchor="middle")
        else:
            f.text(jx + 38, cy + 4, lab, size=12, mono=True)
    f.wire([(580, y1), (620, y1), (620, jy + 20), (jx + 18, jy + 20)], CTRL, 3)
    f.wire([(220, y2), (620, y2), (620, jy + 90), (jx + 18, jy + 90)], CTRL, 3)
    f.chip(790, jy + 20, 110, 70, "sel", "SW1", "POWER", "toggle")
    f.wire([(jx + 30, jy + 55), (790, jy + 55)], CTRL, 3)
    f.wire([(900, jy + 55), (1060, jy + 55)], CTRL, 4)
    f.text(1060, jy + 40, "+5 V of every slot", size=13, anchor="end", weight="bold", color=CTRL)
    f.chip(930, jy + 100, 70, 46, "sel", "C1", "220 µF", None, size=13)
    f.chip(1010, jy + 100, 74, 46, "sel", "D1 PWR", "R1 470", None, size=12)
    f.wire([(965, jy + 55), (965, jy + 100)], CTRL, 2, arrow=None); f.dot(965, jy + 55, CTRL)
    f.wire([(1047, jy + 55), (1047, jy + 100)], CTRL, 2, arrow=None); f.dot(1047, jy + 55, CTRL)
    # the two settings
    for n, (lab, on) in enumerate([("shunt on REG (pins 1-2): from the adapter", (0, 1)),
                                   ("shunt on EXT (pins 2-3): from the outside supply", (1, 2))]):
        x, y = 60 + n * 520, 400
        f.rect(x, y - 24, 30, 92, stroke=INK, fill="#f3f4f6", rx=3)
        f.rect(x + 4, y - 18 + on[0] * 28, 22, 44, stroke=INK, fill="#1f2937", rx=4)
        for i in range(3):
            f.circle(x + 15, y - 6 + i * 28, 5, stroke="#b45309", fill="#facc15")
        f.text(x + 44, y + 26, lab, size=13)
    f.text(60, 486, "No shunt: no power. One shunt cannot join the two supplies. Nothing protects J10: 5 V only, the "
           "right way round.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "bus-board-d-power.svg"))


# ---------------------------------------------------------------------------------------------------------------
def pullup():
    f = Figure(1100, 470, "An open-collector bus line with a 10k pull-up resistor and three cards that can each pull it "
                          "low; and the same line with no resistor, floating")
    f.title_block("Why a bus line needs a resistor",
                  "Each card's output is a switch to ground: it pulls the line low or lets it go. Something must hold it high the rest of the time.")
    for n, with_r in enumerate((True, False)):
        x0 = 40 + n * 540
        f.text(x0, 96, "Rev D: a 10k resistor (RN2)" if with_r else "The 2009 board: no resistor", size=15,
               weight="bold")
        ly = 250
        if with_r:
            f.text(x0 + 40, 130, "+5 V", size=13, weight="bold", color=CTRL)
            f.wire([(x0 + 52, 136), (x0 + 52, 160)], CTRL, 2, arrow=None)
            f.path("M%g,160 l0,6 l-8,4 l16,6 l-16,6 l16,6 l-16,6 l16,6 l-8,4 l0,6" % (x0 + 52), INK, 1.8)
            f.text(x0 + 70, 192, "10k", size=13)
            f.wire([(x0 + 52, 210), (x0 + 52, ly)], INK, 2, arrow=None); f.dot(x0 + 52, ly, INK)
        f.path("M%g,%g L%g,%g" % (x0, ly, x0 + 480, ly), INK, 3)
        f.text(x0 + 480, ly - 10, "-RESET (or -INT, -EF ...)", size=13, anchor="end", weight="bold")
        for i in range(3):
            cx = x0 + 150 + i * 120
            f.wire([(cx, ly), (cx, ly + 40)], INK, 2, arrow=None); f.dot(cx, ly, INK)
            f.path("M%g,%g L%g,%g" % (cx, ly + 40, cx + 16, ly + 66), INK, 2)       # the open switch
            f.dot(cx, ly + 40, INK, 3); f.dot(cx, ly + 70, INK, 3)
            f.wire([(cx, ly + 70), (cx, ly + 92)], INK, 2, arrow=None)
            f.path("M%g,%g l-12,0 M%g,%g l24,0 M%g,%g l14,0" % (cx + 12, ly + 92, cx - 12, ly + 92, cx - 7, ly + 98), INK, 2)
            f.text(cx, ly + 124, "a card's output", size=12, anchor="middle", color=MUTED)
        if with_r:
            f.lines(x0, ly + 160, ["Every card lets go: the resistor holds the line at 5 V (high, not asserted).",
                                   "One card pulls: the line goes low, and 0.5 mA flows through the 10k."],
                    size=12, gap=17)
        else:
            f.text(x0 + 70, ly - 30, "?", size=40, anchor="middle", weight="bold", color=CTRL)
            f.lines(x0, ly + 160, ["Every card lets go: nothing sets the level. The line floats, and a chip",
                                   "may read 0, 1 or something in between (in the 2026 tests, these lines read low)."],
                    size=12, gap=17)
    f.save(os.path.join(OUT, "bus-board-d-pullup.svg"))


def render():
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "bus-board-d-areas.png", turn=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_machine()
    slot()
    power()
    pullup()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
