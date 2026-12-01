#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-18 (the silkscreen of make_board.py, 2026-10-30)
"""silk.py - CPU Rev D's silkscreen, by Ken's rules:
  * every reference outside its part, readable with the parts fitted, with its type or value beside it ("U3 2732 HBIOS",
    "R1 10k"); the LEDs by their function alone (PWR, Q, PAUSE, RESET, ROM, and LED6 START / FROM / RAM, a word a
    line; pcb-check.ini exempts their references);
    the switch's positions, the jumpers' settings and the debug header's pins named
  * **every text reads upright with the card standing in the bus, connector down** (Ken, 2026-11-18, every board on
    every system; he asked for it on CPU Rev D that day): the bus is on the left as drawn, so every label is at KiCad
    angle 270, each at the first spot clear of every pad, part, other text, the edge and the card-support strips
    (tools/kicad/silk270.py), under its part with the card standing first. The one exception is the name line, which
    runs along the bottom edge as drawn at angle 0 (up the right-hand side with the card standing), just above the
    bottom strip. Until 2026-11-18 the labels stood at 0

add(b)              used by make_board.py on a new board
silk.py             refresh: replace the silkscreen texts of the routed board, copper untouched (run with KiCad's Python);
                    J1's drawing (the header's body, its 3D model) is brought up to its library file first
"""
import os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); DEST = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DEST, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "kicad")); sys.path.insert(0, HERE)
import silk270
import netlist as N
T = pcbnew.ToMM; MM = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
PROJ = "cpu-rev-d"
# LED6's label (Ken, 2026-11-21: "change RAM to Start From RAM, 3 lines each with one word under LED"): what the lit LED
# says, a word a line, in capitals and at the height of the five other LED labels beside it (his words; the capitals
# are this file's, as every function label on the card has them). The part's value in the netlist and the schematic
# stays RAM
LED6_LABEL = "START\nFROM\nRAM"


def add(b):
    eb = b.GetBoardEdgesBoundingBox()
    X0, Y0, XR, YB = T(eb.GetLeft()) + 0.05, T(eb.GetTop()) + 0.05, T(eb.GetRight()) - 0.05, T(eb.GetBottom()) - 0.05
    CY = (Y0 + YB) / 2
    s = silk270.Silk(b, stroke=0.18, no_silk=[(X0, Y0, X0 + 76.2, Y0 + 3.81), (X0, YB - 3.81, X0 + 76.2, YB)])
    fp = lambda ref: b.FindFootprintByReference(ref)
    # 1. the bus: J1's pins named in two staggered columns on the board side, and "J1 BUS" beside them. Not in the margin
    #    by the bus edge, where it stood until 2026-11-18: J1 is a right-angle header and its plastic body lies there
    #    (on F.Fab in the C36 footprint since then, so no label goes under it; tools/kicad/silk270.py, bus_label)
    s.pin_names("J1", {p.GetNumber(): N.POS[int(p.GetNumber()) - 1] for p in fp("J1").Pads()})
    s.bus_label("J1", "J1 BUS")
    # 2. the name line, along the bottom edge as drawn just above the support strip (or beyond it), else along the top;
    #    clear of J1's pin names
    s.name_pair("System-5 CPU  Rev D  2026", 1.2, "cottageworker.com", 1.0,      # (no code: Ken, 2026-11-18)
                [(x, YB - 4.95) for x in [24.0 + 1.0 * k for k in range(56)]] +
                [(x, YB - 1.7) for x in [87.0 + 1.0 * k for k in range(30)]] +
                [(x, Y0 + 4.95) for x in [20.0 + 1.0 * k for k in range(60)]])
    # 3. the front panel: the LEDs by function, the switch's two positions, the debug header's pins, the jumpers
    heights = []
    for ref in ("LED1", "LED2", "LED3", "LED4", "LED5"):
        got = s.label(ref, N.PARTS[ref][1]); heights.append(got[3] if got else 0.8)
    # LED6: three lines under the LED with the card standing: off its left side as drawn, level with it (no step along
    # the edge: the placer's nearest spot was beside the LED, 4 mm along), at the height the other five got. The first
    # word is next to the LED (a 270 text's lines run on leftwards as drawn: downwards with the card standing)
    s.label("LED6", LED6_LABEL, sizes=(min(heights),), spots=s.beside("LED6", order=("left",), dys=(0.0,)))
    s.ends("SW1", {"1": "RESET", "3": "RUN"}, h=1.2)     # lever up (towards pin 1) joins the common to pin 3, SW_RST
    s.label("SW1", "SW1")
    # the keyed 2x3 DEBUG header: its pins named as it stands, as a table across the card (Ken, 2026-12-01: "Option B,
    # silk only"; BUSDRV-C's option A, each name under its pin, does not fit here: JP1 is 9.5 mm below J2)
    debug_legend(s, os.environ.get("J2_LEGEND", "B"))
    s.ends("JP1", {"1": "INT", "3": "EXT"})
    s.label("JP1", "JP1 CLK")
    for j, name in enumerate(N.EFLINES):                  # the EF blocks' rows: the bus flag lines, under JP2 standing,
        x, y = [(T(p.GetPosition().x), T(p.GetPosition().y)) for p in fp("JP2").Pads() if p.GetNumber() == str(2 * j + 1)][0]
        xs = (x - 2.4, x - 4.2) if j % 2 == 0 else (x - 4.2, x - 2.4)               # staggered, as J1's
        s.place([(name, 0.8)], [(xx, y) for xx in xs])
    for k in range(4):
        s.label("JP%d" % (k + 2), "JP%d EF%d" % (k + 2, k + 1), "JP%d\nEF%d" % (k + 2, k + 1))
    # 4. the chips ("U3 2732 HBIOS"), then the passives ("R1 10k", "C2 0.1uF"). (No diode on the card since 2026-11-22:
    #    D1, which kept its own reference field, went with the boot reset's 74HC03)
    for ref in sorted([r for r in N.PARTS if r.startswith(("U", "X"))], key=lambda r: (r[0], int(r[1:]))):
        s.label(ref, "%s %s" % (ref, N.PARTS[ref][1]), "%s\n%s" % (ref, N.PARTS[ref][1]))
    for ref in sorted([r for r in N.PARTS if r[0] in "RC"], key=lambda r: (r[:2] if r.startswith("RN") else r[0], int(r.lstrip("RNC")))):
        s.label(ref, "%s %s" % (ref, N.PARTS[ref][1]), "%s\n%s" % (ref, N.PARTS[ref][1]))
    return s


DEBUG = {1: "EXT CLK", 2: "GND", 3: "CLOCK", 4: "SC0", 5: "SC1", 6: "GND"}     # J2's pins (= BUSDRV-C's J4, wire n = pin n)


def debug_legend(s, how="A"):
    """J2 DEBUG's pins named as the header stands, as BUSDRV-C's J4 (Ken, 2026-12-01, as typed: "document debug
    connector on CPU same as busdrv card, should be a silkscreen onlu change"; BUSDRV-C's J4 is his "close for debug how
    about the numbers line up on top of each other. 2 over 1, 4 over 3, etc", "Option A, route it"). With the card
    standing, each even pin is over its odd pin: each pin's number and name in line with its own pin, at angle 0
    (upright under the header, read upwards), the even pins' row over the odd pins', each row's numbers level; the title
    at 270 below them. Until then a three-line legend at 270 ("J2 DEBUG" / "2 GND  4 SC0  6 GND" /
    "1 EXT CLK  3 CLOCK  5 SC1").
    B, the one on the board (Ken, 2026-12-01: "Option B, silk only"): the legend across the card at 270 and 0.8 mm, as a
    table in the header's order, each pair in its column ("2 GND" over "1 EXT CLK", "4 SC0" over "3 CLOCK", "6 GND" over
    "5 SC1"), the numbers level, the title "J2 DEBUG (BUSDRV-C J4)" over it. A (J2_LEGEND=A) is BUSDRV-C's layout, each
    name upright under its pin: on this card the odd row and the title find no room (JP1 CLK INT/EXT stands 9.5 mm
    below J2, its labels level with J2's rows), so A would need JP1 moved, not silk only."""
    fp = s.b.FindFootprintByReference("J2")
    pads = {int(p.GetNumber()): (T(p.GetPosition().x), T(p.GetPosition().y)) for p in fp.Pads()}
    cl = T(fp.GetCourtyard(pcbnew.F_CrtYd).BBox().GetLeft())
    if how == "B":                                       # the legend across the card, a table: each pair's column
        rows = (("J2 DEBUG (BUSDRV-C J4)",), ("2 GND", "4 SC0", "6 GND"), ("1 EXT CLK", "3 CLOCK", "5 SC1"))
        ct = T(fp.GetCourtyard(pcbnew.F_CrtYd).BBox().GetTop())
        for col in (8.4, 7.6, 6.8):
            for d in [1.2 + 0.2 * k for k in range(25)]:
                for y0 in (ct + 0.6, ct + 2.0, ct - 1.0):
                    made = [s.text(cell, cl - d - 1.5 * i, y0 + col * j, 0.8, silk270.UP, "left")
                            for i, r in enumerate(rows) for j, cell in enumerate(r)]
                    if all(s.free(silk270.boxof(t.GetBoundingBox())) for t in made):
                        for t in made:
                            s.add(t)
                        return
        s.missed.append(("J2 legend table", None)); return
    h = 1.0
    width = lambda txt: (lambda q: q[2] - q[0])(silk270.boxof(s.text(txt, 0.0, 0.0, h, 0).GetBoundingBox()))
    def row(texts, x_end):
        """the three texts left-justified at one x, so their numbers are level: the first x, going away from the header,
        at which all three fit -> that x"""
        x0 = x_end - max(width(t) for t in texts.values())
        for k in range(30):
            x = x0 - 0.1 * k
            made = [s.text(t, x, pads[n][1], h, 0, "left") for n, t in texts.items()]
            if all(s.free(silk270.boxof(t.GetBoundingBox())) for t in made):
                for t in made:
                    s.add(t)
                return x
        s.missed.append((list(texts.values())[0], None)); return x0
    x_even = row({n: "%d %s" % (n, DEBUG[n]) for n in (2, 4, 6)}, cl - 0.4)
    x_odd = row({n: "%d %s" % (n, DEBUG[n]) for n in (1, 3, 5)}, x_even - 0.8)
    s.place([("J2 DEBUG (BUSDRV-C J4)", h), ("J2 DEBUG (BUSDRV-C J4)", 0.8), ("J2 DEBUG\n(BUSDRV-C J4)", 0.8)],
            [(x_odd - d, (pads[1][1] + pads[5][1]) / 2) for d in [1.0 + 0.2 * k for k in range(20)]], nearest=True)


if __name__ == "__main__":
    import kicad_route, fp_update
    pcb = os.path.join(DEST, PROJ + ".kicad_pcb")
    # the bus connector's drawing (the header's body, courtyard and 3D model) from its library file, as a new board gets
    # it: pads, nets and tracks untouched (tools/kicad/fp_update.py)
    text, _ = fp_update.update(open(pcb).read(), "J1", open(os.path.join(DEST, "s5cpu.pretty", "C36.kicad_mod")).read())
    forms = kicad_route.top_forms(text)                      # drop the old texts at the file level (pcbnew Remove()
    keep = [f for f in forms if not (f.startswith("(gr_text") and '(layer "F.SilkS")' in f)]   # breaks iteration)
    open(pcb, "w").write("(kicad_pcb\n\t" + "\n\t".join(keep) + "\n)\n")
    b = pcbnew.LoadBoard(pcb); s = add(b); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(pcb, b)
    ok = s.report()
    print("silk: %d texts dropped, labels rebuilt at 270%s" % (len(forms) - len(keep), "" if ok else " (SOME MISSED)"))
    sys.stdout.flush(); os._exit(0 if ok else 1)
