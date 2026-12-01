# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-01
"""BUSDRV-C's pin map, the firmware's against the board's: fwsim.py (which copies the sketch's SIGS, LINEMAP, BUSPINS
and OCPINS tables) and the sketch's Nano pins (embedded/bus-driver/s5-bus-driver/s5-bus-driver.ino) against
hardware/bus-driver/kicad/rev-c/gen/netlist.py, the netlist the board is made from.

The other BUSDRV-C suites (test_busdrv_c, test_shorts, s5emu's test_buslink_c) take the card's pin map from fwsim.py, so
a board and firmware that disagreed would pass them all. This compares the two directly: every expander pin the
firmware uses, every bus line on the board, which lines the firmware treats as open collector, the expanders' I2C
addresses, and the Nano pins the sketch names. The checker is also run on a copy of the netlist with a planted fault,
which it must find (Product Manager, 2026-12-01, for Ken's "Add BUSDRV-C").

    python3 -m unittest -q test_pinmap_c          (from software/busdrv)
"""
import importlib.util, os, re, sys, types, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
import fwsim

NETLIST = os.path.join(ROOT, "hardware", "bus-driver", "kicad", "rev-c", "gen", "netlist.py")
SKETCH = os.path.join(ROOT, "embedded", "bus-driver", "s5-bus-driver", "s5-bus-driver.ino")
OPEN_COLLECTOR = {"RESET", "INT", "EF", "EF1", "EF2", "EF3", "PAUSE", "DMAIN"}   # pulled low or let go, never driven high
POWER = {"+5V", "GND"}


def board():
    """the board's gen/netlist.py as a module"""
    spec = importlib.util.spec_from_file_location("busdrv_c_netlist", NETLIST)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def pin(port, bit):
    """an MCP23017 (SP) pin: GPA0-7 = 21-28, GPB0-7 = 1-8"""
    return (21 if port == 0 else 1) + bit


def bare(net):
    return (net or "").lstrip("-")


def mismatches(nl):
    """every way the firmware's tables and the board's netlist disagree, as text; [] when they agree"""
    bad = []
    chips = [nl.U1, nl.U2, nl.U3]
    bus = {n for n in nl.POS if n not in POWER}
    # 1. each signal of the sketch's SIGS table sits on the expander pin the firmware uses for it
    for name, (c, p, b, _flags) in fwsim.SIGS.items():
        net = chips[c].get(pin(p, b))
        if net != name:
            bad.append("SIGS %s: U%d GP%s%d is %s on the board" % (name, c + 1, "AB"[p], b, net))
    # 2. LINEMAP, the firmware's place for every bus line, against the board, both ways
    for name, (c, p, b) in fwsim.LINEMAP.items():
        net = chips[c].get(pin(p, b))
        if bare(net) != name:
            bad.append("LINEMAP %s: U%d GP%s%d is %s on the board" % (name, c + 1, "AB"[p], b, net))
    placed = {(c, p, b) for (c, p, b) in fwsim.LINEMAP.values()}
    for c, u in enumerate(chips):
        for p in (0, 1):
            for b in range(8):
                net = u.get(pin(p, b))
                if net in bus and (c, p, b) not in placed:
                    bad.append("bus line %s on U%d GP%s%d is not in the firmware's LINEMAP" % (net, c + 1, "AB"[p], b))
                # 3. the masks: BUSPINS has a bit for every bus line (SC0 included), OCPINS for the open-collector ones
                inbus = bool(fwsim.BUSPINS[c][p] >> b & 1)
                if inbus != (net in bus):
                    bad.append("BUSPINS U%d GP%s%d: %s, the board has %s" % (c + 1, "AB"[p], b, inbus, net))
                oc = bool(fwsim.OCPINS[c][p] >> b & 1)
                if oc != (bare(net) in OPEN_COLLECTOR):
                    bad.append("OCPINS U%d GP%s%d: %s, the board has %s" % (c + 1, "AB"[p], b, oc, net))
    missing = bus - {chips[c].get(pin(p, b)) for (c, p, b) in placed}
    if missing:
        bad.append("bus lines on the board that no expander pin of the firmware reaches: %s" % sorted(missing))
    # 4. the I2C addresses: A0-A2 (pins 15-17) strapped as the sketch's ADDR table (0x20, 0x21, 0x22)
    sketch = open(SKETCH).read()
    addrs = [int(a, 16) for a in re.search(r"ADDR\[3\]\s*=\s*\{([^}]*)\}", sketch).group(1).replace(" ", "").split(",")]
    for c, u in enumerate(chips):
        a = 0x20 | sum((u.get(15 + i) == "+5V") << i for i in range(3))
        if a != addrs[c]:
            bad.append("U%d answers at 0x%02X on the board, the sketch looks for 0x%02X" % (c + 1, a, addrs[c]))
    # 5. the Nano: the sketch's PIN_ defines against the board's nets on the module (KiCad's Arduino_Nano_v3.x: pins
    #    5-15 = D2-D12, 19-26 = A0-A7)
    arduino = dict([(n, "D%d" % (n - 3)) for n in range(5, 16)] + [(n, "A%d" % (n - 19)) for n in range(19, 27)])
    on_board = {arduino[n]: net for n, net in nl.NANO.items() if n in arduino}
    want = {"PIN_INT_U1": "INT_U1", "PIN_INT_U2": "INT_U2", "PIN_XRST": "XRST", "PIN_INT_U3": "INT_U3",
            "PIN_PROBE1": "PROBE1_IN", "PIN_CLK": "CLK_D9", "PIN_PROBE2": "PROBE2_IN", "PIN_SENSE": "BUS_SENSE"}
    for define, net in want.items():
        m = re.search(r"#define\s+%s\s+(A?\d+)\b" % define, sketch)
        if not m:
            bad.append("the sketch has no %s" % define); continue
        where = m.group(1) if m.group(1).startswith("A") else "D" + m.group(1)
        if on_board.get(where) != net:
            bad.append("%s = %s in the sketch: the board has %s there (%s is on %s)" % (
                define, where, on_board.get(where), net, [k for k, v in on_board.items() if v == net]))
    if (on_board.get("A4"), on_board.get("A5")) != ("SDA", "SCL"):       # the Nano's I2C (Wire) is fixed on A4 / A5
        bad.append("I2C: the board has %s / %s on A4 / A5" % (on_board.get("A4"), on_board.get("A5")))
    return bad


class PinMap(unittest.TestCase):
    def test_the_firmware_matches_the_board(self):
        self.assertEqual(mismatches(board()), [])

    def test_a_planted_fault_is_found(self):
        """the checker must see a fault: two bus lines swapped on U2, then an expander's address strap moved, then the
        CLK OUT net moved to another Nano pin, each on a copy of the netlist"""
        nl = board()
        for plant in ("swap", "addr", "nano"):
            bad = types.SimpleNamespace(POS=nl.POS, U1=dict(nl.U1), U2=dict(nl.U2), U3=dict(nl.U3), NANO=dict(nl.NANO))
            if plant == "swap":
                bad.U2[pin(0, 4)], bad.U2[pin(0, 5)] = nl.U2[pin(0, 5)], nl.U2[pin(0, 4)]     # -MRD <-> -MRW
            elif plant == "addr":
                bad.U3[15] = "+5V"                                                            # U3 at 0x23
            else:
                bad.NANO[12], bad.NANO[13] = None, "CLK_D9"                                   # CLK OUT on D10
            self.assertTrue(mismatches(bad), plant)


if __name__ == "__main__":
    unittest.main()
