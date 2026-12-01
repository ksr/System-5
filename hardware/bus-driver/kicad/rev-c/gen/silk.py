#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-18 (the silkscreen of make_board.py, that morning)
"""silk.py - the bus driver Rev C's silkscreen, by Ken's rules:
  * every reference outside its part, readable with the parts fitted, with its type or value beside it ("R1 4.7k",
    "U1 MCP23017" with what it carries); the PWR LED by its function alone (pcb-check.ini exempts its reference);
    every pin of J2, J3 and the DEBUG header named
  * **every text reads upright with the card standing in the bus, connector down** (Ken, 2026-11-18, every board on
    every system; "yes convert bus driver silk to 270" that evening): the bus is on the left as drawn, so every label is
    at KiCad angle 270, each at the first spot clear of every pad, part, other text, the edge and the card-support
    strips (tools/kicad/silk270.py, as CPU Rev D's gen/silk.py), under its part with the card standing first. The one
    exception is the name line, "System-5 bus driver  Rev C  2026" with cottageworker.com (one naming for every card,
    Ken, 2026-11-18), at 0 along the bottom edge as drawn: up the right-hand side with the card standing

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
T = pcbnew.ToMM
PROJ = "busdrv-c"
JOB = {"U1": "0x20: D0-D6, A0-A6", "U2": "0x21: D7, A7, CONTROL", "U3": "0x22: -EF1-3, -PAUSE, -DMAIN, SC0"}
PINS = {"J2": ("CLK OUT", "PROBE1", "PROBE2", "SPARE1", "SPARE2", "SPARE3", "SPARE4", "+5V", "GND"),
        "J3": ("SPARE5", "SPARE6", "SPARE7", "SPARE8", "SPARE9", "SPARE10", "SPARE11", "GND")}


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
    s.name_pair("System-5 bus driver  Rev C  2026", 1.2, "cottageworker.com", 1.0,
                [(x, YB - 4.95) for x in [24.0 + 1.0 * k for k in range(56)]] +
                [(x, YB - 1.7) for x in [87.0 + 1.0 * k for k in range(30)]] +
                [(x, Y0 + 4.95) for x in [24.0 + 1.0 * k for k in range(56)]] +
                [(x, Y0 + 1.7) for x in [87.0 + 1.0 * k for k in range(30)]])
    # 3. the front edge: the PWR LED by its function, J2's and J3's pins (three staggered columns: their names are up to
    #    seven letters), their titles, the DEBUG header's pins in a legend under it (odd pin, even pin: as CPU Rev D's J2)
    # the PWR LED in the front corner (Ken, 2026-12-01: "Move to the corner"): PWR level with it, between R6 and the LED,
    # never in line with J3's pin names above it
    lx, ly = s.pads("LED1")[0], s.pads("LED1")[1]
    s.label("LED1", N.PARTS["LED1"][1], spots=[(lx - d, ly) for d in [2.4 + 0.2 * k for k in range(15)]])
    # J2's and J3's pin names one to a pin, each in line with its pad and ending just short of it, at angle 0: with the
    # card standing the headers are a row along the top, and each name stands upright under its pin, read upwards
    # (Ken, 2026-12-01, as typed: "lets have the text fir j2 and j3 rb veritcally such that each label is 'under' each
    # pin"; his exception to the 270 rule for these names; until then three staggered columns at 270). The titles stay
    # at 270.
    for ref, names in PINS.items():
        for p in s.b.FindFootprintByReference(ref).Pads():
            px, py = T(p.GetPosition().x), T(p.GetPosition().y)
            s.place([(names[int(p.GetNumber()) - 1], h) for h in (1.0, 0.8)],
                    [(px - d, py) for d in [2.0 + 0.1 * k for k in range(15)]], angle=0, just="right", nearest=True)
    for ref in PINS:
        s.label(ref, "%s %s" % (ref, N.PARTS[ref][1]), "%s\n%s" % (ref, N.PARTS[ref][1]))
    debug_legend(s, os.environ.get("J4_LEGEND", "A"))
    # 4. the expanders with what each carries, the Nano, then the passives ("R1 4.7k", "C1 0.1uF")
    for ref, job in JOB.items():
        s.label(ref, "%s MCP23017 %s" % (ref, job), "%s MCP23017\n%s" % (ref, job))
    s.label("U4", "U4 ARDUINO NANO (USB)", "U4 ARDUINO NANO\n(USB)")
    for ref in sorted([r for r in N.PARTS if r[0] in "RC"], key=lambda r: (r[0], int(r[1:]))):
        s.label(ref, "%s %s" % (ref, N.PARTS[ref][1]), "%s\n%s" % (ref, N.PARTS[ref][1]))
    return s


DEBUG = {1: "CLK OUT", 2: "GND", 3: "CLOCK", 4: "SC0", 5: "SC1", 6: "GND"}     # J4's pins (= CPU Rev D's J2)


def debug_legend(s, how="A"):
    """J4 DEBUG's pins named as the header stands (Ken, 2026-12-01: "close for debug how about the numbers line up on top
    of each other. 2 over 1, 4 over 3, etc"). With the card standing, each even pin is over its odd pin. A: each pin's
    number and name in line with its own pin, at angle 0 (upright under the header, read upwards, as J2's and J3's), the
    even pins' names in a row over the odd pins', the numbers of each row level; the title at 270 below them.
    B: the two-line legend at 270 kept, as a table, each number at the head of its own column (2 over 1 ...)."""
    fp = s.b.FindFootprintByReference("J4")
    pads = {int(p.GetNumber()): (T(p.GetPosition().x), T(p.GetPosition().y)) for p in fp.Pads()}
    court = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    cl, ct, cb = T(court.GetLeft()), T(court.GetTop()), T(court.GetBottom())
    h = 1.0
    width = lambda txt, a=0: (lambda q: q[2] - q[0])(silk270.boxof(s.text(txt, 0.0, 0.0, h, a).GetBoundingBox()))
    if how == "A":
        even = {n: "%d %s" % (n, DEBUG[n]) for n in (2, 4, 6)}
        odd = {n: "%d %s" % (n, DEBUG[n]) for n in (1, 3, 5)}
        def row(texts, x_end):
            """the three texts left-justified at one x, so their numbers are level: the first x, going away from the
            header, at which all three fit -> that x"""
            x0 = x_end - max(width(t) for t in texts.values())
            for k in range(30):
                x = x0 - 0.1 * k
                made = [s.text(t, x, pads[n][1], h, 0, "left") for n, t in texts.items()]
                if all(s.free(silk270.boxof(t.GetBoundingBox())) for t in made):
                    for t in made:
                        s.add(t)
                    return x
            s.missed.append((list(texts.values())[0], None)); return x0
        x_even = row(even, cl - 0.4)                                      # the even row ends 0.4 mm short of the shroud
        x_odd = row(odd, x_even - 0.8)                                    # the odd row ends 0.8 mm short of the even row
        s.place([("J4 DEBUG (CPU J2)", h), ("J4 DEBUG (CPU J2)", 0.8)],
                [(x_odd - d, (pads[1][1] + pads[5][1]) / 2) for d in [1.0 + 0.2 * k for k in range(20)]], nearest=True)
    else:
        rows = (("J4 DEBUG (CPU J2)",), ("2 GND", "4 SC0", "6 GND"), ("1 CLK OUT", "3 CLOCK", "5 SC1"))
        col = max(width(t, silk270.UP) for t in ("1 CLK OUT", "3 CLOCK")) * 0 + 8.4  # a column 8.4 mm wide
        y0 = ct + 0.6                                                     # the table starts level with the shroud's end
        for d in [2.6 + 0.2 * k for k in range(30)]:
            x = cl - d
            boxes = []
            ok = True
            for i, row in enumerate(rows):
                for j, cell in enumerate(row):
                    t = s.text(cell, x - 1.5 * i, y0 + col * j, 0.8, silk270.UP, "left")
                    q = silk270.boxof(t.GetBoundingBox()); boxes.append((cell, x - 1.5 * i, y0 + col * j, q))
                    ok = ok and s.free(q)
            if ok:
                for cell, xx, yy, q in boxes:
                    s.add(s.text(cell, xx, yy, 0.8, silk270.UP, "left"))
                return
        s.missed.append(("J4 legend table", None))


if __name__ == "__main__":
    import kicad_route, fp_update
    pcb = os.path.join(DEST, PROJ + ".kicad_pcb")
    # the bus connector's drawing (the header's body, courtyard and 3D model) from its library file, as a new board gets
    # it: pads, nets and tracks untouched (tools/kicad/fp_update.py)
    text, _ = fp_update.update(open(pcb).read(), "J1", open(os.path.join(DEST, "s5bd.pretty", "C36.kicad_mod")).read())
    forms = kicad_route.top_forms(text)                      # drop the old texts at the file level (pcbnew Remove()
    keep = [f for f in forms if not (f.startswith("(gr_text") and '(layer "F.SilkS")' in f)]   # breaks iteration)
    open(pcb, "w").write("(kicad_pcb\n\t" + "\n\t".join(keep) + "\n)\n")
    b = pcbnew.LoadBoard(pcb); s = add(b); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(pcb, b)
    ok = s.report()
    print("silk: %d texts dropped, labels rebuilt at 270%s" % (len(forms) - len(keep), "" if ok else " (SOME MISSED)"))
    sys.stdout.flush(); os._exit(0 if ok else 1)
