#!/bin/sh
# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-17 (after hardware/video-g/kicad/common/build.sh)
#
# build.sh - build and check the IO panel Rev A from gen/netlist.py: the schematic and its ERC and netlist, the unrouted 4-layer
#   board (make_board.py: In1.Cu a GND plane, In2.Cu a +5V plane since 2026-11-28), Freerouting on a fixed-order input
#   (route.py; GND and +5V out of its network, so it routes the signals on F.Cu / B.Cu),
#   DRC with the zones refilled and schematic parity, the order files (gerbers, drill, zip read back, render,
#   placement PDF) and tools/preorder_check.py --layers 4, which also redraws schematic/ and rebuilds the book.
#   hardware/io-panel/kicad/rev-a/gen/build.sh
# Needs KiCad 10 and Freerouting 1.9 (~/freerouting/freerouting.jar, or FRJAR). MP = the most Freerouting passes (default
# 100: it stops sooner once every net is routed). ROUTE_SEED (route.py) picks another routing order.
# Before an order the board must also pass pcb-check (hardware/BUILD-RULES.md; pcb-check.ini beside the board).
set -e
G=$(cd "$(dirname "$0")" && pwd); B=$(cd "$G/.." && pwd); ROOT=$(cd "$B/../../../.." && pwd)
PYK=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
CLI=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
FRJAR="${FRJAR:-$HOME/freerouting/freerouting.jar}"; MP=${MP:-100}; P=io-panel-rev-a
q() { grep -v -E 'Fontconfig|traits|Debug|GetWidth called|^$' || true; }
mkdir -p "$B/reports" "$B/logs"; cd "$B"

echo "== $P: schematic, ERC, netlist"
python3 "$G/make_schematic.py"
$CLI sch erc --format json -o reports/erc.json "$P.kicad_sch" 2>&1 | q
$CLI sch export netlist -o reports/netlist.net "$P.kicad_sch" 2>&1 | q

echo "== $P: board, Freerouting"
$PYK "$G/make_board.py" 2>&1 | q
$PYK "$G/route.py" dsn 2>&1 | q
rm -f "$P.ses"
# -mt 0 (2026-11-28, four layers): the autorouter's route alone, about 2 minutes, reproducible; it routes every
# connection. Freerouting 1.9 can cap neither its optimizer's passes nor its time (VIDEO-G GFX: 5 h 20 min on one thread)
java -jar "$FRJAR" -de "$P.dsn" -do "$P.ses" -mt "${MT:-0}" -mp "$MP" > logs/freerouting.log 2>&1
grep -E "Auto-routing was completed|optimization was completed" logs/freerouting.log | tail -2
$PYK "$G/route.py" import 2>&1 | q | tail -4

echo "== $P: DRC"
$CLI pcb drc --format json --refill-zones --schematic-parity -o reports/drc.json "$P.kicad_pcb" 2>&1 | q
python3 - <<EOF
import json, collections
d = json.load(open("reports/drc.json"))
v = d.get("violations", []); u = d.get("unconnected_items", []); p = d.get("schematic_parity", [])
print("DRC: %d errors, %d warnings %s; %d unconnected; parity %d" % (
    sum(x["severity"] == "error" for x in v), sum(x["severity"] != "error" for x in v),
    dict(collections.Counter(x["type"] for x in v)), len(u), len(p)))
EOF

echo "== $P: order files, pre-order check"
$PYK "$ROOT/tools/kicad/kicad_route.py" finish "$B/$P.kicad_pcb" 2>&1 | q | tail -4
$PYK "$ROOT/tools/kicad/print_1to1.py" "$B/$P.kicad_pcb" 2>&1 | q | tail -1     # the board at full size, to lay parts on
rm -rf _dsn_tmp.* 2>/dev/null || true
python3 "$ROOT/tools/preorder_check.py" "$B/$P.kicad_pcb" "$B/$P-gerbers.zip" --layers 4
