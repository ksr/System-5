# KiCad conversions

Generated 2026-10-05 by `tools/eagle_to_kicad_all.py`: every System-5 Eagle design with a Fusion XML export (`eagle/<rev>/fusion-export/`) converted to a KiCad 10 project in the matching `kicad/<rev>/` folder. The Eagle files remain the record of what was built; these projects are derived and regenerated from scratch by the tool. **Proof** = the schematic netlist extracted by KiCad compared pad-for-pad with the netlist embedded in the imported Eagle board (`tools/kicad/compare_netlists.py`). Each project's README has the details and the residual ERC/DRC counts.

**Overlaps** = `tools/kicad/sch_overlaps.py` over all sheets: text/text + text/body + text/line collisions, and items off the drawing frame.

| Eagle design | KiCad project | Built | Proof | ERC | DRC | Overlaps | Off frame | Status |
|---|---|---|---|---|---|---|---|---|
| `bus/eagle/rev-2009/bus` | [`bus-rev-2009`](bus/kicad/rev-2009/) | no | MATCH (36/36 nets) | 62 | 12 + 0 unconnected | 6 | 0 | ok |
| `cpu/eagle/rev-a/cpu2-a` | [`cpu-rev-a`](cpu/kicad/rev-a/) | yes | MATCH (88/88 nets) | 40 | 229 + 0 unconnected | 28 | 0 | ok |
| `ide-cf/eagle/rev-a/ide1-a` | [`ide-cf-rev-a`](ide-cf/kicad/rev-a/) | yes | MATCH (49/49 nets) | 26 | 126 + 0 unconnected | 58 | 0 | ok |
| `io-1861-keyboard/eagle/rev-a/Video` | [`io-1861-keyboard-rev-a`](io-1861-keyboard/kicad/rev-a/) | yes | MATCH (79/79 nets) | 49 | 236 + 0 unconnected | 11 | 0 | ok |
| `memory/eagle/rev-b/mem3-b` | [`memory-rev-b`](memory/kicad/rev-b/) | yes | MATCH (88/88 nets) | 62 | 373 + 0 unconnected | 21 | 0 | ok |
| `memory/eagle/rev-c/mem3-c` | [`memory-rev-c`](memory/kicad/rev-c/) | no | MATCH (92/92 nets) | 54 | 380 + 0 unconnected | 29 | 0 | ok |

## Redrawn schematics (2026-10-26)

Every card in the machine (and the 2026 boards) also has a readable, block-by-block schematic drawn from its proven board netlist, in `<card>/kicad/<rev>/schematic/`: its own KiCad project and PDF, proven pin for pin against the board netlist. The boards are untouched. Tool and status: `tools/kicad/sch/README.md`.

## New boards

- **Bus backplane Rev D (S5BUS-D)**, 2026-10-26: `bus/kicad/rev-d/`, generated (`gen/`), not converted from Eagle; ordered 2026-12-02 (JLCPCB Y60-2000765A), built, first run 2026-12-16.
- **Bus driver Rev A / B / C** (BUSDRV-A 2026-10-06, scrap; BUSDRV-B 2026-10-19, built; BUSDRV-C 2026-11-18, ordered 2026-12-02 (JLCPCB Y57-2000765A), built, first run 2026-12-16):
  `bus-driver/kicad/rev-a/`, `rev-b/`, `rev-c/`, each generated from its `gen/netlist.py`.
- **CPU Rev D**, 2026-10-30: `cpu/kicad/rev-d/`, generated (`gen/`); ordered 2026-12-02 (JLCPCB Y59-2000765A), not built.
- **IO panel Rev A**, 2026-10-30: `io-panel/kicad/rev-a/`, generated (`gen/`); four layers since 2026-11-28; ordered 2026-12-02 (JLCPCB Y62-2000765A), not built.
- **VIDEO-G 1.0 TEXT and GFX**, 2026-11-01: `video-g/kicad/text-1.0/`, `gfx-1.0/`, generated from each board's
  `gen/netlist.py` and `gen/place.py` by `video-g/kicad/common/build.sh`; four layers; held, not ordered (Ken, 2026-12-02).
- **Front panel Rev A**, 2026-11-22: `front-panel/kicad/rev-a/`, generated (`gen/`); ordered 2026-12-02 (JLCPCB Y58-2000765A), not built.
- Memory Rev F and the 6845 Rev B-Clean / B-Clean-Keyboard are made from older boards' files each build: they are
  under "Hand-maintained masters" below.

## Hand-maintained masters (not generated; `MASTER` marker file)

- [`memory/kicad/rev-e`](memory/kicad/rev-e/) — Rev D as a 4-layer board (MEM3-E): built 2026-10-31, the memory card in the machine; see its README. `memory/kicad/rev-d` = the scrap boards as ordered 2026-10-09
- [`video-6845/kicad/rev-b`](video-6845/kicad/rev-b/) — Ken's working card (2005 Rev B), set to 2 layers, part values (IC8 = 74LS163), labels and JLCPCB order files (2026-10-08)
- [`video-6845/kicad/rev-b-clean`](video-6845/kicad/rev-b-clean/) — Rev B-Clean (2026-11-20): Rev B's circuit and copper without the DE-9 and with the 6845's light-pen input tied to ground, every part drawn, the silkscreen redone to the layout rules; made from Rev B's files by `gen/build.sh`; not ordered
- [`video-6845/kicad/rev-b-clean-keyboard`](video-6845/kicad/rev-b-clean-keyboard/) — Rev B-Clean-Keyboard (2026-11-20): Rev B-Clean on the 36-pin bus with VIDEO-G TEXT's PS/2 keyboard section (key at 7802, status at 7804), the RCA and PS/2 jacks together at the front edge; made from Rev B-Clean's files by `gen/build.sh`; since 2026-11-28 a four-layer board (GND and VCC planes) routed afresh from the netlist with every part where it stood (until then Freerouting with Rev B's copper locked, then `gen/route_leftovers.py`); ordered 2026-12-02 (JLCPCB Y61-2000765A, 4 layers), not built
