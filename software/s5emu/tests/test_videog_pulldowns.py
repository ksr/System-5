# Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-11-29
"""The pull-downs of VIDEO-G TEXT and GFX against the inputs they hold low: a static DC check on the boards' netlists.

The netlist emulator cannot see this. It takes a resistor network for a weak pull of its net to a logic value, whatever
the resistance and whatever the inputs on the net take, so a 10k pull-down reads 0 into a 74LS input as readily as
into a 74HCT one (the independent review of 2026-11-28, VG-S1 and its line 17). A 74LS input sources current when low,
and through 10k that current lifts the net to 2 V; a 74HCT input takes a microamp. So this check does it by Ohm's law:
for every net pulled to GND by a resistor, the worst-case low-level input current of every logic input on it, times
the resistance, must stay under the inputs' VIL max.

It stands for TEXT's JP1 MONITOR left open (MONITOR: RN3 10k to GND, read by IC8): open must read 0, NTSC, as the
manual says. It does with IC8 a 74HCT244; with the 74LS244 first drawn it would have read 1, IBM 5151 (the review).

The figures (worst case; the 74LS ones at VI = 0.4 V, the HCT ones over temperature at VCC 5.5 V), from the makers'
data sheets, read 2026-11-29:
  SN74LS244 IIL -0.2 mA, VIL max 0.8 V         TI SDLS144D   https://www.ti.com/lit/ds/symlink/sn74ls244.pdf
  SN74LS32  IIL -0.4 mA, VIL max 0.8 V         TI SDLS100    https://www.ti.com/lit/ds/symlink/sn74ls32.pdf
  SN74LS10  IIL -0.4 mA, VIL max 0.8 V         TI SDLS035    https://www.ti.com/lit/ds/symlink/sn74ls10.pdf
  SN74HCT244 II +/-1 uA (0.1 at 25 C), VIL 0.8 TI SCLS175I   https://www.ti.com/lit/ds/symlink/sn74hct244.pdf
  SN74HCT32  II +/-1 uA (0.1 at 25 C), VIL 0.8 TI SCLS064G   https://www.ti.com/lit/ds/symlink/sn74hct32.pdf
  CD74HCT10  II +/-1 uA (0.1 at 25 C), VIL 0.8 TI SCHS404    https://www.ti.com/lit/ds/symlink/cd74hct10.pdf
  ATmega328P I/O pin IIL / IIH 1 uA, VIL max 0.3 VCC, internal pull-up RPU 20-50k   Microchip 7810D-AVR-01/15
             (the automotive data sheet, section 28.2, DC characteristics; the commercial one, DS40002061, was not read)
An input read with its own pull-up on is not a leakage of 1 uA: GFX's IC11 (the ATmega) reads MSTRAP (PD7, pin 13)
with INPUT_PULLUP in strap_mouse() (embedded/video-g-ps2), so R6 and the pull-up make a divider. PULLUPS below names
such pins, at RPU's minimum (the strongest pull-up, the worst case), and the net's voltage is solved with it:
V = (the inputs' currents + VCC / RPU) x (R parallel RPU), checked at VCC 4.5, 5.0 and 5.5 V. R6 = 4.7k gives
0.19 VCC (0.95 V at 5 V) against VIL 0.3 VCC; 22k would give 0.52 VCC and read 1 (QA, 2026-11-29).
  74LS08 / 74LS20 and 74HCT08 / 74HCT20 are taken as their families' gates above (TI's LS gates 0.4 mA, HCT 1 uA).
A part not in IIL fails the check rather than pass unseen.
"""
import os, re, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from s5emu.netlist import Netlist                                        # noqa: E402

BOARDS = os.path.join(HERE, "..", "..", "..", "hardware", "video-g", "kicad")
# value of the part -> (worst-case current an input sources when held low, A; its VIL max, V)
IIL = {
    "74LS244": (0.2e-3, 0.8), "74LS32": (0.4e-3, 0.8), "74LS10": (0.4e-3, 0.8), "74LS08": (0.4e-3, 0.8), "74LS20": (0.4e-3, 0.8),
    "74HCT244": (1e-6, 0.8), "74HCT32": (1e-6, 0.8), "74HCT10": (1e-6, 0.8), "74HCT08": (1e-6, 0.8), "74HCT20": (1e-6, 0.8),
    "ATmega328P-PU": (1e-6, None),                                       # VIL = 0.3 VCC: VIL_FRACTION
}
VIL_FRACTION = {"ATmega328P-PU": 0.3}                                     # a VIL given as a fraction of VCC
# inputs read with their internal pull-up on: (value, pin) -> RPU min, ohms, and why
PULLUPS = {("ATmega328P-PU", "13"): (20e3, "PD7, MSTRAP: strap_mouse() reads it with INPUT_PULLUP")}
VCCS = (4.5, 5.0, 5.5)


def ohms(value):
    """'10k x5' -> 10000.0; '4.7k' -> 4700.0; '330' -> 330.0"""
    m = re.match(r"([\d.]+)\s*([kKmM]?)", value)
    return float(m.group(1)) * {"": 1, "k": 1e3, "K": 1e3, "m": 1e6, "M": 1e6}[m.group(2)]


def pulldowns(nl):
    """-> [(resistor, ohms, net, [(ref, pin, value)])]: every net a resistor or network pulls to GND, with the logic
    inputs on it (headers, connectors and the resistor itself left out: they take no current)"""
    out = []
    for ref, part in sorted(nl.parts.items()):
        if not re.match(r"RN?\d", ref):
            continue
        pins = {p: nl.pins[(r, p)][0] for (r, p) in nl.pins if r == ref}
        if "GND" not in pins.values():
            continue
        for p, net in sorted(pins.items()):
            if net == "GND":
                continue
            loads = [(r, pp, nl.parts[r].value) for (r, pp) in nl.nets[net]
                     if r != ref and nl.pintype.get((r, pp)) in ("input", "bidirectional")]
            out.append((ref, ohms(part.value), net, loads))
    return out


def worst(nl, vcc=5.0):
    """-> {net: (volts the pull-down lets it rise to at this VCC, the lowest VIL max on it, its loads)}; an input read
    with its own pull-up (PULLUPS) is a resistor to VCC; raises on an unknown part"""
    out = {}
    for ref, r, net, loads in pulldowns(nl):
        unknown = [v for _, _, v in loads if v not in IIL]
        if unknown:
            raise KeyError("%s on %s: no input figures for %s (add them from the data sheet)" % (ref, net, unknown))
        g, i = 1.0 / r, 0.0                                                # conductance to GND, current into the net
        for _, pin, v in loads:
            i += IIL[v][0]
            if (v, pin) in PULLUPS:
                rpu = PULLUPS[(v, pin)][0]
                g += 1.0 / rpu; i += vcc / rpu
        vils = [IIL[v][1] if IIL[v][1] is not None else VIL_FRACTION[v] * vcc for _, _, v in loads]
        out[net] = (i / g, min(vils, default=None), loads)
    return out


def board(name):
    return Netlist(os.path.join(BOARDS, name, "reports", "netlist.net"))


class PullDowns(unittest.TestCase):
    def test_every_pull_down_holds_its_inputs_low(self):
        for name in ("text-1.0", "gfx-1.0"):
            for vcc in VCCS:
                for net, (v, vil, loads) in worst(board(name), vcc).items():
                    if vil is not None:
                        self.assertLess(v, vil, "%s %s at VCC %.1f rises to %.2f V, over VIL %.2f V: %s"
                                        % (name, net, vcc, v, vil, loads))

    def test_mstrap_against_the_atmegas_pull_up(self):
        """GFX's R6 4.7k against PD7's pull-up (20k at its strongest): 0.95 V at 5 V, under 0.3 VCC = 1.5 V"""
        v, vil, _ = worst(board("gfx-1.0"))["/MSTRAP"]
        self.assertAlmostEqual(v, 5.0 * 4.7 / 24.7, delta=0.01)
        self.assertLess(v, vil)

    def test_mstrap_with_22k_fails(self):
        """the same strap at 22k: 2.6 V at 5 V against the pull-up, a 1; leakage alone would have said 22 mV"""
        nl = board("gfx-1.0")
        nl.parts["R6"] = nl.parts["R6"]._replace(value="22k")
        v, vil, _ = worst(nl)["/MSTRAP"]
        self.assertGreater(v, vil)

    def test_jp1_open_reads_ntsc(self):
        """MONITOR with no shunt on JP1: RN3's 10k into IC8 alone; it must read 0 (NTSC, status bit 4 = 0)"""
        nl = board("text-1.0")
        v, vil, loads = worst(nl)["/MONITOR"]
        self.assertEqual([(r, val) for r, _, val in loads], [("IC8", "74HCT244")])
        self.assertLess(v, 0.05)                                         # 10k x 1 uA = 10 mV

    def test_the_old_ls_parts_fail_it(self):
        """the parts first drawn (74LS244, 74LS32, 74LS10): the same check refuses them; JP1 open read 5151"""
        nl = board("text-1.0")
        for ref, ls in (("IC8", "74LS244"), ("IC20", "74LS32"), ("IC21", "74LS10")):
            nl.parts[ref] = nl.parts[ref]._replace(value=ls)
        w = worst(nl)
        self.assertGreaterEqual(w["/MONITOR"][0], 2.0)                    # 10k x 0.2 mA: a 74LS input's VIH min, a 1
        for net in ("/MONITOR", "/GDOT", "/XORM", "/MREADY", "/GFXPRES"):
            self.assertGreater(w[net][0], w[net][1], net)

    def test_a_part_without_figures_is_refused(self):
        nl = board("gfx-1.0")
        nl.parts["IC16"] = nl.parts["IC16"]._replace(value="74F08")
        with self.assertRaises(KeyError):
            worst(nl)


if __name__ == "__main__":
    unittest.main()
