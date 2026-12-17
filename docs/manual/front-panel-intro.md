# Front panel: an introduction, with pictures

The front panel is a board for a System-5 built into a case. It does not stand in the bus: it is the front of the
case, and carries the machine's hand controls and lights where a person can reach them. One 50-way ribbon cable joins
it to the IO panel card inside; nothing else is wired to it. It was drawn on 2026-11-22, ordered on 2026-12-02, and
**is not built yet**: everything on this page is the design, checked in the emulator, not yet on a real board.

This page explains the board with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a latch, a gate and a flip-flop are. Neither needs to have seen
System-5 before. Read [IO panel card: an introduction](io-panel-intro.md) first: the front panel shows and switches
that card's lines, and this page does not repeat how they work. The full theory of operation is
[Front panel: theory of operation](front-panel.md); the design files are listed at the end.

![The front panel Rev A, a 3D render of the board with its parts, seen from the front](../../hardware/front-panel/kicad/rev-a/front-panel-rev-a-populated-render-top.png)

*The front panel as KiCad draws it with its parts fitted (the board is not built, so there is no photo), seen from
the front, the way it hangs in a case. Across the top: the four ADDRESS digits, the two DATA digits, and the six
STATUS LEDs with the RESET button. Below them the eight bit LEDs over the eight data toggles, then RUN/RESET, LOAD and
INPUT. The ribbon header J1 is on the back, at the bottom edge (its pins show through).*

![The front panel Rev A drawn from its layout, each area tinted in its colour, with a colour key underneath](images/front-panel-areas.png)

*The same board drawn from its layout, seen from the front. Each area is tinted in the colour the table in section 2
gives it. The ribbon's way to the IO panel is drawn in section 1.*

## 1. Where the panel sits in the machine

![A case seen from the side: the bus board lying flat, cards standing in it with the IO panel in slot 1 at the power end, the front panel upright in front of it, and the ribbon from the IO panel's top edge over and down into J1 on the panel's back](images/front-panel-in-the-case.svg)

*A case seen from the side, not to scale. How the panel is held in a case is not decided; the ribbon's path is the
one the design notes give (this page's section 3 says more).*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05: a backplane lying flat, and cards
standing in its sockets. Its 2026 set of new boards (bus board Rev D, CPU Rev D, the IO panel, a video card with a
keyboard, the bus driver Rev C, and this panel) was ordered on 2026-12-02; the bus board and the bus driver are built and first ran on 2026-12-16.

**Why a separate panel.** The IO panel card has the machine's toggles, LEDs and hex displays on its own top edge, which
is fine on a bench. In a case that edge is out of reach. Ken asked (2026-11-22) for a way to bring all of it, and the
CPU's reset, to the front of a case. The answer is this board, joined to the IO panel by one ribbon.

**Where the IO panel goes.** The cards' parts face the bus board's power end, and the ribbon lies flat, without a
twist, when the IO panel's parts side faces the back of this panel. So the front panel belongs at the power end of the
case, with the IO panel in **slot 1**, the slot nearest it; in a slot at the other end the ribbon would need a fold.
Slot 1 also has no card in front of its parts side, which leaves room for the ribbon's bend (the design notes allow
about 20 mm behind the panel).

**One ribbon, not two.** The first plan had a second cable to the CPU card for its reset. It is not needed: a **boot
reset** is a state of the bus, `-RESET` and `-DMAIN` low together while `-PAUSE` is high, so any card that can pull
those lines can make one ([CPU card Rev D: an introduction](cpu-card-rev-d-intro.md), section 5). The three lines are
on the ribbon, and the panel pulls them itself.

**Words used on this page** are the IO panel page's: active low (a name starting with a minus sign, or ending in
`_L`), open collector, the 1802's four modes (RUN, RESET, PAUSE, LOAD), the boot reset and the CPU card's LOADED flag.
Two more name endings appear here: `_H` is a signal on the board that is high when its job is on (`RESET_H` is high
while `-RESET` is low), and `_N` marks a buffered copy of an active-low line, the same way up (`PAUSE_N` is low while
`-PAUSE` is low). "Open drain" is the CMOS form of open collector; on these lines they behave the same.

**Part numbers and line numbers differ by one.** The parts count from 1, the lines from 0:

| Toggle | LED | Line on the ribbon | Bit |
|---|---|---|---|
| SW8 | LED8 | SW7, OUT7 | 7 |
| ... | ... | ... | ... |
| SW1 | LED1 | SW0, OUT0 | 0 |

SW9-SW12 are not data toggles: SW9 RUN/RESET, SW10 LOAD, SW11 INPUT, SW12 RESET. The address lines are called ADR15-ADR0
on the ribbon and A15-A0 on the silkscreen; An is ADRn.

## 2. The board at a glance

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **ADDRESS** | yellow | U1-U4 (TIL311) | the bus address of the last cycle, A15-A0 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dbeafe;border:3px solid #1d4ed8;border-radius:3px"></span> **DATA** | blue | U5, U6 (TIL311) | the IO panel's output port, D7-D4 and D3-D0 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#e0f2fe;border:3px solid #0369a1;border-radius:3px"></span> **Bit LEDs** | blue, lighter | LED1-LED8, RN1 (1k × 8) | the output port bit by bit |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dcfce7;border:3px solid #15803d;border-radius:3px"></span> **Data toggles** | green | SW1-SW8 (M9040P), RN2 (1k × 8) | the byte for the IO panel's input port, up = 1 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fee2e2;border:3px solid #b91c1c;border-radius:3px"></span> **ELF controls** | red | SW9 RUN/RESET, SW10 LOAD, SW11 INPUT | as on the IO panel |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fecaca;border:3px solid #7f1d1d;border-radius:3px"></span> **RESET button** | dark red | SW12, R7, C1, U7D (74HCT14), U10A and U10B (74HC03) | a boot reset |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffffff;border:3px solid #6b7280;border-radius:3px"></span> **Status LEDs** | white | LED9-LED14, R1-R6, U7 (74HCT14), U8 (74HCT10), U9A (74HCT74) | PWR, Q, PAUSE, RESET, ROM, START FROM RAM |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Ribbon** | grey | J1 (keyed 2×25, on the back) | everything, from and to the IO panel |

62 parts counting the four mounting holes (58 fitted), 7.50 × 3.50 inches, two copper layers, an M3 hole in each corner. Every text on the silkscreen reads the
right way up with the board hanging as drawn.

## 3. The ribbon

![J1 seen from the back of the panel: 50 pins in two rows of 25, each coloured by its group and named, pin 1 at the right of the top row](images/front-panel-ribbon.svg)

*J1 seen from the back of the panel, drawn from the one pin map both boards are made from.*

A straight 50-way ribbon joins the panel's J1 to the IO panel's J3, pin 1 to pin 1. Both boards' design scripts read
the pin map from one file, so the two headers cannot disagree. Checked against the netlist:

| Pins | Lines | Direction | What they do |
|---|---|---|---|
| 1, 2, 49, 50 | +5 V | to the panel | four supply wires |
| 3, 20, 29, 38, 41, 43, 45, 47 | ground | | eight wires, some between the signal groups |
| 4-19 | ADR15 ... ADR0 | to the panel | from the IO panel's address latches to the ADDRESS digits |
| 21-28 | OUT7 ... OUT0 | to the panel | from the IO panel's output latch to the DATA digits and bit LEDs |
| 30-37 | SW7 ... SW0 | to the IO panel | the data toggles, to its input buffer |
| 39 | Q_LED_L | to the IO panel (the panel's LED current) | sunk by the IO panel while Q is high |
| 40 | ROM_LED_L | to the IO panel (the panel's LED current) | sunk by the IO panel while the CPU card's ROM answers |
| 42 | INPUT_L | to the IO panel | the INPUT button, to ground |
| 44, 46, 48 | `-RESET`, `-PAUSE`, `-DMAIN` | both ways | the bus lines themselves, open collector |

J1 is the only part on the back of the board, so the ribbon leaves behind the panel. The design notes reckon that with
the IO panel's parts side facing the panel's back the ribbon lies without a twist; that has not been tried with a real
cable.

**Power.** A TIL311 takes a lot of current: the six on this board about 0.6 A typical and about 1.1 A worst case
(every display at its data-sheet maximum), all of it through the IO panel's +5 V tracks and its header, up to about
0.28 A on each of the four supply wires. The machine's own estimate ([System-5 system overview](system.md), "The 2026
machine: settings for the next order") is about 1.7 A typical with one set of displays, against the bus board's 3 A
regulator. With both sets, the IO panel's and this panel's, it would be about 2.3 A typical and 4.4 A worst case, and
the extra current through the IO panel's tracks and header would leave its own displays less than the 4.5 V they need.
So **fit one set of displays, never both**: an IO panel used with a front panel leaves its own six displays (and its
data toggles) out.

## 4. Displays and LEDs that follow the IO panel

The six TIL311s are wired exactly as the IO panel's: latch strobe and blanking tied low, so each shows its four
inputs. The ADDRESS digits show what the IO panel's address latches hold, including the address of the byte just
loaded in LOAD mode; the DATA digits show its output latch. The bit LEDs are driven by the same output latch, through
RN1, cathodes to ground: lit for a 1.

## 5. The switches

![One data line SWn with the front panel's toggle to +5 V through 1k, the IO panel's own toggle to +5 V or ground, and the IO panel's 10k pull-down; a table of what the line reads for each pair of positions](images/front-panel-toggles.svg)

*One data line with both boards' toggles on it, and what the line reads.*

**The data toggles.** Each one, up, joins its line SWn to +5 V **through 1k** (RN2); down, it leaves the line open,
and the IO panel's 10k pull-down (its RN3) makes it a 0. Why the 1k: if the IO panel's own data toggles are fitted
too, they connect the same line straight to +5 V or to ground, and without the 1k a panel toggle up against an IO
toggle down would short +5 V to ground. With it, the IO panel's toggle simply wins. That is also why the plan is to
leave the IO panel's own data toggles out when it is used with a front panel.

**RUN/RESET and LOAD** (SW9, SW10) ground `-RESET` and `-PAUSE` directly, as the IO panel's two toggles do. The lever up is
RUN on SW9 and LOAD on SW10. If both boards' toggles are fitted, either can pull its line, so for the machine to run
both RUN/RESET toggles must be at RUN and both LOAD toggles at OFF.

**Keying in a program**, from the front panel:

1. RUN/RESET to RESET, LOAD up. The machine is in LOAD mode with R0 = 0000; the ADDRESS digits' right two read FF.
2. Set the eight data toggles to the first byte (up = 1) and press INPUT. The byte is written at 0000, and ADDRESS
   shows 0000, the address of the byte just loaded.
3. Set the next byte, press INPUT: ADDRESS shows 0001. And so on. The DATA digits and bit LEDs do not change: they
   show only what a program sends to the output port.
4. LOAD down (OFF), RUN/RESET to RUN. The program runs from 0000, and START FROM RAM is lit (section 7).
5. To go back to HBIOS, press RESET: START FROM RAM goes out.

**INPUT** (SW11) grounds the IO panel's INPUT line, in parallel with that card's own button. The IO panel debounces
it, and everything in its section 7 (the flag, and loading one byte per press) works the same from either button.

## 6. The RESET button

The button, SW12, at the top right beside the status LEDs, is a **boot reset**: the machine starts in the ROM, in
HBIOS, whatever was running or loaded before. (It moved there on 2026-11-26, away from INPUT, where it was too easy
to hit.)

```
BTN_H  = SW12 pressed, debounced         R7 10k, C1 470 nF (about 5 ms), U7D, a Schmitt inverter
-RESET pulled by NAND(BTN_H, PAUSE_N)    U10A, open drain
-DMAIN pulled by NAND(BTN_H, PAUSE_N)    U10B, open drain
PAUSE_N: high while -PAUSE is high       U7E
```

So the button pulls `-RESET` and `-DMAIN` together, **only while `-PAUSE` is high**. In LOAD mode (and in PAUSE) it does
nothing, because there a low `-DMAIN` would be a DMA request and would load a byte. When the button is let go, the CPU card's
DS1813 holds `-RESET` low 150 ms longer, by which time `-DMAIN` is high again, and the machine starts in HBIOS.

The two RESET controls do different things, as on the IO panel (Ken kept both names, 2026-11-23):

| Control | What starts afterwards |
|---|---|
| RUN/RESET toggle at RESET | what ran before: a loaded program, or HBIOS |
| RESET button | HBIOS, always (but the button does nothing in LOAD or PAUSE) |

## 7. The status LEDs, and a copy of LOADED

![The three bus lines -RESET, -PAUSE and -DMAIN running into two gates on the CPU card and the same two gates on the front panel; each pair of gates sets and clears a flip-flop marked LOADED](images/front-panel-loaded.svg)

*The CPU card's LOADED flag and the panel's copy, checked against both boards' wiring lists.*

Each status LED has a 1k resistor from +5 V and is lit by whatever sinks its other end:

| LED | Lit while | Sunk by |
|---|---|---|
| PWR | the panel has power | ground |
| Q | the 1802's Q is high | the IO panel (Q_LED_L, on the ribbon) |
| PAUSE | `-PAUSE` is low (paused or loading) | U7E (PAUSE_N) |
| RESET | `-RESET` is low (reset or loading) | U7F (RESET_N) |
| ROM | the CPU card's ROM is answering | the IO panel (ROM_LED_L, on the ribbon) |
| START FROM RAM | the next reset will start the program in RAM | U9A |

**START FROM RAM is a copy.** The CPU card's LOADED flag decides whether a reset starts HBIOS or a loaded program, and
the CPU card has an LED for it. But no wire from the CPU card reaches the panel. The panel does not need one: the flag
is set and cleared only by states of three bus lines, and all three are on the ribbon. So the panel builds the CPU
card's two gates again, and its own flip-flop follows the same inputs:

```
RESET_H, PAUSE_H, DMAIN_H  = the three bus lines inverted       U7A, U7B, U7C
LOAD_L = NAND(RESET_H, PAUSE_H)                                  U8A: LOAD mode  -> sets U9A
BOOT_L = NAND(RESET_H, DMAIN_H, PAUSE_N)                         U8B: boot reset -> clears U9A
```

The LED hangs on U9A's inverted output, so it lights while the copy is set. The two flip-flops agree from power-on
because the CPU card's power-on reset is itself a boot reset, which clears both. That is why one ribbon is enough.

## 8. What is known, and what is not

- **Ordered at JLCPCB on 2026-12-02, not built.**
- **Tested in the emulator**, from the board's own netlist, hung on the IO panel's ribbon. Its tests check both
  headers against the one pin map pin for pin; toggle a program in from the panel and run it; check that RESET boots
  HBIOS but not while LOAD is on, that the CPU card's switch and the bus driver's boot reset clear the panel's copy of
  LOADED, and that every switch acts as the netlist wires it.
- **The emulator joins the two boards by net name**, not through the header pins, so only the pin-for-pin test
  would catch a crossed ribbon wire.
- **Working on this panel found a fault in the IO panel** (its loading circuit would have written every byte twice),
  put right before either board was built.
- **Not proven on hardware:** all of it, and the ribbon's path between the boards. **Not decided:** how the panel is
  held in a case, and whether a plate goes in front of it.

## Where to read more

- [Front panel: theory of operation](front-panel.md): every part and the ribbon in full.
- `hardware/front-panel/kicad/rev-a/`: the design files (schematic, board, wiring list `reports/netlist.net`) and
  `DESIGN.md`, the design notes, including "The cable, and which way round the boards stand". The pictures on this
  page were checked against that board and wiring list.
- `tools/s5panel.py`: the ribbon's pin map, read by both boards' design scripts.
- The emulator: `python3 -m s5emu --hw --cpu-rev D --panel A --front A`; its tests are
  `software/s5emu/tests/test_front_panel.py`.
- `hardware/FABRICATED.md`: when each board was ordered and built.
- [IO panel card: an introduction](io-panel-intro.md): the lines this panel shows and switches.
- [CPU card Rev D: an introduction](cpu-card-rev-d-intro.md): the modes, the boot reset and the LOADED flag.
