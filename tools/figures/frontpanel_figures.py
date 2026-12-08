# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/front-panel-intro.md: the front panel Rev A (ordered 2026-12-02, not built), drawn for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/frontpanel_figures.py    writes docs/manual/images/front-panel-*.svg and the tinted render

The style is cardfig.py's. Every fact drawn here is from the Rev A board and netlist (hardware/front-panel/kicad/rev-a:
front-panel-rev-a.kicad_pcb, reports/netlist.net), its DESIGN.md ("The cable, and which way round the boards stand"),
tools/s5panel.py (the ribbon, pin for pin) and CPU Rev D's netlist: SW1-SW8 join SWn to RN2 (1k, common +5 V) when up,
open when down; the IO panel's toggles throw +5 V or ground, RN3 10k pulls SWn down; U7A-C invert -RESET, -PAUSE,
-DMAIN; U8A = NAND(RESET_H, PAUSE_H, +5 V) presets U9A, U8B = NAND(RESET_H, DMAIN_H, PAUSE_N) clears it, LED14 on its
-Q; on the CPU card U5D = NAND(RST_H, PAUSE_H) presets U8A, U6B = NAND(RST_H, DMAIN_H, WAIT, +5 V) clears it.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from cardfig import Figure, name_areas, AREA, RENDER, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                              # noqa: E402
import s5panel                                                                        # noqa: E402

for k, area, line in (("blue", ("#1d4ed8", "#dbeafe"), "#60a5fa"), ("sky", ("#0369a1", "#e0f2fe"), "#7dd3fc"),
                      ("green", ("#15803d", "#dcfce7"), "#4ade80"), ("red", ("#b91c1c", "#fee2e2"), "#f87171"),
                      ("darkred", ("#7f1d1d", "#fecaca"), "#dc2626")):
    AREA.setdefault(k, area); RENDER.setdefault(k, line); A.RENDER_LINE.setdefault(k, line)
name_areas(adr="yellow", dat="blue", bits="sky", tog="green", elf="red", btn="darkred", stat="off", rib="grey")

REPO = A.REPO
OUT = A.OUT
REV_A = os.path.join(REPO, "hardware", "front-panel", "kicad", "rev-a")
PCB = os.path.join(REV_A, "front-panel-rev-a.kicad_pcb")
RENDER_PNG = os.path.join(REV_A, "front-panel-rev-a-populated-render-top.png")

GROUPS = {
    "adr": ["U1", "U2", "U3", "U4"],
    "dat": ["U5", "U6"],
    "bits": ["LED%d" % i for i in range(1, 9)] + ["RN1"],
    "tog": ["SW%d" % i for i in range(1, 9)] + ["RN2"],
    "elf": ["SW9", "SW10", "SW11"],
    "btn": ["SW12", "R7", "C1", "U10"],
    "stat": ["LED%d" % i for i in range(9, 15)] + ["R%d" % i for i in range(1, 7)] + ["U7", "U8", "U9"],
    "rib": ["J1"],
}
TAG = {"U1": "U1", "U2": "U2", "U3": "U3", "U4": "U4", "U5": "U5", "U6": "U6", "RN1": "RN1", "RN2": "RN2",
       "SW9": "SW9", "SW10": "SW10", "SW11": "SW11", "SW12": "SW12", "U7": "U7\n74HCT14", "U8": "U8\n74HCT10",
       "U9": "U9\n74HCT74", "U10": "U10\n74HC03", "J1": "J1 (on the back)"}
NO_TAG = ({"LED%d" % i for i in range(1, 15)} | {"R%d" % i for i in range(1, 8)} | {"SW%d" % i for i in range(1, 9)})
KEY = [("adr", "ADDRESS: four hex displays, A15-A0"),
       ("dat", "DATA: two hex displays, the IO panel's output port"),
       ("bits", "the eight bit LEDs and their resistors"),
       ("tog", "the eight data toggles and their 1k resistors"),
       ("elf", "RUN/RESET, LOAD and INPUT"),
       ("btn", "the RESET button, its debounce and two open-drain gates"),
       ("stat", "the six status LEDs and their gates, with the copy of LOADED"),
       ("rib", "J1, the ribbon header, on the back")]
NOTE = ["Drawn from the board layout, seen from the front as the panel hangs in a case. The bypass capacitors",
        "(C2-C12) are not tinted; the six displays are filled solid so that their colours read true over the red",
        "LEDs. U7 serves two areas: its gate D squares up the RESET button's debounce."]


# ---------------------------------------------------------------------------------------------------------------
def in_the_case():
    f = Figure(1100, 600, "A case seen from the side: the bus board lying flat, cards standing in it with the IO panel "
                          "in slot 1, and the front panel upright at the power end, the ribbon between them")
    f.title_block("Where the front panel sits: at the front of a case",
                  "Seen from the side, not to scale. How the panel is held in a case is not decided.")
    base = 500
    f.rect(260, base, 760, 10, stroke=INK, fill="#3f6212", rx=1)
    f.text(640, base + 32, "the bus board, lying flat (power end at the left)", size=12, anchor="middle", color=MUTED)
    # the cards: the IO panel in slot 1, the others after it
    xs = [360, 460, 560, 660, 760]
    for i, x in enumerate(xs):
        h = 360 if i == 0 else 230
        f.rect(x - 6, base - 22, 12, 22, stroke=INK, fill="#111827", rx=1)
        f.rect(x - 3, base - 22 - h, 6, h + 14, stroke=INK, fill="#15803d", rx=1)
        for dy in (40, 110, 180):
            if dy < h - 30:
                f.rect(x - 3 - 30, base - 22 - h + dy, 30, 40, stroke="#4b5563", fill="#d1d5db", rx=2)
        f.text(x, base + 52 + (0 if i else 0), "IO panel" if i == 0 else "card", size=12, anchor="middle",
               weight="bold" if i == 0 else "normal", color=INK if i == 0 else MUTED)
    # the IO panel's J3 at its top edge
    f.area(xs[0] - 12, base - 22 - 360 - 14, 24, 16, "rib", rx=2)
    f.text(xs[0] + 20, base - 22 - 360 - 2, "J3", size=12, weight="bold")
    # the front panel, upright, facing left (outwards)
    px, ptop, ph = 140, 180, 180
    f.rect(px - 3, ptop, 6, ph, stroke=INK, fill="#15803d", rx=1)
    for dy, w in ((20, 16), (70, 22), (120, 14)):
        f.rect(px - 3 - w, ptop + dy, w, 30, stroke="#4b5563", fill="#d1d5db", rx=2)
    f.area(px + 3, ptop + ph - 26, 16, 22, "rib", rx=2)
    f.text(px + 24, ptop + ph - 8, "J1", size=12, weight="bold")
    f.lines(px - 60, ptop + ph + 30, ["the front panel:", "its displays, LEDs and", "switches face out"],
            size=12, gap=16)
    f.text(24, 470, "the front", size=12, color=MUTED); f.text(24, 486, "of the case", size=12, color=MUTED)
    f.path("M%g,%g L%g,%g" % (60, 150, 60, 450), MUTED, 1.5, dash="6 5")
    # the ribbon: up over the IO panel's top edge, forward, down behind the panel into J1
    f.path("M%g,%g C%g,%g %g,%g %g,%g L%g,%g C%g,%g %g,%g %g,%g" % (
        xs[0], base - 22 - 374, xs[0], 80, xs[0] - 40, 80, xs[0] - 90, 80, px + 80, 80, px + 40, 80, px + 40, 130,
        px + 19, ptop + ph - 15), "#6b7280", 5)
    f.text(400, 96, "the 50-way ribbon, pin 1 to pin 1", size=13, anchor="start", weight="bold")
    f.lines(560, 150, ["The IO panel's parts face the power end, and so the back of the",
                       "front panel: the ribbon then lies without a twist, pin 1 at the",
                       "left on both boards seen from the front (the design notes).",
                       "At the other end of the bus board it would need a fold.",
                       "Allow about 20 mm behind the panel for the socket and the bend."],
            size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "front-panel-in-the-case.svg"))


# ---------------------------------------------------------------------------------------------------------------
GROUP_COLOUR = {"supply": ("#b91c1c", "#fee2e2", "+5 V"), "ground": ("#374151", "#e5e7eb", "ground"),
                "address display": (ADDR, "#dbeafe", "address ADR15-ADR0, to the panel"),
                "bit LED and data display": (DATA, "#dcfce7", "output OUT7-OUT0, to the panel"),
                "data toggle": ("#0f766e", "#ccfbf1", "toggles SW7-SW0, to the IO panel"),
                "led": ("#c2410c", "#ffedd5", "LED drives, sunk by the IO panel"),
                "input": ("#be185d", "#fce7f3", "INPUT button"),
                "bus": ("#6d28d9", "#ede9fe", "the bus lines, open collector")}


def kind(p, what):
    if what.startswith("bus line"): return "bus"
    if what.startswith("INPUT"): return "input"
    if "LED" in what and p in (39, 40): return "led"
    return what


def ribbon():
    f = Figure(1100, 470, "J1, the front panel's 50-pin ribbon header, seen from the back of the panel: two rows of 25, "
                          "each pin coloured by its group and named, pin 1 at the right")
    f.title_block("The ribbon, pin by pin",
                  "J1 seen from the back of the panel: the odd row on top, pin 1 at the right (the IO panel's J3 is the same).")
    w, x_right, y_odd, y_even = 40, 1040, 150, 250
    for p, _, name, what in s5panel.RIBBON:
        k = kind(p, what)
        stroke, fill, _ = GROUP_COLOUR[k]
        col = (p - 1) // 2
        x = x_right - col * w
        y = y_odd if p % 2 else y_even
        f.rect(x - 18, y - 30, 36, 60, stroke=stroke, fill=fill, sw=2 if p != 1 else 3.5, rx=4)
        f.text(x, y - 12, str(p), size=12, anchor="middle", weight="bold", color=stroke)
        short = {"+5V": "+5V", "GND": "GND", "Q_LED_L": "Q", "ROM_LED_L": "ROM", "INPUT_L": "INP",
                 "-RESET": "RES", "-PAUSE": "PAU", "-DMAIN": "DMA"}.get(name, name.replace("ADR", "A"))
        f.text(x, y + 12, short, size=10 if len(short) > 3 else 10.5, anchor="middle", mono=True)
    f.text(x_right + 2, y_odd - 50, "pin 1", size=12, anchor="middle", weight="bold")
    f.path("M%g,%g l-6,-10 l12,0 z" % (x_right, y_odd - 34), INK, 1, fill=INK)
    f.text(x_right - 24 * w, y_odd - 50, "pin 49", size=12, anchor="middle", color=MUTED)
    f.text(x_right - 12 * w, y_even + 50, "the key slot is on the odd row's side", size=12, anchor="middle", color=MUTED)
    items = list(GROUP_COLOUR.values())
    for i, (stroke, fill, lab) in enumerate(items):
        x, y = 40 + (i % 4) * 260, 360 + (i // 4) * 34
        f.rect(x, y - 13, 22, 16, stroke=stroke, fill=fill, rx=3)
        f.text(x + 30, y, lab, size=12)
    f.text(40, 450, "Short names: An = ADRn; RES, PAU, DMA = -RESET, -PAUSE, -DMAIN; "
           "Q, ROM = the two LED drives; INP = INPUT.", size=12, color=MUTED)
    f.save(os.path.join(OUT, "front-panel-ribbon.svg"))


# ---------------------------------------------------------------------------------------------------------------
def toggles():
    f = Figure(1100, 470, "One data line SWn with two toggles on it: the front panel's, to +5 V through 1k, and the IO "
                          "panel's, to +5 V or ground directly, with the IO panel's 10k pull-down; and what the line reads")
    f.title_block("Two toggles on one data line",
                  "The front panel's toggle reaches the line through 1k, so the IO panel's own toggle, if fitted, always wins.")
    ly = 250
    f.path("M120,%g L700,%g" % (ly, ly), INK, 3)
    f.text(700, ly - 10, "SWn, to the IO panel's input buffer", size=14, anchor="end", weight="bold")
    # the front panel's toggle: +5 V -> RN2 1k -> switch -> line (up), open (down)
    fx = 220
    f.text(fx, 112, "front panel: its toggle (up = 1)", size=13, anchor="middle", weight="bold")
    f.text(fx, 140, "+5 V", size=12, anchor="middle", weight="bold", color=CTRL)
    f.wire([(fx, 146), (fx, 158)], CTRL, 2, arrow=None)
    f.path("M%g,158 l0,4 l-8,4 l16,6 l-16,6 l16,6 l-8,4 l0,4" % fx, INK, 1.8)
    f.text(fx + 14, 178, "1k (RN2)", size=12)
    f.dot(fx, 192, INK, 3); f.path("M%g,192 L%g,222" % (fx, fx), INK, 2.5); f.dot(fx, 222, INK, 3)
    f.text(fx - 10, 212, "up: closed (drawn)", size=11, anchor="end", color=MUTED)
    f.text(fx - 10, 226, "down: open", size=11, anchor="end", color=MUTED)
    f.wire([(fx, 222), (fx, ly)], INK, 2, arrow=None); f.dot(fx, ly, INK)
    # the IO panel's toggle: +5 V or ground straight to the line
    ix = 440
    f.text(ix, 112, "IO panel: its own toggle", size=13, anchor="middle", weight="bold")
    f.text(ix - 30, 140, "+5 V", size=12, anchor="middle", weight="bold", color=CTRL)
    f.wire([(ix - 30, 146), (ix - 30, 190)], CTRL, 2, arrow=None); f.dot(ix - 30, 190, INK, 3)
    f.dot(ix + 30, 190, INK, 3)
    f.wire([(ix + 30, 190), (ix + 30, 160)], INK, 2, arrow=None)
    f.path("M%g,160 l-10,0 M%g,154 l20,0" % (ix + 35, ix + 20), INK, 2)
    f.text(ix + 46, 160, "ground", size=12)
    f.path("M%g,226 L%g,192" % (ix, ix - 26), INK, 2); f.dot(ix, 226, INK, 3)
    f.wire([(ix, 226), (ix, ly)], INK, 2, arrow=None); f.dot(ix, ly, INK)
    f.text(ix, 290, "(if fitted)", size=12, anchor="middle", color=MUTED)
    # the IO panel's pull-down
    dx = 600
    f.wire([(dx, ly), (dx, ly + 24)], INK, 2, arrow=None); f.dot(dx, ly, INK)
    f.path("M%g,%g l0,4 l-8,4 l16,6 l-16,6 l16,6 l-8,4 l0,4" % (dx, ly + 24), INK, 1.8)
    f.wire([(dx, ly + 58), (dx, ly + 76)], INK, 2, arrow=None)
    f.path("M%g,%g l24,0 M%g,%g l14,0" % (dx - 12, ly + 76, dx - 7, ly + 82), INK, 2)
    f.text(dx + 16, ly + 46, "10k (RN3, on the IO panel)", size=12)
    # the table
    tx, ty = 760, 120
    rows = [("front panel", "IO panel", "SWn reads"),
            ("up", "not fitted", "1"), ("down", "not fitted", "0 (the 10k)"),
            ("either", "up", "1"), ("either", "down", "0"),
            ("up", "down", "0; 5 mA in the 1k")]
    for i, r in enumerate(rows):
        y = ty + i * 30
        for j, c in enumerate(r):
            f.text(tx + j * 108, y, c, size=12.5, weight="bold" if i == 0 else "normal")
        if i == 0:
            f.path("M%g,%g L%g,%g" % (tx, y + 9, tx + 320, y + 9), MUTED, 1)
    f.lines(40, 400, ["Without the 1k, the front panel's toggle up against the IO panel's toggle down would join +5 V to "
                      "ground. With it, 5 V across 1k is 5 mA, and the IO panel's toggle wins.",
                      "The plan is still to leave the IO panel's own data toggles out when it is used with a front panel."],
            size=12, gap=18, color=MUTED)
    f.save(os.path.join(OUT, "front-panel-toggles.svg"))


# ---------------------------------------------------------------------------------------------------------------
def loaded_copy():
    f = Figure(1100, 540, "The CPU card's LOADED flag and the front panel's copy: the same three bus lines into the same "
                          "two gates on each board, each driving its own flip-flop")
    f.title_block("START FROM RAM: a copy of the CPU card's LOADED flag",
                  "Both boards read the same three bus lines and work out the same two states, so their flip-flops agree.")
    lines = [("-RESET", 104), ("-PAUSE", 122), ("-DMAIN", 140)]
    for name, y in lines:
        f.path("M30,%g L1070,%g" % (y, y), CTRL, 2.5)
        f.text(550, y - 4, name, size=12, anchor="middle", weight="bold", color=CTRL)
    f.text(1070, 92, "the bus, and the ribbon", size=12, anchor="end", color=MUTED)
    for x0, title, gl, gb, ff, sub in [(40, "CPU card Rev D", "CPU U5D", "CPU U6B", "CPU U8A", "its LED: RAM (START FROM RAM)"),
                                       (690, "front panel", "panel U8A", "panel U8B", "panel U9A", "its LED: START FROM RAM (LED14)")]:
        f.chip(x0, 190, 170, 74, "off", gl, "LOAD mode", "-RESET and -PAUSE low", size=13)
        f.chip(x0 + 200, 190, 170, 74, "off", gb, "boot reset", "-RESET, -DMAIN low, -PAUSE high", size=12)
        for gx, used in ((x0, ("-RESET", "-PAUSE")), (x0 + 200, ("-RESET", "-PAUSE", "-DMAIN"))):
            for k, (name, y) in enumerate(lines):
                if name in used:
                    xx = gx + 50 + k * 35
                    f.dot(xx, y, CTRL, 3.5)
                    f.wire([(xx, y), (xx, 190)], CTRL, 1.5)
        f.rect(x0 + 110, 340, 150, 70, stroke=INK, fill="#fef9c3", sw=2, rx=6)
        f.text(x0 + 185, 370, ff, size=14, anchor="middle", weight="bold")
        f.text(x0 + 185, 392, "LOADED", size=13, anchor="middle")
        f.wire([(x0 + 85, 264), (x0 + 85, 300), (x0 + 150, 300), (x0 + 150, 340)], INK, 2)
        f.text(x0 + 92, 290, "set", size=12)
        f.wire([(x0 + 285, 264), (x0 + 285, 300), (x0 + 220, 300), (x0 + 220, 340)], INK, 2)
        f.text(x0 + 292, 290, "clear", size=12)
        f.text(x0 + 185, 440, title, size=16, anchor="middle", weight="bold")
        f.text(x0 + 185, 462, sub, size=12, anchor="middle", color=MUTED)
    f.wire([(470, 375), (630, 375)], INK, 1.5, arrow="both")
    f.text(550, 365, "same inputs,", size=13, anchor="middle", weight="bold")
    f.text(550, 400, "same state", size=13, anchor="middle", weight="bold")
    f.lines(40, 490, ["Power-on is itself a boot reset (the CPU card makes one), so both flip-flops start clear. The gates' "
                      "part numbers differ",
                      "(U8A is the flip-flop on the CPU card, a gate on the panel); their logic is the same. The inverters "
                      "on each board's inputs are left out."], size=12, gap=16, color=MUTED)
    f.save(os.path.join(OUT, "front-panel-loaded.svg"))


def render():
    A.tinted_render(PCB, RENDER_PNG, GROUPS, TAG, NO_TAG, KEY, NOTE, "front-panel-areas.png", turn=False,
                    solid=("U1", "U2", "U3", "U4", "U5", "U6"))


def main():
    os.makedirs(OUT, exist_ok=True)
    in_the_case()
    ribbon()
    toggles()
    loaded_copy()
    render()
    print("written to", OUT)


if __name__ == "__main__":
    main()
