# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-08

"""The figures of docs/manual/ide-cf-card-intro.md: the IDE/CF card Rev A, the card in the machine, drawn for a
builder or a hobbyist who has never seen System-5.

    python3 tools/figures/ide_figures.py    writes docs/manual/images/ide-*.svg and the tinted render

The style is cardfig.py's, with the CPU and memory pages' helpers. Every fact drawn here is from the Rev A board and
netlist (hardware/ide-cf/kicad/rev-a: ide-cf-rev-a.kicad_pcb, reports/netlist.net): IC4's Y0 through IC1A and IC3D
for the direction, IC2's TPA/TPB latch and window, IC5A/B for OUT during TPB, IC6A-C for the three strobes, IC7's
outputs to IDE pins 35, 33, 36, 37 and (inverted) 38. The times are the 1802 data sheet's nominal ones at 1.76 MHz
(TPA and TPB edges 200 ns after their clocks, N0-N2 valid by 550 ns), as software/s5emu/s5emu/timing.py takes them;
gate delays are left out.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cardfig import Figure, Timing, name_areas, AREA, ADDR, DATA, CTRL, INK, MUTED   # noqa: E402
import cpu_figures as A                                                             # noqa: E402
from memory_figures import grid, band_label, key                                   # noqa: E402

# the areas: the decode orange as on every page, the latch violet, the timing lime as the clock elsewhere
name_areas(base="grey", decode="orange", timing="lime", strobe="pink", latch="violet", ide="teal")

REPO = A.REPO
OUT = A.OUT
REV_A = os.path.join(REPO, "hardware", "ide-cf", "kicad", "rev-a")
PCB = os.path.join(REV_A, "ide-cf-rev-a.kicad_pcb")
RENDER = os.path.join(REV_A, "ide-cf-rev-a-populated-render-top.png")

GROUPS = {
    "base": ["U$1", "JP2", "LED1", "R1", "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"],
    "decode": ["IC4", "SV1", "SV2"],
    "timing": ["IC1", "IC2", "IC3", "IC5"],
    "strobe": ["IC6", "R13", "R14"],
    "latch": ["IC7"],
    "ide": ["JP1"],
}
TAG = {"U$1": "U$1 bus", "IC4": "IC4\n74LS138", "SV1": "SV1", "SV2": "SV2", "IC1": "IC1\n74LS04",
       "IC2": "IC2\n74LS00", "IC3": "IC3\n74LS00", "IC5": "IC5\n74LS32", "IC6": "IC6\n74LS32", "IC7": "IC7\n74LS75",
       "JP1": "JP1 IDE", "JP2": "JP2"}
NO_TAG = {"C%d" % i for i in range(1, 9)} | {"R1", "R13", "R14", "LED1"}
KEY = [("base", "the bus connector, JP2 (+5 V for the adapter), the PWR LED, capacitors"),
       ("decode", "port decode: 74LS138, SV1 (register select), SV2 (data)"),
       ("timing", "direction and timing: INP or OUT, the TPA-TPB window"),
       ("strobe", "strobes: the latch enable, -DIOW, -DIOR; R13, R14"),
       ("latch", "register-select latch: 74LS75"),
       ("ide", "the 40-pin IDE header")]
NOTE = ["Drawn from the board layout. IC1 (six inverters) serves two areas:",
        "gate B makes the latch enable and the others serve direction and",
        "timing, so IC1 is tinted in the timing colour. Chip labels give the",
        "types fitted in the 2005 photo; IC2's marking cannot be read there,",
        "so its label gives the schematic's type. The CompactFlash adapter",
        "(not drawn) is screwed to the empty upper half of the board and",
        "joined to JP1 by a ribbon."]

T = 568.0
NS = lambda ns: ns / T
N_OK = NS(550)                                   # N0-N2 valid
TPA_UP, TPA_DN = 1 + NS(200), 2 + NS(200)
TPB_UP, TPB_DN = 6.5 + NS(200), 7.5 + NS(200)
MRD_DN, MRD_UP = 1.5 + NS(200), 8 + NS(200)
MWR_DN, MWR_UP = 5 + NS(200), 7 + NS(200)


# ---------------------------------------------------------------------------------------------------------------
def two_ports():
    f = Figure(1100, 640, "The IDE/CF card's two ports: port 2 sets a pointer to one of the drive's registers, "
                          "port 3 reads or writes the register it points to")
    f.title_block("Two ports for many registers",
                  "Port 2 sets a pointer (IC7); port 3 is the register the pointer names. Here the pointer is on 07.")
    # the two doors
    f.chip(40, 110, 250, 90, "decode", "port 2 (SV1)", "register select", "OUT 2: set the pointer")
    f.chip(40, 250, 250, 90, "decode", "port 3 (SV2)", "data", "OUT 3 writes, INP 3 reads")
    f.chip(380, 110, 170, 90, "latch", "IC7", "74LS75", "holds the pointer")
    f.wire([(292, 155), (376, 155)], CTRL, 2.5)
    f.text(334, 146, "latch", size=11, anchor="middle", color=CTRL)
    f.text(334, 172, "enable", size=11, anchor="middle", color=CTRL)
    # the drive's registers
    regs = [("0", "data", "data"), ("1", "error", "features"), ("2", "sector count", "sector count"),
            ("3", "sector no. 0-7", "the same"), ("4", "sector no. 8-15", "the same"),
            ("5", "sector no. 16-23", "the same"), ("6", "drive / head", "the same"), ("7", "status", "command"),
            ("E", "alt. status", "device control")]
    x0, y0, rw, rh = 690, 96, 380, 30
    f.text(x0, y0 - 8, "the drive's registers", size=14, weight="bold", color=AREA["ide"][0])
    f.text(x0 + 60, y0 + 12, "read", size=11, color=MUTED); f.text(x0 + 230, y0 + 12, "write", size=11, color=MUTED)
    for i, (n, r, w) in enumerate(regs):
        y = y0 + 20 + i * rh
        on = n == "7"
        f.rect(x0, y, rw, rh - 4, stroke=AREA["ide"][0], fill=AREA["ide"][1] if on else "#ffffff", sw=2.5 if on else 1.2,
               rx=3)
        f.text(x0 + 14, y + 18, n, size=13, weight="bold", mono=True)
        f.text(x0 + 60, y + 18, r, size=12); f.text(x0 + 230, y + 18, w, size=12)
    yp = y0 + 20 + 7 * rh + 13
    f.wire([(552, 155), (620, 155), (620, yp), (x0 - 4, yp)], CTRL, 2.5)
    f.text(465, 224, "the pointer: DA0-DA2,", size=11, anchor="middle", color=CTRL)
    f.text(465, 240, "-CS0 or -CS1", size=11, anchor="middle", color=CTRL)
    f.wire([(292, 295), (600, 295), (600, yp + 8), (x0 - 4, yp + 8)], DATA, 2.5, arrow="both")
    f.text(400, 286, "D0-D7, straight through, no buffer", size=11, anchor="middle", color=DATA)
    f.wire([(530, 295), (530, 204)], DATA, 2)
    f.dot(530, 295, DATA)
    f.text(536, 262, "D0-D3", size=11, color=DATA)
    f.text(x0, y0 + 20 + 9 * rh + 12, "0-7: the command block (-CS0); E: the control block (-CS1).", size=11,
           color=MUTED)
    f.text(x0, y0 + 20 + 9 * rh + 28, "These are the registers HBIOS uses.", size=11, color=MUTED)

    # the byte written to port 2, bit by bit
    yb, bw = 470, 74
    f.text(40, yb - 30, "The byte written by OUT 2, bit by bit (here 07: the status / command register)", size=14,
           weight="bold")
    val = 0x07
    names = ["D7", "D6", "D5", "D4", "D3", "D2", "D1", "D0"]
    goes = ["not used", "not used", "not used", "not used", "-CS0 pin 37 /\n-CS1 pin 38", "DA2\npin 36", "DA1\npin 33",
            "DA0\npin 35"]
    for i in range(8):
        x = 40 + i * (bw + 8)
        bit = (val >> (7 - i)) & 1
        used = i >= 4
        f.rect(x, yb, bw, 40, stroke=DATA if used else MUTED, fill="#ffffff", sw=2 if used else 1, rx=4)
        f.text(x + bw / 2, yb + 26, "%s = %d" % (names[i], bit), size=13, anchor="middle", mono=True,
               color=DATA if used else MUTED, weight="bold" if used else "normal")
        for j, s in enumerate(goes[i].split("\n")):
            f.text(x + bw / 2, yb + 62 + j * 16, s, size=11, anchor="middle", color=CTRL if used else MUTED)
    f.lines(720, yb + 4, ["D3 = 0: -CS0 low, the command block", "D3 = 1: -CS1 low, the control block",
                          "  (0E selects the device control register)",
                          "IC7 holds D0-D3 when TPB of the OUT 2 ends."], size=12, gap=18, color=INK)
    f.save(os.path.join(OUT, "ide-two-ports.svg"))


# ---------------------------------------------------------------------------------------------------------------
def strobes():
    f = Figure(1100, 978, "An OUT 3 and an INP 3 on the IDE/CF card: N0-N2, -MRD, -MRW, TPA, TPB, the window, "
                          "-DIOW or -DIOR, and D0-D7")
    f.title_block("The strobes: when the card acts",
                  "One bus cycle of 8 clocks at 1.76 MHz, about 4.5 µs; the numbers count clocks from its start. "
                  "Nominal times: the delays of the gates are left out.")
    n = 8.6
    for p, (title, kind) in enumerate((("OUT 3: a byte from memory to the drive's register", "out"),
                                       ("INP 3: a byte from the drive's register into memory", "inp"))):
        top = 120 + p * 390
        f.text(24, top - 8, title, size=15, weight="bold")
        t = Timing(f, 24, top + 24, 96, row_h=40, name_w=200)
        grid(t, 8, top + 22, top + 24 + 8 * 40 - 10)
        r = t.signal("N0-N2", [(0, N_OK, "x"), (N_OK, n, "bus")], CTRL)
        band_label(t, r, N_OK, n, "3", CTRL)
        if kind == "out":
            t.signal("-MRD", [(0, MRD_DN, 1), (MRD_DN, MRD_UP, 0), (MRD_UP, n, 1)], CTRL)
            t.signal("-MRW", [(0, n, 1)], CTRL)
        else:
            t.signal("-MRD", [(0, n, 1)], CTRL)
            t.signal("-MRW", [(0, MWR_DN, 1), (MWR_DN, MWR_UP, 0), (MWR_UP, n, 1)], CTRL)
        t.signal("TPA", [(0, TPA_UP, 0), (TPA_UP, TPA_DN, 1), (TPA_DN, n, 0)], CTRL)
        t.signal("TPB", [(0, TPB_UP, 0), (TPB_UP, TPB_DN, 1), (TPB_DN, n, 0)], CTRL)
        r = t.signal("window (IC2D)", [(0, TPA_DN, 0), (TPA_DN, TPB_DN, 1), (TPB_DN, n, 0)], CTRL)
        if kind == "out":
            r = t.signal("-DIOW (pin 23)", [(0, TPB_UP, 1), (TPB_UP, TPB_DN, 0), (TPB_DN, n, 1)], CTRL)
            f.text(t.X(TPB_UP) - 8, r[2] - 2, "the drive takes the byte when -DIOW rises again, at the end of TPB",
                   size=11, anchor="end", color=CTRL)
            f.wire([(t.X(TPB_DN) + 24, r[2] + 30), (t.X(TPB_DN) + 3, r[2] + 6)], CTRL, 1.5)
            r = t.signal("D0-D7", [(0, MRD_DN, "z"), (MRD_DN, 3.2, "x"), (3.2, MRD_UP, "bus"), (MRD_UP, n, "z")], DATA)
            band_label(t, r, 3.2, MRD_UP, "the byte, driven by the memory card", DATA)
        else:
            r = t.signal("-DIOR (pin 25)", [(0, TPA_DN, 1), (TPA_DN, TPB_DN, 0), (TPB_DN, n, 1)], CTRL)
            r = t.signal("D0-D7", [(0, TPA_DN, "z"), (TPA_DN, 3.0, "x"), (3.0, TPB_DN, "bus"), (TPB_DN, n, "z")], DATA)
            band_label(t, r, 3.0, TPB_DN, "the drive's byte; the memory card stores it as -MRW rises", DATA)
    f.lines(24, 892, ["OUT: -MRD is low (memory is read) and the strobe comes only in TPB, by which time the memory card's byte has been on",
                      "the lines for some time. INP: -MRD stays high, the drive is read for the whole window, and the memory card stores the byte.",
                      "The tight point of an INP: the memory card takes the byte as -MRW rises, just before the drive lets go. Drawn here half a",
                      "clock apart; the delays of the gates and the memory card's buffer take most of that (section 10)."],
            size=12, gap=17, color=MUTED)
    key(f, 24, 963, ["bus", "x", "z"])
    f.save(os.path.join(OUT, "ide-strobes.svg"))


# ---------------------------------------------------------------------------------------------------------------
def logic():
    f = Figure(1100, 620, "The IDE/CF card's logic in blocks: the port decode, the direction and the TPA-TPB window "
                          "make the three strobes")
    f.title_block("How the card makes its strobes",
                  "Which port (top row), which way and when (middle and bottom rows), combined by IC6 into three strobes.")
    # column 1
    f.chip(110, 100, 170, 110, "decode", "IC4", "74LS138", "one line per port number")
    f.chip(110, 250, 170, 90, "timing", "direction", "IC5A; IC3D, IC1E", "an I/O instruction, which way?")
    f.chip(110, 390, 170, 90, "timing", "window", "IC2, IC1C, IC1D", "from TPA's end to TPB's end")
    # column 2
    f.chip(340, 100, 150, 110, "decode", "SV1, SV2", "jumpers", "as set: ports 2 and 3")
    f.chip(340, 250, 150, 90, "timing", "OUT, now", "IC5B", "an OUT, during TPB")
    f.chip(340, 390, 150, 90, "timing", "INP, now", "IC3C", "an INP, in the window")
    # column 3: the strobes
    f.area(560, 100, 240, 380, "strobe")
    f.text(680, 124, "IC6 (74LS32): the strobes", size=14, anchor="middle", weight="bold")
    for y, g, a, b in ((168, "gate A", "port 2 and OUT", "latch enable"), (298, "gate B", "OUT and port 3", "-DIOW"),
                       (438, "gate C", "port 3 and INP", "-DIOR")):
        f.text(572, y - 8, g, size=12, color=AREA["strobe"][0], weight="bold")
        f.text(572, y + 10, a, size=13)
    # the outputs
    f.chip(860, 120, 180, 90, "latch", "IC7", "74LS75", "holds the register number")
    f.chip(860, 250, 180, 230, "ide", "JP1", "IDE header", "to the drive")
    # inputs
    for y, n in ((150, "N0-N2"), (295, "-MRD"), (420, "TPA"), (455, "TPB")):
        f.text(22, y - 6, n, size=12, color=CTRL, mono=True, weight="bold")
        f.wire([(20, y), (106, y)], CTRL, 2)
    f.wire([(60, 455), (60, 365), (325, 365), (325, 320), (336, 320)], CTRL, 1.6)
    f.dot(60, 455, CTRL)
    f.text(70, 382, "TPB", size=11, color=CTRL, mono=True)
    # wires between blocks
    f.wire([(195, 212), (195, 246)], CTRL, 2)
    f.text(203, 234, "Y0: no I/O", size=11, color=CTRL)
    f.wire([(282, 155), (336, 155)], CTRL, 2)
    f.text(309, 146, "Y1-Y7", size=11, anchor="middle", color=CTRL)
    f.wire([(282, 280), (336, 280)], CTRL, 2)
    f.text(309, 272, "out", size=11, anchor="middle", color=CTRL)
    f.wire([(282, 325), (300, 325), (300, 412), (336, 412)], CTRL, 2)
    f.text(306, 404, "in", size=11, color=CTRL)
    f.wire([(282, 448), (336, 448)], CTRL, 2)
    f.wire([(492, 130), (525, 130), (525, 160), (556, 160)], CTRL, 2)
    f.text(496, 122, "port 2", size=11, color=CTRL)
    f.wire([(492, 185), (510, 185), (510, 430), (556, 430)], CTRL, 2)
    f.wire([(510, 305), (556, 305)], CTRL, 2)
    f.dot(510, 305, CTRL)
    f.text(496, 178, "port 3", size=11, color=CTRL)
    f.wire([(492, 290), (556, 290)], CTRL, 2)
    f.wire([(545, 290), (545, 175), (556, 175)], CTRL, 2)
    f.dot(545, 290, CTRL)
    f.wire([(492, 445), (556, 445)], CTRL, 2)
    f.wire([(802, 168), (856, 168)], CTRL, 2.5)
    f.text(829, 156, "IC1B", size=10, anchor="middle", color=MUTED)
    f.text(829, 186, "enable", size=11, anchor="middle", color=CTRL)
    f.wire([(802, 298), (856, 298)], CTRL, 2.5)
    f.text(829, 289, "-DIOW", size=11, anchor="middle", color=CTRL)
    f.wire([(802, 438), (856, 438)], CTRL, 2.5)
    f.text(829, 429, "-DIOR", size=11, anchor="middle", color=CTRL)
    f.wire([(950, 212), (950, 246)], ADDR, 2.5)
    f.text(958, 234, "DA0-DA2, -CS0 / -CS1", size=11, color=ADDR)
    f.wire([(950, 78), (950, 116)], DATA, 2.5)
    f.text(958, 92, "D0-D3", size=11, color=DATA)
    f.wire([(1080, 300), (1044, 300)], DATA, 2.5, arrow="both")
    f.text(1076, 290, "D0-D7", size=11, anchor="end", color=DATA)
    f.lines(24, 520, ["A 74LS32 is an OR gate. With active-low inputs its output is low only when both inputs are low, so each "
                      "strobe means \"this port\" and \"this way, now\".",
                      "IC1B turns the latch enable over: IC7 follows D0-D3 while its enable is high, during TPB of an OUT 2, and "
                      "holds them when TPB ends.",
                      "The OUT strobes come only in TPB, when the memory card's byte has long been on the data lines; an INP "
                      "reads the drive for the whole window."], size=12, gap=19, color=MUTED)
    f.legend(24, 596, [("wire", ADDR, "register address"), ("wire", DATA, "data"), ("wire", CTRL, "control")])
    f.save(os.path.join(OUT, "ide-logic.svg"))


def main():
    os.makedirs(OUT, exist_ok=True)
    A.in_the_machine("IDE/CF card", "The 1802 reaches this card through ports 2 and 3, with no address lines.",
                     "ide-in-the-machine.svg")
    two_ports()
    logic()
    strobes()
    A.tinted_render(PCB, RENDER, GROUPS, TAG, NO_TAG, KEY, NOTE, "ide-rev-a-areas.png")
    print("written to", OUT)


if __name__ == "__main__":
    main()
