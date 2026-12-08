# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-07
"""Draws the two figures of the IO panel Rev A "loaded byte" bodge, a note in BACKLOG.md (Ken, 2026-12-07: "yes add
the drawings to the backlog entry"; the bodge itself: not decided, not started):

  io-panel-rev-a-load-bodge-circuit.svg   the circuit as ordered and with the bodge
  io-panel-rev-a-load-bodge-placement.svg where it goes: U5, U6, U4 as placed, the POUT_H track and the cut

The positions and the POUT_H track are read from hardware/io-panel/kicad/rev-a/io-panel-rev-a.kicad_pcb (read only;
nothing under hardware/ is changed). Run: python3 docs/figures/make_io_panel_load_bodge.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "..", "..", "hardware", "io-panel", "kicad", "rev-a", "io-panel-rev-a.kicad_pcb")
TITLE = "System-5 IO panel Rev A (ordered 2026-12-02, not built): showing the loaded byte in LOAD mode"
STATUS = "Bodge (a): not decided, not started (Ken, 2026-12-07). Drawn 2026-12-07."
FONT = 'font-family="Helvetica, Arial, sans-serif"'


def text(x, y, s, size=13, anchor="start", weight="normal", fill="#222", italic=False):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    st = ' font-style="italic"' if italic else ""
    return ('<text x="%.1f" y="%.1f" %s font-size="%s" text-anchor="%s" font-weight="%s" fill="%s"%s>%s</text>'
            % (x, y, FONT, size, anchor, weight, fill, st, s))


def line(x1, y1, x2, y2, color="#222", w=2, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>' % (x1, y1, x2, y2, color, w, d)


def poly(pts, color="#222", w=2, fill="none", dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<polyline points="%s" stroke="%s" stroke-width="%s" fill="%s"%s/>' % (
        " ".join("%.1f,%.1f" % p for p in pts), color, w, fill, d)


def dot(x, y, r=4, fill="#222"):
    return '<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (x, y, r, fill)


# ---------------------------------------------------------------- the circuit
def nand3(x, y, label):
    """a 3-input NAND, inputs on the left at y-20, y, y+20; output bubble at the right; -> (svg, out_x)"""
    s = ['<path d="M %.1f %.1f h 40 a 35 35 0 0 1 0 70 h -40 z" fill="#fff" stroke="#222" stroke-width="2"/>'
         % (x, y - 35), '<circle cx="%.1f" cy="%.1f" r="5" fill="#fff" stroke="#222" stroke-width="2"/>' % (x + 80, y),
         text(x + 30, y + 5, label, 12, "middle")]
    return "".join(s), x + 85


def inverter(x, y, label):
    s = ['<path d="M %.1f %.1f l 34 18 l -34 18 z" fill="#fff" stroke="#222" stroke-width="2"/>' % (x, y - 18),
         '<circle cx="%.1f" cy="%.1f" r="4" fill="#fff" stroke="#222" stroke-width="2"/>' % (x + 38, y),
         text(x + 12, y - 24, label, 11, "middle")]
    return "".join(s), x + 42


def diode(x1, y, x2, label):
    """a diode on a horizontal wire at y: anode toward x1, cathode (the band) toward x2 (either way round)"""
    m = (x1 + x2) / 2; d = 1 if x2 > x1 else -1
    return "".join([line(x1, y, m - 10 * d, y), line(m + 10 * d, y, x2, y),
                    '<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f z" fill="#fff" stroke="#222" stroke-width="2"/>'
                    % (m - 10 * d, y - 12, m + 10 * d, y, m - 10 * d, y + 12),
                    line(m + 10 * d, y - 12, m + 10 * d, y + 12, w=3), text(m, y - 18, label, 11, "middle")])


def resistor_v(x, y1, y2, label):
    m = (y1 + y2) / 2
    return "".join([line(x, y1, x, m - 22), line(x, m + 22, x, y2),
                    '<rect x="%.1f" y="%.1f" width="14" height="44" fill="#fff" stroke="#222" stroke-width="2"/>' % (x - 7, m - 22),
                    text(x + 14, m + 4, label, 12)])


def ground(x, y):
    return "".join([line(x - 12, y, x + 12, y), line(x - 7, y + 5, x + 7, y + 5), line(x - 3, y + 10, x + 3, y + 10)])


def circuit_panel(ox, oy, bodge):
    s = []
    s.append(text(ox, oy, "With the bodge" if bodge else "As ordered", 17, weight="bold",
                  fill="#a33" if bodge else "#222"))
    # U4C: PORTOUT_L (pin 3) -> POUT_H (pin 4); U4F: LOAD_L (pin 13) -> LOAD_H (pin 12)
    gx = ox + 380                       # the NAND's left edge
    py = oy + 90                        # pin 1's level
    g, gout = nand3(gx, py + 20, "U5A")
    s.append(g)
    inv, ix = inverter(ox + 90, py, "U4C 74HCT14")
    s.append(inv); s.append(line(ox, py, ox + 90, py)); s.append(text(ox, py - 8, "PORTOUT_L", 11))
    s.append(text(ox + 85, py + 16, "3", 10, "end")); s.append(text(ix + 4, py + 16, "4", 10))
    s.append(text(gx - 6, py - 6, "1", 10, "end")); s.append(text(gx - 6, py + 14, "2", 10, "end"))
    s.append(text(gx - 6, py + 34, "13", 10, "end"))
    s.append(text(gx + 92, py + 14, "12", 10))
    if not bodge:
        s.append(line(ix, py, gx, py)); s.append(text(ix + 20, py - 6, "POUT_H", 12, weight="bold"))
    else:
        jx = gx - 150                    # the joint at U5 pin 1, lifted (or its track cut)
        s.append(diode(ix, py, jx, "D? BAT85"))
        s.append(text(ix + 4, py + 30, "POUT_H", 12, weight="bold"))
        s.append(line(jx, py, gx, py, color="#a33", w=3)); s.append(dot(jx, py, fill="#a33"))
        s.append(text(gx - 22, py - 10, "U5 pin 1 lifted (or its track cut)", 11, "end", fill="#a33", italic=True))
        ly = py + 110                    # LOAD_H from U4F
        inv2, ix2 = inverter(ox + 90, ly, "U4F 74HCT14")
        s.append(inv2); s.append(line(ox, ly, ox + 90, ly)); s.append(text(ox, ly - 8, "LOAD_L", 11))
        s.append(text(ox + 85, ly + 16, "13", 10, "end")); s.append(text(ix2 + 4, ly + 16, "12", 10))
        s.append(diode(ix2, ly, jx, "D? BAT85"))
        s.append(text(ix2 + 4, ly + 30, "LOAD_H", 12, weight="bold"))
        s.append(poly([(jx, ly), (jx, py)], color="#a33", w=2))
        s.append(resistor_v(jx + 25, py, py + 175, "10k"))
        s.append(dot(jx + 25, py, fill="#a33"))
        s.append(ground(jx + 25, py + 175)); s.append(text(jx + 39, py + 172, "U5 pin 7 (GND)", 11))
    s.append(line(gx - 100, py + 20, gx, py + 20)); s.append(text(gx - 100, py + 34, "MRD_H", 12))
    s.append(line(gx - 100, py + 40, gx, py + 40)); s.append(text(gx - 100, py + 56, "TPB", 12))
    s.append(line(gout, py + 20, gout + 110, py + 20)); s.append(text(gout + 22, py + 12, "OUTCLK", 12, weight="bold"))
    s.append('<rect x="%.1f" y="%.1f" width="110" height="80" fill="#fff" stroke="#222" stroke-width="2"/>' % (gout + 110, py - 20))
    s.append(text(gout + 165, py + 2, "U2 74HCT374", 12, "middle"))
    s.append(text(gout + 165, py + 20, "CLK (pin 11)", 11, "middle"))
    s.append(text(gout + 165, py + 38, "LEDs, DATA", 11, "middle"))
    s.append(text(gout + 165, py + 52, "and the ribbon", 11, "middle"))
    eq = ("OUTCLK = NAND(POUT_H OR LOAD_H, MRD_H, TPB): also clocked in every LOAD-mode IDLE cycle,"
          if bodge else "OUTCLK = NAND(POUT_H, MRD_H, TPB): only an OUT to the card's port clocks U2;")
    eq2 = ("which reads back the byte just loaded, M(R0 - 1). RUN mode: only an OUT, as now."
           if bodge else "a DMA IN (a loaded byte) has -MRD high, so U2 keeps its byte.")
    yb = oy + (330 if bodge else 220)
    s.append(text(ox, yb, eq, 12)); s.append(text(ox, yb + 17, eq2, 12))
    return "".join(s)


def circuit_svg():
    W, H = 1000, 800
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#fff"/>',
         text(20, 30, TITLE, 16, weight="bold"), text(20, 52, STATUS, 13, fill="#a33"),
         text(20, 70, "IO panel Rev A: the U2 clock, as ordered and with bodge (a). BACKLOG.md has the entry.", 12)]
    s.append(circuit_panel(20, 110, False))
    s.append(line(20, 350, W - 20, 350, color="#bbb", w=1))
    s.append(circuit_panel(20, 385, True))
    s.append(text(20, H - 20, "D?: the two diodes have no reference on the card (a bodge). Anode = triangle side, "
                  "cathode = the band, toward U5 pin 1.", 11, fill="#555"))
    s.append("</svg>")
    return "\n".join(s)


# ---------------------------------------------------------------- where it goes
def read_board():
    b = open(BOARD).read()
    parts = {}
    for m in re.finditer(r'\(footprint "([^"]+)"(.*?)\n\t\)', b, re.S):
        body = m.group(2)
        ref = re.search(r'\(property "Reference" "([^"]+)"', body).group(1)
        if ref in ("U4", "U5", "U6"):
            at = re.search(r'\n\t\t\(at ([^)]+)\)', body).group(1).split()
            layer = re.search(r'\(layer "([^"]+)"\)', body).group(1)
            parts[ref] = (float(at[0]), float(at[1]), float(at[2]) if len(at) > 2 else 0.0, layer, m.group(1))
    segs, vias = [], []
    for t in re.finditer(r'\((segment|via)\s(.*?)\n\t\)', b, re.S):
        body = " ".join(t.group(2).split())
        if '"/POUT_H"' not in body: continue
        pts = [tuple(map(float, p)) for p in re.findall(r'\((?:start|end|at) ([\d.]+) ([\d.]+)\)', body)]
        if t.group(1) == "segment":
            segs.append((pts[0], pts[1], re.search(r'\(layer "([^"]+)"\)', body).group(1)))
        else:
            vias.append(pts[0])
    return parts, segs, vias


def pin(ref_at, n):
    x, y = ref_at[0], ref_at[1]
    return (x, y + (n - 1) * 2.54) if n <= 7 else (x + 7.62, y + (14 - n) * 2.54)


CUT = (45.5606, 26.6)                    # on the B.Cu run x = 45.56, y 24.65-27.68 (its nearest other copper on B.Cu:
#                                          the LOAD_L track crossing x = 45.56 at y = 24.2, 2.4 mm away)


def tag(x, y, t):
    return ('<rect x="%.1f" y="%.1f" width="20" height="18" rx="3" fill="#fff" stroke="#a33" stroke-width="1.5"/>'
            % (x - 10, y - 13) + text(x, y + 1, t, 12, "middle", "bold", "#a33"))


def board_view(parts, segs, vias, ox, oy, k, mirror, x0=17.0, x1=60.0, y0=15.5, y1=41.0):
    """the region x0..x1, y0..y1 (mm, the board's coordinates) at k px/mm; mirror: seen from the bottom"""
    def P(x, y):
        return (ox + ((x1 - x) if mirror else (x - x0)) * k, oy + (y - y0) * k)
    s = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9f1e4" stroke="#7a7" stroke-width="1"/>'
         % (ox, oy, (x1 - x0) * k, (y1 - y0) * k)]
    for ref in ("U5", "U6", "U4"):
        at = parts[ref]
        bx, by = P(at[0] - 1.27, at[1] - 1.33)
        bx2, by2 = P(at[0] + 7.62 + 1.27, at[1] + 15.24 + 1.33)
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#666" stroke-width="1.5" '
                 'stroke-dasharray="4 3"/>' % (min(bx, bx2), by, abs(bx2 - bx), by2 - by))
        for n in range(1, 15):
            px, py = P(*pin(at, n))
            if n == 1:
                s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#c9a227" stroke="#7a5"/>'
                         % (px - 0.8 * k, py - 0.8 * k, 1.6 * k, 1.6 * k))
            else:
                s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9a227" stroke="#7a5"/>' % (px, py, 0.8 * k))
        cx, cy = P(at[0] + 3.81, at[1] + 15.24 + 2.6)
        name = {"U4": "U4 74HCT14", "U5": "U5 74HCT10", "U6": "U6 74HCT00"}[ref]
        s.append(text(cx, cy, name, 12, "middle", "bold", "#444" if ref == "U6" else "#222"))
        lx, ly = P(*pin(at, 1))
        s.append(text(lx, ly - 0.9 * k - 4, "1", 12, "middle", "bold"))
    for (a, b, layer) in segs:                                 # the POUT_H track as routed
        (xa, ya), (xb, yb) = P(*a), P(*b)
        top = layer == "F.Cu"
        if top == (not mirror):
            s.append(line(xa, ya, xb, yb, "#c33" if top else "#36c", 0.6 * k))
        else:
            s.append(line(xa, ya, xb, yb, "#c33" if top else "#36c", 0.6 * k, dash="5 4"))
    for v in vias:
        vx, vy = P(*v)
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#888" stroke="#222"/>' % (vx, vy, 0.45 * k))
    cx, cy = P(*CUT)                                          # the cut, on the bottom
    s.append(line(cx - 1.3 * k, cy - 0.6 * k, cx + 1.3 * k, cy + 0.6 * k, "#000", 3))
    s.append(line(cx - 1.3 * k, cy + 0.2 * k, cx + 1.3 * k, cy + 1.4 * k, "#000", 3))
    return s, P


def placement_svg():
    parts, segs, vias = read_board()
    k = 15.0
    W, H = 1400, 1180
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#fff"/>',
         text(20, 30, TITLE, 16, weight="bold"), text(20, 52, STATUS, 13, fill="#a33"),
         text(20, 72, "Where bodge (a) goes. Positions and the POUT_H track from io-panel-rev-a.kicad_pcb (read only). "
                      "The bus connector is off to the left; the board's front edge is far to the right.", 12)]
    # the top view
    ox, oy = 20, 110
    s.append(text(ox, oy - 12, "Top view, as the board is drawn (component side)", 15, weight="bold"))
    v, P = board_view(parts, segs, vias, ox, oy, k, False)
    s += v
    u4, u5 = parts["U4"], parts["U5"]
    # the bodge parts (schematic routes): soldered on the bottom, drawn here in the top view's place
    a1 = P(*pin(u4, 4)); a2 = P(*pin(u4, 12)); c = P(*pin(u5, 1)); g = P(*pin(u5, 7))
    for (x, y), lab in ((a1, "U4 pin 4  POUT_H"), (a2, "U4 pin 12  LOAD_H"), (c, "U5 pin 1"), (g, "U5 pin 7  GND")):
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#a33" stroke-width="3"/>' % (x, y, 1.3 * k))
    for (x, y), t in ((a1, "A"), (a2, "B"), (c, "C"), (g, "D")):
        s.append(tag(x + 1.3 * k + 6, y - 1.3 * k, t))
    tx, ty = P(45.3, 33.6)                     # in the clear gap between U6's and U4's pads, below the track's end
    s.append(line(P(*CUT)[0], P(*CUT)[1] + 0.8 * k, tx, ty - 13, "#a33", 1.5)); s.append(tag(tx, ty, "X"))
    # where the diodes and the resistor would hang (schematic: wires on the bottom, the parts flat on the board)
    dy = oy + 26.0 * k + 40                  # a row below the drawn region
    J = (c[0] - 25, dy + 30)                 # the joint: both cathodes and the 10k, wired to U5 pin 1
    s.append(poly([c, (c[0] - 25, c[1]), J], "#a33", 2, dash="6 4")); s.append(dot(*J, fill="#a33"))
    s.append(poly([a1, (a1[0], dy + 30)], "#a33", 2, dash="6 4"))
    s.append(diode(a1[0], dy + 30, J[0], "BAT85, band toward U5 pin 1 (anode at U4 pin 4)"))
    s.append(poly([a2, (a2[0], dy + 80)], "#a33", 2, dash="6 4"))
    s.append(diode(a2[0], dy + 80, J[0] + 40, "BAT85, band toward U5 pin 1 (anode at U4 pin 12)"))
    s.append(poly([(J[0] + 40, dy + 80), (J[0], dy + 80), J], "#a33", 2, dash="6 4"))
    s.append(resistor_v(g[0], g[1] + 1.3 * k, dy + 30, ""))          # straight down from U5 pin 7 to the joint's wire
    s.append(text(g[0] + 14, (g[1] + dy + 30) / 2 + 4, "10k", 12, fill="#a33")); s.append(dot(g[0], dy + 30, fill="#a33"))
    s.append(text(ox, dy + 112, "The bodge parts, wired on the bottom (routes schematic):", 13, weight="bold", fill="#a33"))
    s.append(text(ox, dy + 130, "Both diodes' bands (cathodes) meet at U5 pin 1; the 10k goes from U5 pin 1 to U5 pin 7 "
                                "(ground).", 12))
    s.append(text(ox, dy + 148, "Dashed red: added wires; the routes are schematic.", 12))
    # legend and notes
    nx = ox + (60.0 - 17.0) * k + 30
    notes = [
        ("Tags", True), ("A  U4 pin 4: POUT_H (a diode's anode)", False), ("B  U4 pin 12: LOAD_H (the other anode)", False),
        ("C  U5 pin 1: both cathodes and the 10k", False), ("D  U5 pin 7: ground, the 10k's other end", False),
        ("X  the cut, if U5 is soldered in (on the bottom)", False), ("", False),
        ("Legend", True), ("red: POUT_H on the top layer (F.Cu)", False), ("blue: POUT_H on the bottom layer (B.Cu)", False),
        ("dashed track: on the far side of the board", False), ("grey dot: the via", False),
        ("square pad: pin 1", False), ("black double bar: the cut", False), ("", False),
        ("The POUT_H track (from the board file)", True),
        ("U5 pin 1 (23.50, 22.00) on the top layer, up to y = 20.88,", False),
        ("then right along y = 20.88, under the top ends of U5 and", False),
        ("U6, 0.2 mm from the D1 track (y = 20.48, same layer);", False),
        ("down at x = 45.16 to the via at (45.56, 24.65), then on the", False),
        ("bottom layer down x = 45.56 and to U4 pin 4 (47.50, 29.62).", False),
        ("", False),
        ("If U5 is in a socket: bend pin 1 out of the socket,", True),
        ("no cut. Solder the two diode cathodes and the 10k to the", False),
        ("lifted pin itself. The pad keeps POUT_H, harmless.", False),
        ("", False),
        ("If U5 is soldered in: cut on the bottom", True),
        ("at about (45.56, 26.6) mm, on the B.Cu run x = 45.56", False),
        ("between the via and U4 pin 4: 2.4 mm from the nearest", False),
        ("other bottom copper (LOAD_L, crossing at y = 24.2).", False),
        ("Not on the top: there the track runs 0.2 mm from D1", False),
        ("(a data line) and under the ends of U5 and U6.", False),
        ("After the cut U5 pin 1 keeps the via and the top track;", False),
        ("solder the diodes' cathodes to U5 pin 1's pad on the bottom.", False),
        ("", False),
        ("Then: an OUT 4 program in RUN mode (the LEDs must follow),", True),
        ("and LOAD mode: each byte loaded shows on the LEDs.", False),
    ]
    yy = oy
    for t, bold in notes:
        s.append(text(nx, yy, t, 12, weight="bold" if bold else "normal")); yy += 18
    # the bottom view, mirrored
    by = dy + 190
    s.append(text(ox, by - 12, "Bottom view (solder side): left and right are swapped, U5 is now on the right", 15,
                  weight="bold"))
    v2, P2 = board_view(parts, segs, vias, ox, by, k * 0.75, True)
    s += v2
    k2 = k * 0.75
    for (n, ref), t in (((4, "U4"), "A"), ((12, "U4"), "B"), ((1, "U5"), "C"), ((7, "U5"), "D")):
        x, y = P2(*pin(parts[ref], n))
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#a33" stroke-width="3"/>' % (x, y, 1.3 * k2))
        s.append(tag(x + 1.3 * k2 + 12, y - 1.3 * k2, t))
    cx, cy = P2(*CUT); s.append(tag(cx + 1.3 * k2 + 12, cy + 1.3 * k2, "X"))
    s.append(text(ox, H - 16, "A note, not a board document: wire routes are schematic; positions in mm as the board file "
                              "gives them (KiCad, y down). Nothing under hardware/ is changed by it.", 11, fill="#555"))
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    for name, svg in (("io-panel-rev-a-load-bodge-circuit.svg", circuit_svg()),
                      ("io-panel-rev-a-load-bodge-placement.svg", placement_svg())):
        open(os.path.join(HERE, name), "w").write(svg + "\n")
        print("wrote", name)
