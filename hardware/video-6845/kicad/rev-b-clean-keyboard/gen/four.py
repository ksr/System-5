#!/usr/bin/env python3
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-28
"""four.py - the card on four layers, ready to route (Ken, 2026-11-28: "reroute on 4 layers", then "Full re-route").
Run with KiCad's Python after gen/make_board.py, which leaves every part where it stands and every pad on its schematic
net, with Rev B's 2005 copper on it. Here:

  1. every track and via goes: the card is routed again from its netlist, the parts where they are
  2. four copper layers: F.Cu and B.Cu signals, In1.Cu a solid GND plane, In2.Cu a solid VCC plane (the stack-up of
     memory Rev E and VIDEO-G); every GND and VCC pad reaches its plane through a thermal relief, so the card has no
     supply track at all (the widened 2005 supply tracks of gen/power.py are gone with the rest)
  3. the card-support strips (hardware/BUILD-RULES.md: 3.00 x 0.15 in along the top and bottom edges as drawn, from
     the bus edge; keyboard.strips) are keep-outs on all four layers: no track, via or plane copper there. Named
     "card guide", as VIDEO-G's are, so the silkscreen placer keeps its labels out of them too

The independent review of 2026-11-28 (V45-S1) found 37 pieces of copper in those strips; on two layers, with Rev B's
copper locked, no routing order kept them clear (seeds 0-11 each left 3 to 7 connections with no way)."""
import os, sys
import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__)); DEST = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DEST, "..", "..", "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools", "kicad"))
import keyboard as K
import kicad_route
PCB = os.path.join(DEST, K.NEW + ".kicad_pcb")
MM, T = pcbnew.FromMM, pcbnew.ToMM
PLANES = (("In1.Cu", "GND"), ("In2.Cu", "VCC"))


def main():
    forms = kicad_route.top_forms(open(PCB).read())
    keep = [f for f in forms if not f.startswith(("(segment", "(via", "(arc"))]
    gone = len(forms) - len(keep)
    open(PCB, "w").write("(kicad_pcb\n\t" + "\n\t".join(keep) + "\n)\n")
    b = pcbnew.LoadBoard(PCB)
    b.SetCopperLayerCount(4)
    for lname, _ in PLANES:
        b.SetLayerType(b.GetLayerID(lname), pcbnew.LT_POWER)
    cu = pcbnew.LSET()
    for l in (pcbnew.F_Cu, pcbnew.B_Cu, b.GetLayerID("In1.Cu"), b.GetLayerID("In2.Cu")):
        cu.AddLayer(l)
    eb = b.GetBoardEdgesBoundingBox()
    l, t, r, bt = T(eb.GetLeft()), T(eb.GetTop()), T(eb.GetRight()), T(eb.GetBottom())
    for lname, net in PLANES:
        ni = b.FindNet(net); assert ni is not None, "no net %s on the board" % net
        z = pcbnew.ZONE(b); z.SetLayer(b.GetLayerID(lname)); z.SetNet(ni); o = z.Outline(); o.NewOutline(); i = 0.5
        for x, y in ((l + i, t + i), (r - i, t + i), (r - i, bt - i), (l + i, bt - i)):
            o.Append(MM(x), MM(y))
        z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.2)); z.SetThermalReliefGap(MM(0.3))
        z.SetThermalReliefSpokeWidth(MM(0.4)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetZoneName(net + " plane")
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        b.Add(z)
    for x0, y0, x1, y1 in K.strips((l, t, r, bt)):
        z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName("card guide"); z.SetLayerSet(cu)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        o = z.Outline(); o.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(MM(x), MM(y))
        b.Add(z)
    pads_in = [f.GetReference() + "." + p.GetNumber() for f in b.GetFootprints() for p in f.Pads()
               for x0, y0, x1, y1 in K.strips((l, t, r, bt))
               if x0 < T(p.GetPosition().x) < x1 and y0 < T(p.GetPosition().y) < y1]
    if pads_in:
        sys.stdout.flush(); print("STOP: pads inside a card-support strip:", pads_in); os._exit(1)
    pcbnew.SaveBoard(PCB, b)
    b = pcbnew.LoadBoard(PCB); b.BuildConnectivity()
    print("four layers: %d tracks and vias taken off; In1.Cu GND, In2.Cu VCC planes; the two card-support strips kept clear "
          "on every layer; %d connections to route" % (gone, b.GetConnectivity().GetUnconnectedCount(False)))
    sys.stdout.flush(); os._exit(0)


if __name__ == "__main__":
    main()
