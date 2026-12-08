# Bus board Rev D: an introduction, with pictures

The bus board is the backplane: the board that lies flat in the machine, with a row of sockets that every card stands
in. It has no chips on it. What it does is join the same pin of every socket together, bring in the power, and hold
the bus lines that select or enable something at a safe level when no card drives them. Rev D is the new bus board of 2026, with eight 36-pin slots and
its own 5 V supply. It was ordered on 2026-12-02 and **is not built yet**: everything on this page is the design,
checked in a simulation of the board with five cards plugged in, not yet on a real board.

This page explains the board with pictures, for two readers: an electronics builder who reads schematics, and a
hobbyist who knows what a resistor, a regulator and a socket are. Neither needs to have seen System-5 before. What each
bus line means is in [The System-5 bus](bus.md); this page is about the board that carries them. The full theory of
operation is [Bus board Rev D: theory of operation](bus-board-rev-d.md); the design files are listed at the end.

![The bus board Rev D, a 3D render with its parts, the power section at the left and eight slots](../../hardware/bus/kicad/rev-d/s5bus-d-populated-render-top.png)

*The bus board Rev D as KiCad draws it with its parts fitted (the board is not built, so there is no photo), seen from
above as it lies in the machine. The power section is at the left: the barrel jack, the regulator, the screw terminals,
the power switch and the PWR LED. Then the eight slots, SLOT 1 to SLOT 8, each a 36-pin socket with its lines named
beside it, ground at the bottom end. The arrows under the slots point the way the cards' parts face.*

![The bus board Rev D drawn from its layout, each area tinted in its colour, with a colour key underneath](images/bus-board-d-areas.png)

*The same board drawn from its layout, seen the same way. Each area is outlined in the colour the table in section 2
gives it; the power picture in section 4 uses the same colours. One slot is drawn large in section 3.*

## 1. Where the board sits in the machine

![The machine seen from its front edge: the bus board lying flat, a card standing in each of its eight slots with its parts facing left, an adapter plugged in at the left; the 25.4 mm and 31.75 mm between slots marked](images/bus-board-d-in-the-machine.svg)

*The machine seen from the front edge of the bus board, to scale along the board. The cards are drawn alike; real
cards differ in height and in their parts. The power parts at the left stand one behind another; each is drawn at its
place and width along the board.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05. It is a card system: each card has a
single row of pins along one edge, and stands upright in a socket of the backplane. Every card sees the same wires.

**The backplane in the machine today** is Ken's 2009 board. It is as simple as a
backplane can be:

- six 36-pin sockets, every pin of each joined to the same pin of the others;
- nothing else on it: no regulator, no capacitors, no resistors;
- a power connector that, on the copper, reaches ground only: +5 V comes in by a wire, or through a slot
  ([The System-5 bus](bus.md));
- its 36 positions have the 30 lines of the 2005 bus in the middle, with `-EF1` to `-EF3` at one end and three more
  lines (named INP, OUT and EXP in its drawing, used by no card) at the other, so a 30-pin card fits the middle 30.

Its bareness showed in October 2026: with the CPU card out and the bus driver testing the other cards, nothing held
`-RESET`, `-INT` and `-EF` high: they floated, and read low; the 6845 video card sat in reset with a blank screen until a 10k resistor
from `-RESET` to +5 V was added ([Bus driver card: an introduction](bus-driver-card-intro.md), section 8).

**Rev D** is the board for the 2026 machine: the new set of boards ordered on 2026-12-02 (bus board Rev D, CPU Rev D,
the IO panel, the front panel, the 6845 keyboard card (6845 video Rev B-Clean-Keyboard), the bus driver Rev C), with the
memory card Rev E (built in 2026) and the IDE/CF card Rev A (built in 2005). The front panel is not a bus card: it
hangs on a ribbon cable from the IO panel. Rev D's 36-pin cards **do not fit the 2009 board**: Rev D puts the 30-pin
bus at one end of the slot and all six new lines beyond +5 V (section 3), so on the 2009 board, where the 30 lines are
three positions further along, a 36-pin card's +5 V pin would meet the data line D2.

## 2. The board at a glance

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fee2e2;border:3px solid #b91c1c;border-radius:3px"></span> **Power in** | red | J9 (barrel jack), D2 (SB540 Schottky diode; not the data line D2), C10 (47 µF), U1 (TSR 3-2450N regulator) | 7-15 V from an adapter, made into 5 V |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fff1f2;border:3px solid #e11d48;border-radius:3px"></span> **or outside 5 V** | red, lighter | J10 (two screw terminals) | a regulated 5 V supply, wired in |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Choice and switch** | orange | JP1 5V SOURCE, SW1 POWER, C1 (220 µF), D1 PWR with R1 (470) | picks one source, switches it, shows it |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **The slots** | grey | J1-J8 (36-pin sockets), C2-C9 (0.1 µF, one per slot) | the bus |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dcfce7;border:3px solid #15803d;border-radius:3px"></span> **Pull resistors** | green | RN1-RN4 (10k packs) | hold 24 of the 34 signal lines at a safe level when nothing drives them (section 5) |
| **Mounting** | (not tinted) | H1-H8 (M3 holes) | four along each long edge |

The board is 244.35 × 116 mm, two copper layers.

## 3. A slot, position by position

![One slot drawn twice, positions 1 (ground) at the bottom to 36 (-PAUSE) at the top, each named; the silkscreen bracket round positions 1-30 with its triangle at the +5 V end; at the left a 30-pin card over positions 1-30, at the right a 36-pin card over all 36](images/bus-board-d-slot.svg)

*One slot, seen from above as in the render, with a 30-pin card (left) and a 36-pin card (right) standing in it. The
grey block is the card's parts, on the side facing the power end.*

Each slot is a single-row socket, 36 positions on 0.1-inch (2.54 mm) centres. **Positions are counted from the ground
end** (Ken, 2026-11-18):

| Position | Lines |
|---|---|
| 1 | ground |
| 2-29 | the 28 signals of the 2005 bus: N0, N1, `-RESET`, `-VMA`, `-EF`, N2, `-INT`, A7-A0, `-MRW`, `-MRD`, TPB, TPA, Q, D7-D0 |
| 30 | +5 V |
| 31, 32, 33 | `-EF1`, `-EF2`, `-EF3` |
| 34 | `-DMAIN` |
| 35 | SC0 |
| 36 | `-PAUSE` |

(The full order, position by position, is on the silkscreen beside each slot, and in [The System-5 bus](bus.md), "The
36-pin extension".)

**A 30-pin card** (the memory card Rev E and the IDE/CF card Rev A, which the 2026 machine keeps) plugs in **flush with the ground end**:
its 30 pins land on positions 1-30, and the six new positions stay empty. A 2005 card numbers its own pins the other
way, +5 V as its pin 1; it is the same wire.

**A 36-pin card** (CPU Rev D, the IO panel, the 6845 keyboard card, the bus driver Rev C) fills the slot.

**Two marks against a card put in wrong.** A single-row socket would take a card shifted along it, or turned round. So
the silkscreen draws a bracket round positions 1-30 of each slot, with a filled triangle at the +5 V end, for a 30-pin
card; and an arrow, COMPONENT SIDE, under each slot shows which way the cards' parts face (towards the power end).

**Spacing.** The slots are 1.0 inch (25.4 mm) apart, as on the 2009 board, which leaves 21.3 mm for each card's parts.
Slots 7 and 8 are 1.25 inches apart (Ken: "only that one space"), so the card in slot 8 has 27.6 mm, for the tallest
card. Each slot has a 0.1 µF capacitor at its end.

**Each bus line is one straight track** on the bottom layer, across all eight slots; the top layer is one ground pour.

## 4. Power

![The power path: the adapter into J9, through D2 and U1 to JP1's REG pin; the screw terminals J10 to JP1's EXT pin; JP1's middle pin through SW1 to the +5 V of every slot, with C1 and the PWR LED after it; below, JP1 with its shunt on REG and on EXT](images/bus-board-d-power.svg)

*The power path, checked against the board's wiring list. Ground, which every part shares, is not drawn.*

There are two ways to power the bus, and one shunt picks between them.

**From an adapter (REG).** **J9** takes a plug from any 7-15 V DC adapter, centre positive (9 V or 12 V, 2 A or more, is
the usual choice). **D2**, a Schottky diode in series (a part, not the data line of the same name), passes current only the right way: a plug wired the wrong way
round reaches nothing. **U1**, a TRACO TSR 3-2450N, is a switching regulator in the shape of a 7805: 5 V out, up to 3 A.
It limits a short circuit and recovers by itself, so there is no fuse. C10 (47 µF) steadies its input. It allows at
most 820 µF on its output, so no card should add a large capacitor.

**From an outside 5 V supply (EXT).** **J10**, two screw terminals (pin 1 +5 V, pin 2 ground), takes a regulated 5 V
supply. Nothing protects this input: a supply wired backwards, or set above 5.25 V, reaches every card. Use a regulated,
current-limited supply.

**JP1 5V SOURCE** is a three-pin header with one shunt: REG (pins 1-2) or EXT (pins 2-3). One shunt can never join the
two supplies (Ken's choice). With no shunt the bus has no power.

**SW1 POWER**, a toggle, switches whichever source JP1 picked onto the +5 V row of every slot (Ken: the switch after the
jumper, so it switches either). So the whole machine's current passes through it: up to U1's 3 A from the adapter, or
whatever the outside supply gives, up to the machine's worst case of 3.4 A (below). After it come **C1**, 220 µF of bulk capacitance, and the **PWR LED** (D1, with R1).

The power parts run down the left end in that order, so no feed crosses another, and the tall ones stand to the left of
slot 1's card.

**How much the machine draws.** The machine's own estimate ([System-5 system overview](system.md), "The 2026 machine:
settings for the next order") is about 1.7 A typical and 3.4 A worst case (every chip at its data-sheet maximum at
once, which a real machine does not reach), against U1's 3 A. The advice there: measure the current card by card at
bring-up, and above about 2.5 A power the bus from an outside 5 V supply. The +5 V row is 1.5 mm wide; 2.5 A drawn at
slot 8 would lose about 0.15 V along it.

## 5. Why a bus line needs a resistor

![An open-collector line twice: at the left with a 10k resistor to +5 V and three cards' outputs, each a switch to ground; at the right the same line with no resistor, floating, with a question mark](images/bus-board-d-pullup.svg)

*Each card's open-collector output acts as a switch to ground. With the resistor, the line has a level when every
switch is open; without it, it has none.*

A line that no card drives **floats**: its voltage is whatever stray charge leaves it at, and a chip reading it may see
0, 1, or something in between. On the 2009 board every line floats when nothing drives it. Rev D gives every line that
matters a resistor, 10k, that sets its level when nothing else does, and that any card driving it overrides easily.

| Pack | To | Lines | Why |
|---|---|---|---|
| **RN1** | +5 V | D0-D7 | a read where no card answers gives FF, the same every time |
| **RN2** | +5 V | `-EF`, `-EF1`, `-EF2`, `-EF3`, `-PAUSE`, `-DMAIN`, `-INT`, `-RESET` | these are open collector: cards only pull them low, so something must pull them high |
| **RN3** | ground | N0, N1, N2, TPA, TPB | with no master, no port is selected and no timing pulse happens |
| **RN4** | +5 V | `-VMA`, `-MRD`, `-MRW` | with no master, no memory is selected, no read and no write |
| (none) | | A0-A7, Q, SC0 | only the CPU card drives them (or the bus driver in its place); with no master they float, which does no harm, because the lines above keep every card from acting on them |

So with the CPU card out, the bus rests in a state where **no card is selected, no card drives the data lines and
nothing is written**, and the open-collector lines rest high. That is the state the bus driver starts from when it
plays the 1802.

These resistors only set idle levels. The board has no termination of the high-frequency kind (no series resistors or
RC networks on any line).

## 6. Mounting

Eight M3 holes, four along each long edge, hold the board in a case. No copper comes within 4 mm of a hole's centre, so
a metal screw touches only bare board. The board is 116 mm deep so that a 30-pin card, flush with the ground end, still
stands entirely over it. A 30-pin card sits 7.6 mm nearer the ground end than a 36-pin card's centre line, and its
board reaches past its connector there (the memory card Rev E by 11.3 mm), so it is the 30-pin card that sets the
depth at that end.

## 7. What is known, and what is not

- **Ordered at JLCPCB on 2026-12-02, not built.**
- **Tested by simulation:** a simulation program reads the board from its netlist and plugs five cards into
  its sockets pin by pin, each card from its own netlist (CPU Rev D, memory Rev E, the 6845 keyboard card, the IO panel,
  IDE/CF Rev A). A program that uses every bus line runs, and is compared cycle by cycle with the emulator. Its tests
  then damage the board on purpose (each slot position opened, neighbours swapped, a slot turned or shifted,
  neighbouring lines shorted, a resistor or the supply path missing) and check that each fault is noticed. The
  simulation found one fault on another card: the IO panel's load-request flip-flop could power up set, since put
  right.
- **For the built board:** the bus driver Rev C has two check plans for it: one for the pull-ups, the
  pull-downs and the six new lines, and the short finder (every line against every other, after the 288 socket
  joints are soldered). Both have run only in the simulator.
- **Not yet proven:** SW1's contact rating. SW1 is a Marquardt M9040P; distributors list the standard 9040-series
  toggles at 5 A 48 V AC and about 4 A 30 V DC (the data sheets could not be read), which covers U1's 3 A and the
  machine's 3.4 A worst case from an outside supply, but the gold low-level versions are for 0.4 VA only: check the
  part number on the switch fitted. **Its ON direction:** the silkscreen prints ON at the lever-up end (towards J9),
  from the rule that a toggle closes the contact on the side away from its lever; still to be checked on a real
  switch before the board is trusted. Also: where the card supports go; the cards' total current; the socket height
  against the card guides.

## Where to read more

- [Bus board Rev D: theory of operation](bus-board-rev-d.md): every part, the layout and the tests.
- `hardware/bus/kicad/rev-d/`: the design files (schematic, board, wiring list `reports/netlist.net`), with
  `README.md`, the full record, decision by decision. The pictures on this page were checked against that board and
  wiring list.
- `hardware/bus/kicad/rev-2009/`: the 2009 board.
- `software/busdrv/busboard.py`: the simulation of section 7, the board with five cards in its sockets.
- `software/busdrv/bringup.py`: the bus driver's check plans, `bus36` (the resistors and the six new lines) and
  `shorts`.
- `hardware/FABRICATED.md`: when each board was ordered and built.
- [The System-5 bus](bus.md): what every line means, the 36-pin extension and its rules.
- [Bus driver card: an introduction](bus-driver-card-intro.md): the card that tests a bare bus board.
