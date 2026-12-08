# CPU card Rev D: an introduction, with pictures

CPU Rev D is System-5's new processor card, designed in 2026 for the new 36-pin bus. Like the 2005 card it carries
the RCA CDP1802 processor and a 4K boot ROM. What is new is that **the card takes its orders from the bus**: any
other card can reset the processor, pause it, load a program into memory and start it, over the bus alone, with no
cable to the CPU card. The card has been ordered and **is not built yet**. Everything on this page describes the
design. It has been tested in a software emulator of the machine (a program that models every card from its
wiring), not yet on a real board.

The page is written for two readers: an electronics builder who reads schematics and knows 74-series logic (the
standard family of small logic chips), and a hobbyist who knows what a port, a latch, a gate and a flip-flop are.
Neither needs to have seen System-5 before. The full theory of operation is
[CPU card Rev D: theory of operation](cpu-card-rev-d.md); the 2005 card has its own introduction,
[CPU card: an introduction](cpu-card-intro.md). Where the design files are, and the notes that give the reason for
each decision, is in the last section.

![CPU Rev D, a 3D render of the board with its parts, the bus connector at the left](../../hardware/cpu/kicad/rev-d/cpu-rev-d-populated-render-top.png)

*CPU Rev D drawn with its parts fitted (the card is not built, so there is no photo). In the machine the card
stands on its bus connector, so the left edge here is the bottom, and the six LEDs and the RESET/RUN switch on the
right are along the top. The 1802 is the long chip by the connector, the boot ROM the one beside it.*

Each area of the card has its own colour; the table in section 2 is the key. Where an area does the same job as on
the 2005 card it has the same colour (the boot ROM yellow, the address latch violet, run control orange, and so on).
Signals are coloured by kind: address lines blue, data lines green, control lines red.

**Words used on this page.**

- **Active low**: a signal whose name starts with a minus sign (`-RESET`) does its job when its wire is low, near
  0 V. "Asserted" means "doing its job", so when `-RESET` is asserted, its wire is low.
- **Open collector**: a line that cards may only pull low or let go; a resistor somewhere pulls it high when no card
  holds it. (The chips on this card are CMOS, where the same thing is called open drain; this page says open
  collector throughout.) `-RESET`, `-PAUSE`, `-DMAIN`, `-INT` and the four flag lines are open collector. Any number
  of cards may pull such a line at once, and this is what lets any card command the CPU.
- **Pull**: a card pulls a line when it holds it low. A **pull-up** is a resistor that holds a line high while no
  card pulls it; a **pull-down** holds it low.
- **Bus cycle**: one memory or port access. The 1802 makes one every 8 clock periods. A normal cycle has two
  timing pulses, **TPA** (early: "the high byte of the address is on the address lines now") and **TPB** (late);
  the idle cycles of LOAD mode have TPB only.
- **_H and _L**: inside the card, a name ending in `_H` is a signal that is high when it is doing its job, one
  ending in `_L` low (RST_H, BOOT_L). The minus sign is kept for bus lines.
- **Flip-flop**: a one-bit memory. The 74HCT74 on this card has a **preset** input (forces the bit to 1), a
  **clear** input (forces it to 0), both active low, and a clock input: on each rising edge of the clock the
  flip-flop copies its D input to its output Q. Its second output is always the opposite of Q.
- **Jumper**: a small plug that joins two pins of a header (the parts list calls it a shunt).
- **The modes** RUN, RESET, PAUSE and LOAD are written in capitals (section 4).

## 1. Where the card sits in the machine

![Six of the 2026 machine's cards in a row above the bus, with -RESET, -PAUSE and -DMAIN drawn as three lines and arrows from the IO panel, the bus driver card and the CPU card](images/cpu-d-in-the-machine.svg)

*The cards that pull `-RESET`, `-PAUSE` and `-DMAIN`: the IO panel (and the front panel through it) and the bus
driver card pull all three; the CPU card pulls `-RESET` and `-DMAIN` and only reads `-PAUSE`. All cards share the
other lines of the bus.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05. Only one was built; this page
calls it "the machine". It is built from plug-in cards: a backplane (a board of sockets, wired pin to pin) lies flat,
and each card stands in one of its sockets. In 2026 six new boards were designed and ordered; none has arrived or
been built yet. Together with two cards that already exist, the memory card and the IDE/CF card, they make up what
this page calls "the 2026 machine":

| Card | What it does |
|---|---|
| Bus board Rev D | the new backplane: eight 36-pin slots, the power supply, the pull-up resistors |
| **CPU Rev D** (this page) | the 1802, its clock, the 4K boot ROM at F000-FFFF, and run control |
| Memory card (built) | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video card with keyboard | the text screen at 7000, and the keyboard |
| IO panel | switches, lights and hex displays for loading and watching programs, a clock and a serial port |
| Front panel | the IO panel's switches and lights on a panel for a case, joined by a ribbon cable |
| IDE/CF card (built) | the disk, through ports 2 and 3 |
| Bus driver card Rev C | a test card: reaches every bus line from a computer over USB |

**The bus.** The 2005 bus is a single row of 30 pins: +5 V, ground and 28 signals, joined pin to pin from card to
card. On the bus board Rev D each **slot** (one socket) has 36 **positions** (one contact each): the same 30, then six
more. A 30-pin card still plugs into a 36-pin slot, at the ground end, and leaves the six new positions empty. This
page numbers the positions as [The System-5 bus](bus.md) does: **position 1 is ground**, position 30 is +5 V, and
31-36 are the six new lines. (The 2005 cards number their pins from the other end.)

**The six new lines** are what is new about this card:

| Position | Line | What it means |
|---|---|---|
| 31, 32, 33 | `-EF1`, `-EF2`, `-EF3` | three more flag lines, beside the 2005 bus's `-EF`: a card pulls one low to signal the program, for example "a key is waiting" |
| 34 | `-DMAIN` | "DMA in": a card asks the 1802 to write one byte from the bus into memory (section 8) |
| 35 | SC0 | one of the 1802's two "state code" outputs: low while it fetches an instruction, and in a DMA cycle |
| 36 | `-PAUSE` | holds the 1802 still |

## 2. The card at a glance

![CPU Rev D drawn standing as in the machine, each area tinted in its colour, with a colour key underneath](images/cpu-rev-d-areas.png)

*The board turned to stand as in the bus (J1 at the bottom, the LEDs along the top), each area tinted in the colour
of the table below.*

| Area | Parts | What it does |
|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Processor, bus and flags** (grey) | U1, CDP1802ACE; J1 (36-pin bus), J2 DEBUG; JP2-JP5 with RN2; the pull-ups RN1, R1, R9, R10 and the pull-down R2; C1-C12 | U1 runs the programs; its pins go to the bus directly. J1 is the bus, J2 the bus driver card's cable. JP2-JP5 choose which bus flag line each flag input reads. The resistors hold the open-collector lines high and the outside clock pin low. |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Clock** (lime) | X1 (4 MHz oscillator), U4A, U7A, JP1 CLK | 2 MHz from the oscillator, or an outside clock from the DEBUG header |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **Address latch** (violet) | U2 (74HCT373) | holds the high byte of each address: LA8-LA15 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Boot ROM** (yellow) | U3 (2732 EPROM, holding HBIOS) | the 4K program at F000-FFFF that starts the machine |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **Boot map and `-VMA`** (pink) | U4B, U5, U6A | makes the boot ROM answer below 8000 as well as at F000-FFFF after a reset, until the first address of 8000 or above; drives `-VMA` |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Run control** (orange) | U7, U9 (74HCT14), U10 and U12 (DS1813), U11A, U11B (74HC03), SW1 | makes the 1802's CLEAR and WAIT inputs from the bus lines `-RESET` and `-PAUSE`; holds the reset switch |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **LOADED and the DMA interlock** (teal) | U8 (74HCT74), U5D, U6B; U11C, U11D, U9A | remembers "a program was loaded"; lets a DMA request through only when it is safe |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **LEDs** (brown) | LED1-LED6, R3-R8 | PWR, Q, PAUSE, RESET, ROM, START FROM RAM |

Some chips serve more than one area; the picture colours a whole chip by the area it is listed under first. U4 is
the clock divider (U4A) and the boot map's flip-flop (U4B). U5 and U6 are the boot map's gates, but U5D and U6B make
LOADED's set and clear. U7 is run control's Schmitt inverters (inverters whose inputs clean up slow or noisy edges),
but U7A squares the outside clock. U9 belongs to run control (U9B inverts the switch's line), but U9A belongs to the
DMA interlock, U9D and U9E carry SC0 to the bus, and one of its six inverters, U9F, drives the Q LED. U11A and U11B
put the switch on the bus; U11C and U11D are the DMA interlock.

51 parts, two copper layers, 5.50 × 4.00 inches.

## 3. The clock

![The 4 MHz square wave and the 2 MHz wave out of U4A, one edge of the 2 MHz at each rising edge of the 4 MHz; below, JP1 as a three-pin header with its jumper on INT](images/cpu-d-clock.svg)

**X1** is a 4 MHz oscillator in a metal can: power in, a square wave out. **U4A**, half of a 74HCT74 flip-flop, has
its inverted output wired back to its own D input, so every rising edge of the 4 MHz clock toggles it: its output
changes at half the rate, **2 MHz**. That is CLK_INT.

**JP1 CLK** is a three-pin header with one jumper. On **INT** the 1802's clock pin takes CLK_INT. On **EXT** it takes
CLK_EXT: whatever comes in on pin 1 of the DEBUG header J2, through a Schmitt inverter (U7A) that squares it up. The
inverter turns the clock upside down, and the 1802 does not care. R2 holds that pin low when no cable is plugged in.

Why an outside clock? The 1802 is a **static** chip: it can be stopped between any two clock edges and will wait
forever. With JP1 on EXT, the bus driver card, cabled to J2, can run the processor slowly, or step it one edge at a
time and read the whole bus between edges ([Bus driver card: an introduction](bus-driver-card-intro.md),
section 10).

The 2005 card ran at about 1.76 MHz, a rate chosen for the 1861 graphics chip. The 2026 machine has no 1861, so the
rate is a round 2 MHz.

## 4. The four modes, straight off the bus

![A two-by-two grid of the four modes, -RESET across and -PAUSE down, each square with what the 1802 does, who pulls the lines, and the six LEDs](images/cpu-d-modes.svg)

The 1802 has two control inputs, **CLEAR** and **WAIT**, and their four combinations are its four modes. On this card
they come straight from two bus lines, each through **two** Schmitt inverters in series (two inversions, so the
signal comes out the same way up, but with clean edges):

- **CLEAR** follows **`-RESET`**.
- **WAIT** follows **`-PAUSE`**.

| `-RESET` | `-PAUSE` | CLEAR | WAIT | Mode | What the 1802 does |
|---|---|---|---|---|---|
| high | high | high | high | **RUN** | runs the program |
| low | high | low | high | **RESET** | stops; sets Q, P, X and R0 to 0 (and two more registers, I and N), so it will start at address 0000 |
| high | low | high | low | **PAUSE** | stops where it is, between two clock edges; carries on when `-PAUSE` goes high |
| low | low | low | low | **LOAD** | stops, and writes a byte into memory each time a card asks with `-DMAIN` |

**No latches.** The 2005 card had its own latches and a one-shot pulse for RUN, driven by pulses from a front-panel
header. Rev D has none: the modes are **levels** on the bus, held by whoever is pulling the lines. Because the lines
are open collector, any card may pull them: the IO panel's RUN/RESET and LOAD toggles, the front panel's switches,
the bus driver card's mode command. When every card lets go, RN1 here (and the bus board's own resistors) pull both
high, and the machine runs.

**The IO panel's switches, on the bus lines.** The card most people will drive these lines from is the IO panel:

| On the IO panel | Pulls | Gives |
|---|---|---|
| RUN/RESET toggle at RESET | `-RESET` | a plain reset (RESET mode) |
| LOAD toggle on | `-PAUSE` | PAUSE, or LOAD mode with RUN/RESET at RESET |
| RESET button | `-RESET` and `-DMAIN`, not while `-PAUSE` is low | a boot reset (section 5) |
| INPUT button | in LOAD mode, `-DMAIN` (one byte loaded); otherwise its flag line, `-EF1` as set | a byte, or a flag the program reads |

**Inverted copies.** The point between each pair of inverters gives an inverted copy of the line: RST_H is high while
`-RESET` is low, and PAUSE_H is high while `-PAUSE` is low. The rest of the card's logic uses these.

## 5. Resetting: power-on, the switch, and the boot reset

**Power-on.** U10 is a DS1813: a three-pin chip that watches the +5 V supply and holds its pin low until the supply
has been good for 150 ms. Its output is wired to the bus line `-RESET`. So at power-on the whole machine is held in
reset, and every card sees it. It also stretches every reset: when any card lets go of `-RESET`, U10 keeps the line
low for 150 ms more. (150 ms is the figure the design uses for both DS1813s.)

**The RESET/RUN switch, SW1.** At RESET (the lever towards the printed word RESET: to the left with the card
standing in the machine) it grounds SW_RST, a line that stays on this card; at RUN it leaves it to R1. A second
DS1813, U12, also holds SW_RST low at power-on, and for 150 ms after the switch goes back to RUN (so contact bounce
does not matter). While SW_RST is low, the open-collector gates of U11 pull **two** bus lines:

- U11A pulls `-RESET`;
- U11B pulls `-DMAIN`, **unless the machine is paused** (its second input is WAIT).

So at power-on the two DS1813s work one after the other: U12 holds SW_RST, and so `-RESET`, for its 150 ms; when
U11A lets go, U10 holds `-RESET` its own 150 ms more. The machine starts about 300 ms after the supply is good, and
`-DMAIN` is already high when it does.

**A boot reset.** `-RESET` and `-DMAIN` low together, while `-PAUSE` is high, has its own meaning: **reset, and start
in the boot ROM**. Because it is signalled on the bus, a front panel needs no cable to this card. The front panel's
RESET button, the IO panel's RESET button and the bus driver card all signal it the same way, and one gate on this
card detects it:

```
BOOT_L = NAND(RST_H, DMAIN_H, WAIT)       U6B: low = a boot reset is on the bus
```

`-DMAIN` was chosen as the marker because nothing else uses `-DMAIN` outside LOAD mode, and LOAD mode needs `-PAUSE`
low. Section 7 shows what BOOT_L does.

| Source | Pulls | Result |
|---|---|---|
| power-on (U10, U12) | `-RESET`; `-DMAIN` through U11B | a boot reset |
| SW1 to RESET (machine not paused) | `-RESET`, `-DMAIN` | a boot reset |
| SW1 to RESET while paused | `-RESET` only | LOAD mode, which sets LOADED (section 7) |
| another card's plain reset (the IO panel's RUN/RESET toggle) | `-RESET` only | a plain reset |
| another card's boot reset (front panel RESET, IO panel RESET button, the bus driver card's boot command) | `-RESET`, `-DMAIN` | a boot reset |

## 6. The boot ROM, and the trick that starts it

![The memory map twice: just after a reset the boot ROM answers below 8000 and at F000-FFFF; after LA15 first rises it answers only at F000-FFFF, with RAM, the video card and the memory card's EPROM below](images/cpu-d-boot-map.svg)

**The problem.** After a reset the 1802 starts at address **0000**. But the program that starts the machine,
HBIOS (the System-5 screen and keyboard code with Mike Riley's BIOS, the routines his Elf/OS operating system calls),
lives in the boot ROM at **F000-FFFF**, and 0000 is RAM. Something has to make the boot ROM answer at 0000 just long
enough for its first instructions to move the program counter up to F000-FFFF.

**An ordinary bus cycle.** Every cycle the 1802 puts the high byte of the address on A0-A7 while TPA is high, then
the low byte. Each card that decodes addresses latches the high byte for itself during TPA (this card with U2,
below). For a read the 1802 takes `-MRD` low and the card that owns the address drives D0-D7; for a write it puts
the byte on D0-D7 and pulses `-MRW`. `-VMA` tells the memory cards whether the address is theirs. In an `INP` or `OUT`
the port number is on N0-N2 and TPB times the port's strobe (the short pulse that tells it to take or give the
byte); the byte goes between the port and memory in the same cycle. `-INT` is the interrupt request into the 1802,
Q its one output bit. The page on the 2005 card follows a RAM read and a key read across the cards
([CPU card: an introduction](cpu-card-intro.md), section 10); on Rev D they go the same way.

**The address latch.** The 1802 has only eight address pins. It puts the high byte of an address on them first,
while TPA is high, and the low byte after. **U2**, a 74HCT373 latch, follows the pins while TPA is high and holds the
high byte after it falls: LA8-LA15 ("latched A8-A15"). On the 2005 card this latch was a 74LS374, which took the byte
on TPA's **rising** edge, before the 1802 guaranteed it was there. The 373 follows the pins all through TPA, so it
has the byte by the time TPA falls, and that problem is gone.

**The boot ROM.** **U3** is a 2732 EPROM (a ROM that can be erased with ultraviolet light and programmed again),
4K × 8. Its address pins take A0-A7 from the bus and LA8-LA11 from the latch: twelve bits, 4096 bytes. Its output
enable (the pin that lets it drive the data lines) is `-MRD`. Its chip enable (the pin that switches it on) is
ROM_SEL_L, from the boot map.

**The boot map** is the circuit that decides where the boot ROM answers. It is three gates and a flip-flop:

```
BOOT_PEND  : U4B's inverted output. CLEAR clears U4B, so BOOT_PEND is high after every reset;
             the first rising edge of LA15 clocks a 1 in, and BOOT_PEND goes low.
BOOTMAP_L  = NAND(BOOT_PEND, NOT_LOADED)      U5A   low = "the boot ROM answers everywhere"
WIN_L      = NAND(LA12, LA13, LA14, LA15)     U6A   low = the address is F000-FFFF
-VMA       = NAND(BOOTMAP_L, WIN_L)           U5B   high = the boot ROM answers; the memory cards stay off
ROM_SEL_L  = NOT -VMA                         U5C   the boot ROM's chip enable
```

`-VMA` is the bus line that tells the memory cards "this address is yours". While it is high they stay off the data
lines, whatever the address. This card is the only one that drives `-VMA`, and it drives it both high and low (it is
not an open-collector line). NOT_LOADED comes from the LOADED flag (section 7); after a power-on or a boot reset it
is high.

**Here is the start, cycle by cycle.** After a reset the 1802 uses its register R0 as the program counter. HBIOS
begins with the bytes F8 F0 B0, two instructions, which mean: load F0 into the D register (the 1802's working
register), then copy D into the high byte of R0. Each instruction takes two bus cycles, a fetch and an execute:

| Bus cycle | Address | BOOT_PEND | `-VMA` | Who answers | Byte |
|---|---|---|---|---|---|
| 1, fetch | 0000 | high | high | the boot ROM, at its offset 000 | F8 |
| 2, execute | 0001 | high | high | the boot ROM, at 001 | F0 |
| 3, fetch | 0002 | high | high | the boot ROM, at 002 | B0 |
| 4, execute | 0003 | high | high | nothing is read; R0's high byte becomes F0, so R0 = F003 | |
| 5, fetch | F003 | LA15 rises: **low** | high (WIN_L is low) | the boot ROM, at 003 | F8 |
| 6 and on | anywhere | low | high only at F000-FFFF | memory below F000, the boot ROM above | |

So the processor fetched its first three bytes from addresses 0000 to 0002, and it was the boot ROM that answered.
The boot map switched itself off on the first address with A15 high. Had that first address been in 8000-EFFF
instead, the boot map would have switched off in that same cycle (LA15 rises while TPA is high), and the memory card
would have answered it. From then on the boot ROM answers at F000-FFFF only.

## 7. LOADED: which program a reset starts

![Two boxes, LOADED clear and LOADED set, with LOAD mode leading to set, power-on or a boot reset leading back, and a plain reset leaving each as it is](images/cpu-d-loaded.svg)

On a COSMAC ELF, the classic 1802 trainer, you toggle a program into memory in LOAD mode, then flip to RESET and to
RUN, and your program runs from 0000. Rev D can do the same and can also boot HBIOS. One flip-flop decides which:
**U8A, the LOADED flag**.

- **LOAD mode sets it.** U5D makes LOAD_L = NAND(RST_H, PAUSE_H): low the moment `-RESET` and `-PAUSE` are both low.
  That is wired to U8A's preset.
- **A boot reset clears it.** BOOT_L (section 5) is wired to U8A's clear.
- Its D and clock inputs are grounded: nothing else changes it.

While LOADED is set, NOT_LOADED is low, BOOTMAP_L is high, and **the boot map stays off**: after a reset the 1802
fetches its first instruction from RAM at 0000, the program that was loaded. The boot ROM still answers at
F000-FFFF, so the program can call HBIOS.

| What happens | LOADED | The next run starts in |
|---|---|---|
| power-on, or any boot reset (SW1 with `-PAUSE` high) | cleared | the boot ROM: HBIOS |
| SW1 to RESET while paused | set: that is LOAD mode | RAM at 0000 |
| LOAD mode (`-RESET` and `-PAUSE` low) | set | RAM at 0000 |
| a plain reset (`-RESET` alone) | unchanged | whichever ran before |
| PAUSE alone | unchanged | |

**The START FROM RAM LED (LED6)** is lit while LOADED is set, so you can see which program the next reset will
start. It is driven from U8A's other output, so the output that gates the boot map carries no LED current.

**Two walks with the IO panel.**

*Power on and boot.* (1) The supply comes up: U12 and U10 hold `-RESET` low, and U11B pulls `-DMAIN`: a boot
reset, so LOADED is cleared. (2) After about 150 ms U12 lets go and `-DMAIN` goes high; about 150 ms after that
U10 lets `-RESET` go, and the 1802 runs. (3) It fetches from 0000; the boot map makes the boot ROM answer. (4) At
F003 the boot map switches off. (5) HBIOS runs at F000-FFFF.

*Load, reset, run.* (1) RUN/RESET to RESET: a plain reset. (2) LOAD on: `-RESET` and `-PAUSE` are both low, LOAD
mode, and LOADED is set (the START FROM RAM LED lights). (3) Set the eight toggles and press INPUT for each byte:
they go to 0000, 0001, ... (4) LOAD off: a plain reset again. (5) RUN/RESET to RUN: the 1802 starts at 0000, in
RAM, because LOADED is set. To go back to HBIOS, press the IO panel's RESET button (a boot reset).

**One trap.** The flag is set by entering LOAD mode, whether or not a byte is loaded. On the IO panel, PAUSE is the
LOAD toggle on with the RUN/RESET toggle at RUN. If you leave PAUSE by moving RUN/RESET to RESET before switching
LOAD off, both lines are low, which is LOAD mode, and the flag is set: the next run starts in RAM, not in HBIOS. The
START FROM RAM LED will show it. A boot reset puts it right: the IO panel's RESET button, or SW1 once LOAD is off.
(SW1 while LOAD is still on pulls `-RESET` alone, which is more LOAD mode.)

## 8. DMA in: one byte at a time, and only when it is safe

![Three bus cycles, idle, DMA IN and idle: -DMAIN falls in the first, the 1802 samples it at clock 7, SC0 falls as the DMA cycle starts and the IO panel lets -DMAIN go, -MRW writes the card's byte to 0000 and R0 steps to 0001](images/cpu-d-dma-in.svg)

*One byte being loaded at 2 MHz. The clock numbers are from the 1802 data sheet. High is up; an active-low line does
its job when low.*

**What DMA in is.** DMA ("direct memory access") lets a card put bytes into memory without the program's help. In
the 1802's LOAD mode the processor runs no program; it only waits, and each time its DMA IN pin is pulled low it
makes one **DMA cycle**: it puts R0 on the address lines, the card puts a byte on the data lines, memory writes it,
and R0 counts up by one. LOAD mode starts with R0 = 0000 (a reset clears it), so the bytes go to 0000, 0001, 0002 ...
On this page **DMA IN** is the 1802's pin, **`-DMAIN`** the bus line, and a **DMA request** a card pulling
`-DMAIN` low; the DMA interlock below stands between the line and the pin.

**The danger.** A low `-DMAIN` also marks a boot reset (section 5), and a stray DMA cycle writes a byte where nobody
wanted it and moves R0 on. A running 1802 acts on a DMA request too, so the pin must be closed whenever the bus is
not in PAUSE or LOAD. There are two moments to guard:

- **Outside PAUSE.** A boot reset holds `-DMAIN` low while `-PAUSE` is high. In reset the 1802 makes no cycles, and
  U10 keeps `-RESET` low 150 ms after `-DMAIN` is let go, but a pin that stayed open outside PAUSE would rest on that
  order alone, and on every card that pulls `-DMAIN` getting it right.
- **The moment LOAD is switched on with a boot reset still held.** Whatever is signalling the boot reset lets go of
  `-DMAIN` when it sees `-PAUSE` fall. That takes about a microsecond. For that microsecond the bus shows LOAD mode
  with a DMA request. About one time in five, by the design's estimate, the 1802 would act on that false request.

**The DMA interlock** is one flip-flop, U8B, called DMA_ARMED, and two open-collector gates:

```
DMA_ARMED : cleared while -PAUSE is high (its clear input is PAUSE_H, low when not paused)
DMAIN_H, DMAIN_N : -DMAIN inverted once (U7F: high = a request) and twice (U9A)
ARM_L     = NAND(PAUSE_H, DMAIN_N)           U11D: low = paused, and -DMAIN high: preset DMA_ARMED
DMA IN    = NAND(DMAIN_H, DMA_ARMED)         U11C: the 1802's DMA IN, pin 38
```

In words: **a DMA request reaches the 1802 only while `-PAUSE` is low (PAUSE or LOAD), and only if `-DMAIN` has
been seen high since `-PAUSE` went low.** A line that was already low when LOAD began is ignored until it has gone
high once. The interlock depends only on the order of events, not on any delay.

In plain PAUSE a request that reaches the pin does nothing: the 1802's timing has stopped, so there is no cycle in
which to sample it. No card makes one: the IO panel and the bus driver card ask only in LOAD mode. When `-PAUSE` goes
high again, PAUSE_H clears DMA_ARMED and the pin closes.

**One rule for any card that loads bytes.** The 1802 samples its DMA IN pin at clock 7 of every bus cycle, including
the DMA cycle itself ([The System-5 bus](bus.md), "Loading"). So a card must let go of `-DMAIN` before clock 7 of the
DMA cycle, or the 1802 makes a second DMA cycle and writes the same byte again at the next address. **SC0** is the
line to watch: it goes low as the DMA cycle starts. The IO panel stops pulling `-DMAIN` as soon as SC0 goes low; the
bus driver card, stepping the clock itself, lets go when it sees SC0 fall.

The 1802's other DMA pin, DMA OUT (for video chips like the 1861), is not connected: there is no 1861 in the 2026
machine.

## 9. The flags

The 1802 has four flag inputs, EF1-EF4, which a program can test with a single branch instruction. The 2026 bus has
four flag lines: `-EF` (the 2005 bus's one) and the new `-EF1` to `-EF3`. Four jumper blocks, **JP2 to JP5**, connect
them:

![The four flag jumper blocks JP5 to JP2 as they stand in the machine, each with one jumper: JP2 on -EF1, JP3 on -EF2, JP4 on -EF3, JP5 on -EF](images/cpu-d-flags.svg)

| Block | The 1802's input | Its four positions | For the 2026 machine |
|---|---|---|---|
| JP2 | EF1 | `-EF1`, `-EF2`, `-EF3`, `-EF` | `-EF1`: the IO panel's INPUT button |
| JP3 | EF2 | the same | `-EF2` |
| JP4 | EF3 | the same | `-EF3`: the video card's key-ready flag (its KBD FLAG jumper on `-EF3`) |
| JP5 | EF4 | the same | `-EF` |

A jumper across a position connects that bus line to the block's flag input. With no jumper, RN2 holds the input
high, which the 1802 reads as "no flag". The 2005 IO card puts its keyboard flag on `-EF`, and the HBIOS in the
machine today expects the keyboard on EF3. With that card, move JP4's jumper to `-EF`.

## 10. The LEDs, the switch and the headers

Seen with the card standing in the machine, the LEDs are along the top edge, facing you:

| LED | Lit when | How it is driven |
|---|---|---|
| PWR | the card has power | to ground through R3 |
| Q | the 1802's Q output is high | lit when Q_L is low (Q_L is U9F's inverted copy of Q) |
| PAUSE | WAIT is low: PAUSE or LOAD | lit when WAIT is low |
| RESET | CLEAR is low: RESET or LOAD | lit when CLEAR is low |
| ROM | the boot ROM is selected | lit when ROM_SEL_L is low |
| START FROM RAM | LOADED is set | lit when U8A's Q output is high, through R8 |

Each LED has a 1k resistor, so it takes about 3 mA. The three lit by WAIT, CLEAR and ROM_SEL_L going low hang on
outputs of 74HCT gates (U7 and U5C), which take that much current with their low level still well under 0.5 V, far
below what the 1802 or the boot ROM would read as high. The START FROM RAM LED is the one fed from a flip-flop's high
output, and the other output of that flip-flop, NOT_LOADED, gates the boot map; so the LED was put on the output that
gates nothing.

**SW1**, a toggle, is beside them. With the card standing, the lever to the left, towards the printed word RESET,
resets; to the right, towards RUN, runs. (A toggle closes the contact away from its lever; the direction has not been
checked on a real switch.)

**J2 DEBUG** is a keyed 2×3 header, cabled to the bus driver card's DEBUG header:

| Pin | Name | Direction | Purpose |
|---|---|---|---|
| 1 | EXT CLK | in | the outside clock, used with JP1 on EXT |
| 2 | GND | | ground |
| 3 | CLOCK | out | the 1802's clock, so the bus driver card can see its clock reach the processor |
| 4 | SC0 | out | the 1802's state code 0 |
| 5 | SC1 | out | the 1802's state code 1 |
| 6 | GND | | ground |

## 11. What changed from the 2005 card

| The 2005 card (Rev A) | Rev D | Why |
|---|---|---|
| 30-pin bus | 36-pin bus | the run-control lines (`-PAUSE`, `-DMAIN`), SC0, and three more flag lines |
| crystal, about 1.76 MHz | 4 MHz oscillator ÷ 2 = 2 MHz, or an outside clock | the old rate was for the 1861 |
| run latches and a one-shot RUN pulse | none: CLEAR follows `-RESET`, WAIT follows `-PAUSE` | the modes are levels on the bus, from any card |
| CM1232 with a watchdog | DS1813, no watchdog | a watchdog needs regular TPA pulses, and there are none while the processor is paused, loading or being stepped slowly |
| 74LS374 address latch | 74HCT373 | the 374 could take the high byte before it was there (section 6) |
| jumpers for the ROM window and the `-VMA` mode | none: the boot ROM is always at F000-FFFF and the boot map is always used | one map: the one the 2005 card was set to |
| the boot map after every reset | the LOADED flag decides | so that load, reset, run starts a program from RAM |
| a reset button on the card only | a boot reset is a state of the bus | a front panel needs no cable to this card |

## 12. The bus positions

The 1802's own pins go to the bus with no buffer between; SC0 goes through two inverters (U9D, U9E). This table was
checked against the board's connection list:

| Positions | Lines | This card |
|---|---|---|
| 1, 30 | ground, +5 V | power |
| 2, 3, 7 | N0, N1, N2 | driven by the 1802 |
| 4 | `-RESET` | pulled low by U10 and U11A; read (CLEAR, RST_H); RN1 pull-up |
| 5 | `-VMA` | driven by U5B |
| 6, 31, 32, 33 | `-EF`, `-EF1`, `-EF2`, `-EF3` | read through JP2-JP5; RN1 pull-ups |
| 8 | `-INT` | read by the 1802's interrupt input; RN1 pull-up |
| 9-16 | A7 down to A0 | driven by the 1802 |
| 17, 18 | `-MRW`, `-MRD` | driven by the 1802 |
| 19, 20 | TPB, TPA | driven by the 1802 |
| 21 | Q | driven by the 1802 |
| 22-29 | D7 down to D0 | the 1802's data pins (and the boot ROM's outputs) |
| 34 | `-DMAIN` | pulled low by U11B; read (DMAIN_H); RN1 pull-up |
| 35 | SC0 | driven, through U9 |
| 36 | `-PAUSE` | read (WAIT, PAUSE_H); RN1 pull-up |

## 13. What is known, and what is not

- **Ordered, not built.** The six new boards were ordered from JLCPCB on 2026-12-02 (`hardware/FABRICATED.md`). The
  card needs the bus board Rev D's 36-pin slots (its positions 31-36 carry lines it uses); it does not fit the
  backplane in the machine today, a 30-pin board made in 2009 for the 2005 bus.
- **The design's dates.** Ken chose 2 MHz on 2026-10-30 and set the flag jumpers for the 2026 machine the same day;
  the boot reset was made a state of the bus on 2026-11-22, so that the front panel needs no cable; the START FROM
  RAM LED was added on 2026-11-21, at his request.
- **Tested in the emulator**, from the card's own netlist: `python3 -m s5emu --hw --cpu-rev D` boots HBIOS and
  Elf/OS. The tests (`software/s5emu/tests/test_hw.py`, class `CPURevD`) cover the boot map, load-reset-run, pause,
  the START FROM RAM LED, the boot reset, the DMA interlock and the flag jumpers. The bus driver card's boot command
  is `MODE:4#`; its gate on the IO panel that lets go of `-DMAIN` is U9B.
- **Timing at 2 MHz**, from the emulator's timing tool (`hardware/TIMING-REVIEW.md`): the card itself has margin;
  the 74LS374 race of the 2005 card (finding T1) is gone. The tightest timing in the machine is on the IDE/CF card
  (reading a byte from the disk into RAM, an `INP`), with 15 ns to spare (T6). The design notes (`DESIGN.md`) give the
  one-in-five estimate of section 8.
- **The boot ROM.** HBIOS v1.0.6, the chip in the machine now, boots on Rev D unchanged. But the 2026 video card
  (6845 video Rev B-Clean-Keyboard) reads its keyboard at a memory address, not a port, and that needs a newer HBIOS,
  the one written for VIDEO-G, a larger video card pair that is designed but held, not ordered. That HBIOS has run
  only in the emulator and has not yet been programmed into a chip. The memory card in the machine is the one called
  MEM3-E.
- **Not yet proven on a real board:** that U11 pulls `-RESET` low enough (under the DS1813's 0.4 V) with every card's
  load on the line; SW1's direction; whether a card 4.00 inches tall fits the card guides; the DMA request's timing
  on a real 1802; and 2 MHz with the real cards.

## Where to read more

- [CPU card Rev D: theory of operation](cpu-card-rev-d.md): every part, every gate, the firmware and the tests.
- `hardware/cpu/kicad/rev-d/` in the repository: the design files; `DESIGN.md` there gives the reason for each
  decision, including "What a reset boots, and the RAM LED" and "A boot reset on the bus, and the DMA interlock".
- [The System-5 bus](bus.md): the 36 positions, the modes and the loading rules.
- The [timing review](../../hardware/TIMING-REVIEW.md): the 2 MHz timing, findings T1 and T6.
- [CPU card: an introduction](cpu-card-intro.md): the 2005 card, which this one follows.
