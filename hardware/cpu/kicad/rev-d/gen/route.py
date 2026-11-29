#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-17
"""route.py dsn|import - Freerouting in and out for CPU Rev D (run with KiCad's Python; gen/build.sh does).

  dsn     ../cpu-rev-d.dsn from the unrouted board: tools/kicad/kicad_route.py export_dsn (the GND pours left out, so
          Freerouting routes GND as tracks too; the project's Power class, cpu-rev-d.kicad_pro, makes +5V 0.5 mm
          wide), then put in a fixed order (tools/kicad/dsn_order.py, as VIDEO-G's), so the board routes the same
          way every time. ROUTE_SEED below, or the ROUTE_SEED environment variable (which wins), shuffles that order
          reproducibly: another seed is another try when one order leaves a net unrouted. 0 = the sorted order.
  import  ../cpu-rev-d.ses back into the board (kicad_route.import_ses: stitch, edge heal, zone fill), then the two
          pour-only keep-outs (POUR_KEEPOUTS below) and the zones filled again
"""
import os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); DEST = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DEST, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "kicad")); import kicad_route, dsn_order
PROJ = "cpu-rev-d"
ROUTE_SEED = 1          # 2026-11-22, with the boot reset's parts (U11 in a fourth column, U12, R9, R10; the LEDs'
                        # resistors 7 mm nearer the LEDs): seed 1 routes every net; 0 leaves three links open (+5V,
                        # DMA_IN, D0). Until then 0 (2026-11-18: JP1 at the top edge, the EF blocks moved, the 9070-1W)

# Two pour-only keep-outs (GND fill not allowed; tracks, vias and pads are), added after routing (2026-11-27). Where a
# 0.2 mm track passes a 2.54 mm header's pad 1.8 mm from its centre, the GND pour squeezed between the pad's and the
# track's clearances ran on past a neck under 0.127 mm into a dead-end piece about 0.8 x 0.5 mm, which pcb-check's
# INDEPENDENT warns about (Ken, 2026-11-27, through the Product Manager: "fix them", in place of his "leave them as is"
# of 2026-11-25). Each is a box along the track, 0.3 to 1.3 mm off its centre line on the pad's side, from the dead
# end's far side to 0.5 mm past the narrowest point, so the pour that stays ends 0.36 mm wide there. Not in
# make_board.py: KiCad exports a rule area to Freerouting as a routing keep-out, so the route would change with them.
# They belong to these two tracks: after a new route (another seed, a moved part), see that pcb-check's INDEPENDENT
# still passes with no warning, and move or drop them.
#   (layer, foot: the point of the track's centre line nearest the pad, along: the track's direction,
#    toward: from the foot to the pad, s0, s1: the box's ends along the track from the foot, mm)
R2 = 0.5 ** 0.5
POUR_KEEPOUTS = [
    ("F.Cu", (129.27, 20.81), (R2, R2), (-R2, R2), -1.5, 0.5),   # CLOCK (128, 19.54)-(131, 22.54) past JP1 pin 3
    ("B.Cu", (80.63, 104.75), (R2, R2), (R2, -R2), -0.5, 2.0),   # -EF (74.7, 98.82)-(81.9, 106.02) past JP2 pin 5
]


def pour_keepouts(pcb):
    b = pcbnew.LoadBoard(pcb); MM = pcbnew.FromMM
    for layer, foot, along, toward, s0, s1 in POUR_KEEPOUTS:
        k = pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetLayer(b.GetLayerID(layer))
        k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowZoneFills(True)
        k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        o = k.Outline(); o.NewOutline()
        for s, w in ((s0, 0.3), (s1, 0.3), (s1, 1.3), (s0, 1.3)):
            o.Append(MM(round(foot[0] + s * along[0] + w * toward[0], 3)), MM(round(foot[1] + s * along[1] + w * toward[1], 3)))
        b.Add(k)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(pcb, b)
    print("pour keep-outs: %d added, zones filled" % len(POUR_KEEPOUTS))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    pcb = os.path.join(DEST, PROJ + ".kicad_pcb")
    if cmd == "dsn":
        kicad_route.export_dsn(pcb)
        dsn = os.path.join(DEST, PROJ + ".dsn")
        seed = os.environ.get("ROUTE_SEED")
        seed = int(seed) if seed not in (None, "") else ROUTE_SEED
        t = open(dsn).read()                            # read first: opening it to write empties it
        open(dsn, "w").write(dsn_order.fixed(t, seed))
        print("dsn: fixed order, route seed", seed)
    elif cmd == "import":
        kicad_route.import_ses(pcb, os.path.join(DEST, PROJ + ".ses"))
        pour_keepouts(pcb)
    else:
        sys.exit(__doc__)
    sys.stdout.flush(); os._exit(0)                     # skip pcbnew's exit hang (the work is saved)


if __name__ == "__main__":
    main()
