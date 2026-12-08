# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/io-card-intro.md: the IO card Rev A (1861 video and keyboard), the card in the machine,
drawn for a builder or a hobbyist who has never seen System-5.

    python3 tools/figures/io_figures.py    writes docs/manual/images/io-*.svg and the tinted render

The style is cardfig.py's, with the CPU page's helpers. Every fact drawn here is from the Rev A board and netlist
(hardware/io-1861-keyboard/kicad/rev-a: io-1861-keyboard-rev-a.kicad_pcb, reports/netlist.net) and the PIC's
program (hardware/io-1861-keyboard/pic-ps2-firmware/keyboard.c: 9600 baud on RA0, output_b, RA2 high for 1 ms).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, name_areas, AREA, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                               # noqa: E402

# the areas: the keyboard lime, the PIC yellow, the port teal, the decode orange as on the other pages, the ribbon
# pink, the unused 1861 half brown, the bus and power grey
name_areas(base="grey", keyb="lime", pic="yellow", port="teal", decode="orange", n1861="brown", ribbon="pink")

REPO = A.REPO
OUT = A.OUT
REV_A = os.path.join(REPO, "hardware", "io-1861-keyboard", "kicad", "rev-a")
PCB = os.path.join(REV_A, "io-1861-keyboard-rev-a.kicad_pcb")
RENDER = os.path.join(REV_A, "io-1861-keyboard-rev-a-populated-render-top.png")

GROUPS = {
    "base": ["U$2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "LED1", "R1"],
    "keyb": ["X1", "U$5", "U$6", "LED5", "R5"],
    "pic": ["IC1", "Q1", "C1", "C2", "LED3", "R2"],
    "port": ["U$1", "SV1", "LED2", "R3"],
    "decode": ["IC12", "SV2", "IC11"],
    "n1861": ["U$3", "IC13", "IC14", "IC15", "IC16", "IC2", "SV6", "R13", "R14", "R15", "U$4", "LED4", "R4"],
    "ribbon": ["SV3"],
}
TAG = {"U$2": "U$2 bus", "X1": "X1 PS/2", "U$5": "U$5\nPAK-VI", "U$6": "U$6", "IC1": "IC1\nPIC16F84A", "Q1": "Q1",
       "U$1": "U$1\nCDP1852", "SV1": "SV1", "IC12": "IC12\n74ALS138", "SV2": "SV2", "IC11": "IC11\n74LS04",
       "U$3": "U$3 1861\n(empty)", "IC13": "IC13\n74LS32", "IC14": "IC14\n74LS00", "IC15": "IC15\n74LS00",
       "IC16": "IC16\n74LS02", "IC2": "IC2\n74LS74", "SV6": "SV6", "U$4": "RCA", "SV3": "SV3"}
NO_TAG = {"C%d" % i for i in range(1, 15)} | {"R%d" % i for i in (1, 2, 3, 4, 5, 13, 14, 15)} | \
         {"LED%d" % i for i in range(1, 6)}
KEY = [("keyb", "keyboard decoder: PS/2 socket, PAK-VI and its resonator"),
       ("pic", "serial to parallel: the PIC, its crystal"),
       ("port", "input port: the CDP1852, the flag jumper SV1"),
       ("decode", "port decode: 74ALS138, SV2, 74LS04"),
       ("n1861", "the 1861 half (not used): socket, gates, SV6, RCA jack"),
       ("ribbon", "the ribbon header to the CPU card"),
       ("base", "bus and power: the bus connector, bypass capacitors, the PWR LED")]
NOTE = ["Drawn from the board layout, with a part at every place. In the machine the 1861's",
        "socket U$3 is empty and SV6 has no jumper. The labels give the chips in the photo;",
        "the 2005 drawing has a 74LS138 at IC12, a 74S32 at IC13 and a PIC16F84 at IC1.",
        "IC11 has six inverters: one selects the 1852 (its colour here), four serve the 1861",
        "half, one is unused. Each LED is outlined in the colour of the area it reports on."]


# ---------------------------------------------------------------------------------------------------------------
def key_path():
    f = Figure(1100, 760, "The IO card's keyboard path: PS/2 socket, PAK-VI, PIC, CDP1852 and the bus, "
                          "with the key 1 followed through")
    f.title_block("How a key press reaches the 1802",
                  "Five steps, left to right, each in its area's colour, numbered as in the text. Below: the key 1 "
                  "followed through them.")
    # the stages, numbered as the steps of section 3
    stages = [("keyb", "X1", "PS/2 socket", "1. the keyboard"),
              ("keyb", "U$5", "PAK-VI", "2. scan code to byte"),
              ("pic", "IC1", "PIC16F84A", "3. serial to 8 wires"),
              ("port", "U$1", "CDP1852", "4. holds the byte"),
              ("base", "U$2", "the bus", "5. to the 1802")]
    w, h, gap, x0, y0 = 140, 96, 85, 30, 110
    for i, (kind, ref, part, role) in enumerate(stages):
        f.chip(x0 + i * (w + gap), y0, w, h, kind, ref, part, role)
    links = [("clock, data", "PS/2 wires"), ("TX to RA0", "9600 baud"), ("RB0-RB7", "and the strobe"),
             ("D0-D7", "and -SR")]
    for i, (s1, s2) in enumerate(links):
        xa = x0 + i * (w + gap) + w
        f.wire([(xa + 4, y0 + h / 2), (xa + gap - 4, y0 + h / 2)], INK, 2.5)
        f.text(xa + gap / 2, y0 + h / 2 - 14, s1, size=10, anchor="middle", color=INK)
        f.text(xa + gap / 2, y0 + h / 2 + 22, s2, size=10, anchor="middle", color=INK)

    # the key 1, followed through
    f.text(24, 268, "The key 1, followed through", size=16, weight="bold")
    NX, top, rh = 228, 290, 62           # name column, first row, row height
    BIT, S0 = 24, 330                    # 24 px a serial bit (104 µs); the start bit's left edge
    stop_end = S0 + 10 * BIT             # 570
    st0, st1 = stop_end + 8, stop_end + 8 + 230   # the strobe: RA2 high for 1 ms = 9.6 bits
    brk, inp, end = 860, 975, 1076
    rows = ["keyboard DATA (X1)", "serial line: PAK-VI TX", "PIC RB0-RB7", "PIC RA2: the strobe",
            "1852 -SR (the flag)", "bus D0-D7"]
    ys = [top + k * rh for k in range(len(rows))]
    for k, name in enumerate(rows):
        f.text(24, ys[k] + 26, name, size=13, weight="bold", color=CTRL if k in (1, 3, 4) else DATA if k in (2, 5) else INK)
    hi = lambda k: ys[k] + 8
    lo = lambda k: ys[k] + 38

    def band(k, a, b, s, c):
        y1, y2, e = hi(k), lo(k), 6
        f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g Z" % (a, (y1 + y2) / 2, a + e, y1, b - e, y1, b, (y1 + y2) / 2,
                                                                 b - e, y2, a + e, y2), c, 2, fill="#ffffff")
        f.text((a + b) / 2, (y1 + y2) / 2 + 4, s, size=11, anchor="middle", color=c, weight="bold")

    def flat(k, a, b, level, c):
        y = hi(k) if level else lo(k)
        f.path("M%g,%g L%g,%g" % (a, y, b, y), c, 2)

    # row 0: the scan code
    band(0, NX + 6, NX + 92, "16: key 1", INK)
    f.text(NX + 100, (hi(0) + lo(0)) / 2 + 4, "the key's scan code", size=10, color=MUTED)
    # row 1: the serial byte 31, bit 0 first
    bits = [0] + [(0x31 >> i) & 1 for i in range(8)] + [1]
    d = "M%g,%g L%g,%g" % (NX + 6, hi(1), S0, hi(1))
    level = 1
    for i, b in enumerate(bits):
        x = S0 + i * BIT
        if b != level:
            d += " L%g,%g" % (x, hi(1) if b else lo(1))
            level = b
        d += " L%g,%g" % (x + BIT, hi(1) if b else lo(1))
    d += " L%g,%g" % (end, hi(1))
    f.path(d, CTRL, 2)
    for i, b in enumerate(bits[1:9]):
        f.text(S0 + (i + 1) * BIT + BIT / 2, lo(1) + 16, str(b), size=11, anchor="middle", color=CTRL, mono=True,
               weight="bold")
    f.text(S0 + BIT, lo(1) + 16, "start", size=10, anchor="end", color=CTRL)
    f.text(S0 + 9 * BIT + 2, lo(1) + 16, "stop", size=10, color=CTRL)
    f.text(S0 + 5 * BIT, ys[1] + 2, "31 = 0011 0001, sent bit 0 first, between a start bit and a stop bit", size=10,
           anchor="middle", color=MUTED)
    # row 2: the PIC's port B
    f.path("M%g,%g L%g,%g" % (NX + 6, (hi(2) + lo(2)) / 2, st0 - 6, (hi(2) + lo(2)) / 2), MUTED, 1.5)
    band(2, st0 - 6, end, "", DATA)
    f.text((st0 + brk) / 2, (hi(2) + lo(2)) / 2 + 4, "31, held until the next key", size=11, anchor="middle",
           color=DATA, weight="bold")
    # row 3: the strobe, RA2 high for 1 ms
    flat(3, NX + 6, st0, 0, CTRL)
    f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (st0, lo(3), st0, hi(3), st1, hi(3), st1, lo(3), end, lo(3)), CTRL, 2)
    f.text((st0 + st1) / 2, hi(3) + 18, "1 ms: the 1852 follows RB0-RB7", size=11, anchor="middle", color=CTRL)
    f.text(st1 - 6, lo(3) + 16, "the 1852 keeps the byte as RA2 falls", size=10, anchor="end", color=CTRL)
    # row 4: -SR, low from the strobe's end until the read
    rd = inp + 22
    f.path("M%g,%g L%g,%g L%g,%g L%g,%g L%g,%g L%g,%g" % (NX + 6, hi(4), st1, hi(4), st1, lo(4), rd, lo(4), rd, hi(4),
                                                         end, hi(4)), CTRL, 2)
    f.text(brk - 14, lo(4) + 18, "low: a character is waiting", size=11, anchor="end", color=CTRL)
    # row 5: the bus, the byte only in the INP 1 cycle
    f.path("M%g,%g L%g,%g" % (NX + 6, (hi(5) + lo(5)) / 2, inp - 30, (hi(5) + lo(5)) / 2), MUTED, 1.5)
    band(5, inp - 30, rd, "31", DATA)
    f.path("M%g,%g L%g,%g" % (rd, (hi(5) + lo(5)) / 2, end, (hi(5) + lo(5)) / 2), MUTED, 1.5)
    # the break before the INP: HBIOS reads when it next tests EF3
    for k in range(len(rows)):
        f.rect(brk - 8, ys[k] + 2, 22, 42, stroke="none", fill="#ffffff", rx=0)
        f.path("M%g,%g L%g,%g" % (brk - 6, ys[k] + 46, brk + 2, ys[k]), MUTED, 1.2)
        f.path("M%g,%g L%g,%g" % (brk + 4, ys[k] + 46, brk + 12, ys[k]), MUTED, 1.2)
    f.wire([(inp - 4, ys[-1] + 74), (inp - 4, ys[-1] + 54)], CTRL, 2)
    f.text(inp - 4, ys[-1] + 90, "INP 1", size=12, anchor="middle", color=CTRL, weight="bold")
    f.lines(24, 700, ["Only the serial byte and the strobe are to scale: 104 µs a bit at 9600 baud, 1 ms for the strobe.",
                      "The gap after the scan code and the break before INP 1 are not. Red: one wire. Green: eight wires",
                      "carrying a byte. -SR goes high again as the read ends."],
            size=12, gap=17, color=MUTED)
    f.save(os.path.join(OUT, "io-key-path.svg"))


def main():
    os.makedirs(OUT, exist_ok=True)
    A.in_the_machine("IO card", "The 1802 reads this card's port 1 and tests its flag on -EF.", "io-in-the-machine.svg")
    key_path()
    A.tinted_render(PCB, RENDER, GROUPS, TAG, NO_TAG, KEY, NOTE, "io-rev-a-areas.png")
    print("written to", OUT)


if __name__ == "__main__":
    main()
