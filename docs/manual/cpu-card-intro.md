# CPU card: an introduction, with pictures

The CPU card carries System-5's processor, an 1802 (RCA's CDP1802 design; the chip on the card is marked HC1802A),
and what the processor needs around it: a clock, the circuit that starts and stops it, a latch for the high half of
the address (the 1802 sends each address in two halves, section 3), and a 4K boot ROM. The card also decides, in
every cycle, whether the address is one for its own ROM or for the other cards. It tells the other cards with a
signal called `-VMA`. The card in the machine is **Rev A**, made in 2005 and changed afterwards by hand: that hand
wiring, the red wires in the photo, is called the **rework**. This page describes the card as it stands today,
rework included.

The page is written for two readers: an electronics builder who reads schematics and knows 74-series logic (the
standard family of small logic chips), and a hobbyist who knows what a processor, a ROM, an address and a gate are.
Neither needs to have seen System-5 before. The full theory of operation is
[CPU card: theory of operation](cpu-card.md). The schematic of the 2005 design, redrawn and without the rework, is in
the [schematics book](pdf/system5-schematics.pdf). A new CPU card, Rev D, has been designed to replace this one; its
boards have been ordered and are not built yet, and it has its own page, [CPU card Rev D](cpu-card-rev-d.md).
(Revision B was drawn in 2005 but never built; of a Revision C only drawing files survive.)

![The CPU card Rev A, built, with the bus connector at the top](../../hardware/cpu/eagle/rev-a/photos/2026-10-07-front-1.jpg)

*Rev A as built. In this photo the card is upside down: in the machine the bus connector is at the bottom. The red
wires are the rework. The photo was taken before the clock jumper (section 4) was added and before the present ROM
was fitted (section 12). The grey ribbon at the right goes to the IO card; it carries the lines the IO card's 1861
graphics chip would use and a second route for the keyboard flag, and neither is used in the machine (section 8).*

## 1. Where the card sits in the machine

![The five cards of System-5 above the bus, the CPU card outlined](images/cpu-in-the-machine.svg)

*All five cards are wired to the same 30 lines, all named under the picture; the arrows show which lines each card
uses. The CPU card is the one that drives the address; every other card listens to it.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05. Only one was ever built; this page
calls it "the machine". It is built from plug-in cards: a backplane (a board of sockets, wired pin to pin) lies
flat, and each card stands in one of its sockets. The cards in the machine are:

| Card | What it does |
|---|---|
| **CPU card** (this page) | the 1802, its clock and run control, and the boot ROM at F000-FFFF |
| Memory card | RAM at 0000-6FFF and EPROM at 8000-EFFF (an **EPROM** is a ROM that can be erased with ultraviolet light and programmed again) |
| 6845 video card | the text screen; its video RAM and its 6845 (a CRT controller chip, which makes the screen's timing) answer at 7000-7FFF |
| IO card | the keyboard, read through input port 1 (its 1861, an RCA graphics chip, is not used) |
| IDE/CF card | the disk: a CompactFlash card in an IDE adapter (IDE is the disk interface of 1990s PCs), reached through ports 2 and 3 |

**The bus** is a single row of 30 pins, 0.1 inch apart, along the bottom edge of each card. A pin of one card is
joined to the same pin of every other card, so all cards see the same 30 wires. Pin numbers on this page are those
of [The System-5 bus](bus.md): pin 1 is +5 V and pin 30 is ground.

**This card is the master.** The 1802 drives the address, the timing pulses TPA and TPB (section 3), the memory
strobes `-MRD` and `-MRW` (the pulses that say "read now" and "write now") and the I/O lines; every other card
listens and answers. The card passes the 1802's pins to the bus directly, with no buffer chips in between: the bus
is simply the 1802's own pins brought out to the connector, plus two signals this card adds, `-VMA` and a reset
line.

**Conventions on this page.**

- A name that starts with a minus sign is **active low**: the signal is in force when the wire is at 0 V. `-MRD`
  low means "read now". The schematics draw the same thing as a bar over the name. The 1802's CLEAR and WAIT inputs
  are active low too; this page uses the names printed on the card (its **silkscreen**), CLEAR and WAIT, without the
  minus sign, and says each time whether the line is high or low.
- Addresses and bytes are **hexadecimal** and written without a prefix: F000 means hexadecimal F000 (61,440 in
  decimal). A range such as 0000-6FFF includes both ends.
- Each area of the card has a colour, listed in the table in section 2 (the boot ROM yellow, the address latch
  violet, and so on). Signals have a second set of colours: address lines blue, data lines green, control lines red.
  TPA and TPB count as control.
- **`-MRD` and `-MRW`** are the System-5 bus's names for the 1802's memory read and memory write pins, which the
  1802's data sheet calls MRD and MWR.
- A **pull-up** is a resistor from a line to +5 V that holds the line high while nothing pulls it low; a
  **pull-down** goes to ground instead.
- A **cycle** is one transfer of one byte on the bus, 8 clock periods long (section 3).
- A **4K block** is one sixteenth of the 64K address space: 0000-0FFF is block 0, F000-FFFF block F. The card's
  jumper labels count the blocks 0 to 7 within each 32K half and call them banks, so their "bank 7" of the upper
  half is block F. This page says block throughout.
- **The 2005 design** is the card as Ken drew it in 2005: the schematic and the board layout, which agree with each
  other. **The 2005 notes** are his written description of how to operate the card, from the same year.

## 2. The card at a glance

![The CPU card Rev A with each area tinted in its colour, with a colour key underneath](images/cpu-rev-a-areas.png)

*A drawing of the board, the way it stands in the machine (bus connector down). Each area is tinted in the colour of
the table below. The drawing shows the board as laid out in 2005; the note under the key lists what is different on
the card as built.*

The boot ROM is yellow again in the memory maps of section 7, and the `-VMA` logic pink in its drawing there. The
other pictures use the signal colours.

| Area | Parts | What it does |
|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Processor and bus** (grey) | the 1802 (HC1802A); the bus connector; JP1-JP4; SV3, SV6; the bypass capacitors C3-C14 | Runs the programs and drives the bus. JP1-JP4 choose which flag input (section 3) each outside flag line goes to. SV3 is the ribbon to the IO card; SV6 is the front panel header. |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Clock** (lime) | Q1 (crystal), R8, R9, IC7 (7400, three gates), IC8A (half a 74LS74); R10 and C2 on the 1802's clock input | an oscillator, and a divide-by-two that makes the 1802's clock |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Reset and run control** (orange) | U1 (a DS1232 reset chip), S1 (the RESET button), SV1, IC5 (74LS123 one-shot), IC3 and IC4 (74LS20), IC6 gate A | starts the 1802 at power-on, and sets its mode: reset, run, pause or load (section 5) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **High address latch** (violet) | IC1 (74LS374) | captures the high byte of the address (bits 8-15) at the start of each cycle (section 6) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Boot ROM** (yellow) | IC2 (2732, a 4K × 8 EPROM, in a double socket) | HBIOS, the program that starts the machine: the System-5 screen and keyboard code, a **monitor** (a small program for reading and changing memory from the keyboard) and Mike Riley's **BIOS** (basic input/output system: the routines his Elf/OS operating system calls to use the keyboard, the screen and the disk) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **ROM window and `-VMA`** (pink) | IC9 (74ALS138), IC8B (the boot flip-flop), IC7 gate D, IC6 gates B and D with R13; jumpers SV2, SV4, SV5 | decide when the ROM answers, and drive `-VMA` (section 7) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **LEDs** (brown) | LED1-LED5 and their resistors; IC6 gate F | PWR, WAIT, CLEAR, Q, VMA |

Three chips serve more than one area. Three gates of IC7 and half of IC8 make the clock, and IC7's fourth gate and
IC8's other half belong to the ROM window. IC6, a 7405-type chip (the 2005 design: 74LS05), has six inverters with
**open-collector** outputs (an open-collector output can pull its line low but never drives it high); gate A is in
the reset circuit, gates B and D in the `-VMA` logic and gate F under the Q LED. A chip that is shared is tinted in
the colour of the area that uses most of it (IC8, half and half, is lime).

The types in the table are those of the chips actually fitted, read from the photo. The 2005 design differs in five
places: it has a CDP1802 for the processor, a 74LS373 for IC1, a CM1232 for U1 (the DS1232 has the same pins in the
same places), a 74LS00 for IC7 and a 74S138 for IC9. IC6's marking cannot be read in the photo; the 2005 design has a
74LS05. Why the 374 matters is in section 6.

## 3. The 1802 in a few lines

- **Sixteen 16-bit registers**, R0 to RF. Any of them can be the program counter: a 4-bit register **P** says
  which. A second 4-bit register, **X**, names the one that holds the memory address for input, output and
  arithmetic. **D** is the 8-bit register that arithmetic and loads work on. After a reset P and X are 0, so R0 is
  the program counter, and R0 is 0000.
- **One byte at a time.** Every transfer on the bus is one byte, in a **cycle** of 8 clocks (the data sheet calls
  it a machine cycle). Most instructions take two cycles: one to fetch the instruction byte, one to execute it.
- **Eight address pins** carry a 16-bit address in two halves: the high byte while **TPA** ("timing pulse A") is
  high, then the low byte. A card that needs the high byte captures it during TPA (section 6). **TPB** is a second
  pulse, near the end of the cycle; I/O cards time their **strobes** (the short pulses that tell a chip to take or
  give a byte) with it.
- **I/O** uses the three **N lines** (N0-N2): an `OUT n` or `INP n` instruction puts n (1-7) on them, and the byte
  moves between memory and the port in the same cycle.
- **Four flag inputs**, EF1-EF4, which branch instructions test; one output, **Q**, which an instruction sets or
  clears; an interrupt input; and two inputs for **DMA** (direct memory access: another device reads or writes
  memory one byte per cycle, while the 1802 supplies the address and waits).
- **Four modes**, chosen by the levels on CLEAR and WAIT (section 5).

## 4. The clock

Three NAND gates of IC7 with the crystal Q1 and two resistors (R8, R9) make an oscillator at the crystal's
frequency. IC8A, one half of a 74LS74 flip-flop, divides it by two: its output changes state at each rising edge of
the oscillator, so its output is a square wave at half the frequency, high and low for equal times. That output is
the 1802's clock. R10 pulls the clock line up, since a 74LS output alone may not reach the 3.5 V that the 1802's
CMOS input needs as a high, and C2 joins the line to ground. The flip-flop's other output, the same clock inverted, goes over the ribbon
to the IO card for its 1861 graphics chip.

**The clock jumper.** The bus driver card is a test card: it can run the bus in place of the CPU card, and it can
step the 1802's clock through a wire of its own, not through a bus pin. A jumper added at IC8's clock input in 2026
allows it: in one position IC8 takes IC7's oscillator, as normal; in the other it takes the bus driver card's line,
and the 1802 advances one clock at a time. The jumper is not on any drawing, and where it sits on the card has not
been written down (section 12).

**The frequency is not known for certain.** The crystal's marking has not been read: it cannot be made out in the
photos. This page assumes a 3.52 MHz crystal, the usual one where an 1861 is used. The 1802's clock is then
1.76 MHz, and a cycle takes about 4.5 µs.

## 5. Reset and run control

![A grid of the 1802's four modes by the levels of CLEAR and WAIT, with the card's five LEDs as they look in each](images/cpu-modes.svg)

*The four modes, the command line that selects each in the 2005 design, and how the LEDs look in each; section 9
says what each LED shows. On the card as built only power-on reaches reset (below).*

The 1802's mode is set by its two control inputs:

| CLEAR | WAIT | Mode | What the 1802 does |
|---|---|---|---|
| low | high | **reset** | stops, and sets Q, P, X and R0 to 0 (and two more registers, I and N; interrupts are enabled) |
| high | high | **run** | runs the program |
| high | low | **pause** | stops where it is, and holds |
| low | low | **load** | waits for bytes to arrive by DMA, to load memory from outside |

This section first gives the 2005 design, from the schematic and the 2005 notes, then what the card as built really
does, which is less.

**The design: two latches.** IC3 and IC4 are 74LS20s, each with two 4-input NAND gates. Wire two NAND gates so that
each one's output feeds an input of the other, and they make a **set/reset latch**: a low pulse on one side sets
the output high, a low pulse on the other side sets it low, and it then stays put. In the 2005 design IC3 holds WAIT
and IC4 holds CLEAR. Four command lines set and clear the two latches. Each line is active low, and a 10 kΩ pull-up
holds it high until something pulls it low:

| Pulse low on | WAIT | CLEAR | Mode |
|---|---|---|---|
| `-RESET` | high | low | reset |
| `-RUN` | high | high | run |
| `-PAUSE` | low | high | pause |
| `-LOAD` | low | low | load |

Everything that drives a command line is open collector: it can pull the line low but never drives it high, so
several sources can share one line without fighting.

**The design: one `-RESET` wire.** In the 2005 design `-RESET` is a single wire: U1's reset output, bus pin 27, the
latches IC3 and IC4, the clear input of the one-shot IC5 and the clear input of the boot flip-flop IC8B (section 7).
The command line, the bus line and the reset mode all take their name from it. The RESET button S1 is not on that
wire: it goes to U1's push-button input. U1, a DS1232 reset chip, watches +5 V and keeps `-RESET` low until the
supply has been steady for a moment, and pulls it low while S1 is pressed. IC5 is a 74LS123 **one-shot**: when
triggered, it makes one pulse of fixed length. According to the 2005 notes it fires when `-RESET` goes high, and its
pulse, through the open-collector inverter IC6 gate A, pulls `-RUN` low for a moment, so the 1802 starts running by
itself. The 2005 schematic connects IC6A to the one-shot's inverted output; the 2005 notes describe the other
output. The other three command lines come from the front panel header SV6, which has no `-RESET` pin; nothing is
plugged into it.

**The card as built.** The reset circuit has rework that nobody has yet followed wire by wire: two legs of IC5 (pins
1 and 3) and one of U1 (pin 7, the input of its watchdog, below) are bent out of their sockets and wired elsewhere,
and a wire on the back reaches a pin of the 1802's socket. So which of the design's connections still hold is not
known; the rework probably corrects the one-shot's output, but that has not been confirmed. What tests of the card
in 2026 showed (section 12):

- **The card resets and runs at power-on**, and from there ran HBIOS exactly as the System-5 emulator (a program that
  models every card of the machine) does: each of about 20,000 recorded cycles matched.
- **Power-on is the only reset that works.** Pressing S1 does not reset the 1802 and does not pull bus `-RESET` low.
  Holding bus `-RESET` low from another card (the bus driver card) does not reset it either: the 1802 keeps running.
  In the machine today, restarting means switching the power off and on.
- **The watchdog is off.** The DS1232 can also reset a processor that stops sending pulses to its watchdog input;
  it gave no reset while the 1802 was stepped slowly, one clock at a time.

Section 12 collects these and the card's other differences from the 2005 design.

## 6. The high address latch

![The start of a cycle: A0-A7, TPA and the outputs of IC1, as built and as designed](images/cpu-address-latch.svg)

*The first five clocks of a cycle at 1.76 MHz (assumed, section 4), worst case: the slowest timing the 1802's data
sheet allows. The 74LS374 on the card captures A0-A7 at the moment TPA rises, which may be before the high byte has
arrived. The 74LS373 of the 2005 design would capture it when TPA falls.*

The ROM window (section 7) needs the high byte of the address, and the 1802 sends it only while TPA is high. IC1
captures it. The 2005 schematic has a 74LS373, a **transparent latch**: while TPA is high its outputs copy A0-A7, and
when TPA falls they hold. The card has a **74LS374** instead, an **edge-triggered** register: it captures A0-A7 once,
at the instant TPA rises, and holds that until the next rising edge. This page keeps the name "high address latch"
for the area, although the chip fitted is strictly a register.

Both give A8-A15 for the rest of the cycle. The difference is the moment of capture. At 1.76 MHz the 1802's data
sheet promises the high byte on A0-A7 only by 850 ns into the cycle, while TPA may rise as early as 768 ns; so at
TPA's rising edge the byte may not have arrived. By TPA's fall it has, with time to spare. A typical 1802 has it
there in time, and this card has always worked, but there is no guaranteed **margin** (time to spare in the worst
case). The [timing review](../../hardware/TIMING-REVIEW.md) has the full numbers. The chip was changed as part of the
rework of the boot flip-flop (section 7), whose clock input is now the latched A15: a 374's output changes just once
per cycle, which gives that input a clean edge.

## 7. The boot ROM and `-VMA`

The 1802 starts at address 0000, but System-5 keeps its boot code at the top of memory, at F000-FFFF, out of the way
of programs. A flip-flop on the card bridges the two. Right after a reset the ROM answers at every address below
8000 as well as at F000-FFFF. Once the program has jumped to F000-FFFF, the ROM answers only there.

![The memory map just after a reset, with the boot ROM below 8000 and at F000-FFFF, beside the map once the boot ROM is only at F000-FFFF](images/cpu-boot-map.svg)

*Left: after a reset the boot ROM answers below 8000 and in block F. Right: once the first address of 8000 or above
has set the boot flip-flop, it answers only in block F, and the other cards answer the rest.*

**`-VMA`** ("valid memory address") is System-5's own addition to the 1802's bus. It tells the other cards to keep
off. When it is high, the bus cards must not answer, because this card's ROM is answering. When it is low, the
address belongs to the bus. The memory card and the 6845 video card both include it in their **chip selects** (the
logic that switches their chips on). One signal does two jobs: `-VMA` drives bus pin 26, and the same line, turned
over by IC6 gate B, drives the ROM's chip enable. So the ROM is on exactly when `-VMA` is high, and the two can never
disagree.

![The -VMA logic: IC1, IC9 with SV2 and SV4, the boot flip-flop IC8B, the NAND IC7D and SV5, and -VMA out to the bus, the ROM and LED5](images/cpu-vma-logic.svg)

*The logic that drives `-VMA`, as built, with the jumpers as set in the machine.*

**The ROM.** IC2 is a 2732, a 4K-byte EPROM. Its twelve address pins take A0-A7 straight from the bus (the low byte,
which arrives after TPA) and A8-A11 from the latch IC1. Its **output enable** (the pin that lets it drive its data
pins) is `-MRD`; its **chip enable** (the pin that switches the chip on) is `-VMA` turned over by IC6 gate B, an
open-collector gate whose output R13 pulls up. Its data pins go straight to the bus. It holds HBIOS (the version is
in section 12).

**The window.** IC9, a 74ALS138 decoder, takes the latched A12-A14 and has eight outputs, one for each 4K block in
one 32K half of the address space. An output goes low only while the address is in its block. Jumper SV2 chooses the
half. In the machine it is on H, so IC9 is active only when A15 is 1 (the upper half). Jumper SV4 chooses which of
the eight outputs is the ROM's **window**. In the machine it is on 7, so the window is F000-FFFF.

**The boot flip-flop.** IC8B, the other half of the 74LS74, records whether the boot is over. This page calls its
output BOOT-OVER: 0 means the boot is not over, 1 that it is. As the card is built:

- `-RESET` clears it: after a power-on, BOOT-OVER is 0.
- Its D input is wired high and its clock input is the latched A15. The first time A15 goes from 0 to 1, BOOT-OVER
  goes to 1. Nothing but another reset clears it.

In the 2005 design the flip-flop was set by the window select itself. The rework changed that. The new connections
were worked out from photographs, from where the red wires land, not by following each wire. The System-5 emulator
plays the card this way, and it matches the real card cycle for cycle (section 5).

**Putting them together.** Gate D of IC7, a NAND, takes the window select and BOOT-OVER: `-VMA` is low only when
BOOT-OVER is 1 **and** the address is outside the window. So `-VMA` is high at F000-FFFF always, and at every
address while BOOT-OVER is 0. That has one consequence for the map: an address of 8000-EFFF has A15 = 1, so the
first one sets the flip-flop as TPA rises, early in its own cycle, and the memory card answers it. The boot ROM
answers only below 8000 and at F000-FFFF. Jumper SV5 picks where `-VMA` comes from:

| SV5 setting | `-VMA` is high when | Use |
|---|---|---|
| **Boot/REMAP** (3-4, fitted in the machine) | BOOT-OVER is 0, **or** the address is in the window (F000-FFFF) | the ROM low in memory after reset, then at F000-FFFF |
| Boot only (1-2) | BOOT-OVER is 0 | the ROM only for the boot; after it, all 64K belongs to the bus |
| No ROM (5-6) | never | the ROM is never used |

`-VMA` depends on the address only, not on the kind of cycle. Cards reached by port number (the IO and IDE/CF cards)
do not look at it.

**How the 1802 gets from 0000 to F000.** The first bytes of HBIOS are `F8 F0 B0`:

| Cycle | R0 (program counter) | What happens |
|---|---|---|
| fetch | 0000 | the ROM answers at 0000 (BOOT-OVER is 0): its byte 000 is `F8`, "load the next byte into D" |
| execute | 0001 | the ROM's byte 001, `F0`, goes into D |
| fetch | 0002 | its byte 002, `B0`, "put D into the high byte of R0" |
| execute | 0003 | no memory byte is used. R0 already moved on to 0003 after the fetch; now its high byte becomes F0, so R0 is **F003** |
| fetch | F003 | A15 goes to 1 for the first time: the flip-flop sets. F003 is in the window, so the ROM still answers, with its byte 003: the very next byte of the program |

The 2732 sees only A0-A11, so address 0003 and address F003 are the same byte of the chip. The program runs on
without a break, and from this cycle on the ROM answers only at F000-FFFF.

**Load mode cannot load RAM on this card as built, with SV5 on Boot/REMAP.** The 1802's load mode writes each byte
that arrives by DMA to M(R0) and steps R0. Two things stop it here:

- **After a reset**, R0 is 0000, but the boot flip-flop is clear. Only `-RESET` clears it, and nothing in load mode
  sets it: the DMA addresses start at 0000, so A15 stays 0, and the 1802 leaves TPA out of load mode's idle cycles.
  So `-VMA` stays high, every memory card stays off, and the bytes are written nowhere.
- **After HBIOS has run**, the flip-flop is set, but R0 is no longer 0000. The 1802 sets R0 to 0000 only in the
  cycle that follows leaving its reset mode (the data sheet: "the first machine cycle after termination of reset is
  an initialization cycle ... X, P, and R(0) are reset"), and on this card the only way into reset mode is the bus
  `-RESET`, which also clears the flip-flop. HBIOS moves its program counter to R3 and leaves R0 at FC31 (HBIOS
  1.0.6, in the emulator), so load mode entered from run or pause stores from FC31 up: in the ROM window, where
  `-VMA` is high, so again no card takes the bytes.

**To load RAM on this card:** load it from the bus driver card with the CPU card out of the bus, as the 2026
bring-ups did; or move SV5 to No ROM (`-VMA` held low, so the memory cards answer at every address), which leaves the
card with no boot ROM until SV5 goes back. Whether a reset can then go straight into load mode is not known: after
every reset IC5's one-shot pulls `-RUN` by itself (section 5), and its rework at IC5 and U1 has not been traced. Today
none of this can happen: load mode is reached only through the front panel header SV6, and SV6 is empty.

*Correction 2026-12-08: this paragraph said load mode works if HBIOS has run since the last reset and load mode is
then entered without a reset. It does not: R0 is then FC31, not 0000. Checked on the A-built emulator's netlist model
(`-VMA` high for a DMA write at 0000 after a reset, low after HBIOS's jump to F003, high at FC31; with SV5 on No ROM,
low after a reset) and against the 1802 data sheet.*

## 8. Flags, Q, the interrupt and DMA

- **Flags.** The 1802 has four flag inputs, EF1-EF4. Four jumper blocks, JP1-JP4, each connect one outside flag line
  to whichever of the four inputs its jumper selects. JP1 takes the bus `-EF` line (pin 25); in the machine it is on
  row 3, so the bus flag is EF3. The IO card pulls that line low when a key has been pressed and not yet read. JP2
  (a flag from the front panel), JP3 (a flag from the 1861) and JP4 (a keyboard flag that comes over the ribbon)
  have no jumper.
- **Q** goes to bus pin 10 and to an LED. No card in the machine uses it.
- **`-INT`** (bus pin 23), the interrupt request, comes in from the bus with a pull-up on this card.
- **DMA**: DMA OUT comes from the ribbon (it was meant for the 1861), DMA IN from the front panel header; both have
  pull-ups, so they stay inactive.
- **The ribbon to the IO card** (SV3, 2 × 8) carries the signals an 1861 graphics chip needs that are not on the
  bus: the state codes SC0 and SC1 (two 1802 pins that say what kind of cycle is running: fetch, execute, DMA or
  interrupt), DMA OUT, the inverted clock and the 1861's flag (to JP3); and a second route for the keyboard flag (to
  JP4). The IO card's 1861 is not used in the machine, and its keyboard flag goes to the bus `-EF` instead (a jumper
  on the IO card), so nothing on the ribbon is used today.
- **The front panel header** (SV6, 2 × 5) brings out the run-control lines, DMA IN and a flag, for a front panel. No
  front panel has been built for this card, and nothing is plugged in.

## 9. The LEDs

The five LEDs are along the top edge of the card as it stands in the machine (the bottom edge in the photo). From
right to left they are LED1 to LED5, as in the pictures of section 5:

| LED | Label | Lights while | In normal running |
|---|---|---|---|
| LED1 | PWR | +5 V is on | on |
| LED2 | WAIT | the WAIT line is high (not paused) | on |
| LED3 | CLEAR | the CLEAR line is high (not reset) | on |
| LED4 | Q | the 1802's Q output is high | as the program sets it |
| LED5 | VMA | `-VMA` is **high**: this card's ROM is answering | glows while HBIOS code runs |

So in run mode WAIT and CLEAR are both lit; in reset only WAIT is; in pause only CLEAR; in load neither. LED4 is
driven by IC6 gate F from Q. LED5 is driven by an inverter on `-VMA` (IC6 gate D) and lights when that line is high,
that is, while the boot ROM is the one answering. Its brightness shows how much of the time the program spends in
HBIOS.

## 10. Two cycles across the cards

The bus carries only A0-A7, so each card that needs the high byte of the address captures it itself during TPA: the
memory card with two CD4042B latches, the 6845 video card with a 74LS373. IC1's A8-A15 never leave this card; they
serve its ROM and its `-VMA` logic. The IO and IDE/CF cards are reached by port number and need no address at all.

**Reading a byte of RAM.** After the boot, the 1802 reads the byte at 1234:

1. The 1802 puts 12 on A0-A7 and raises TPA. IC1 captures 12 as TPA rises; the memory card's latches copy it while
   TPA is high and hold it when TPA falls.
2. On this card A15 is 0, so IC9 is off and the window select is high, and BOOT-OVER is 1. IC7D makes `-VMA` low:
   the boot ROM is off and the bus cards may answer.
3. After TPA falls, the 1802 puts 34 on A0-A7. `-MRD` is low: the cycle is a read.
4. The memory card sees `-VMA` low and A15 = 0, enables its RAM, and the RAM puts the byte at 1234 on D0-D7. The
   6845 video card compares the high byte with its own block, 7, finds no match and keeps off.
5. The 1802 takes the byte from D0-D7 near the end of the cycle.

**Reading a key.** A key has been pressed:

1. The IO card holds the key's code in its input port (a CDP1852) and pulls the bus `-EF` line low. On this card
   JP1, on row 3, takes that line to the 1802's EF3.
2. HBIOS waits in a loop on a branch instruction that tests EF3. The test happens inside the 1802; the bus sees only
   the instruction's own fetches.
3. HBIOS then executes `INP 1`. In its execute cycle the 1802 puts 1 on N0-N2. The IO card answers port 1: the 1852
   puts the code on D0-D7 and clears its flag, so `-EF` goes high again. The IDE/CF card answers only ports 2 and 3
   and keeps off.
4. An input instruction also writes memory: the 1802 takes `-MRW` low with the address held in the register X
   names, so the code is stored in that RAM byte as well as in D. For that address `-VMA` is low as for any RAM
   address, and the memory card stores the byte. `-VMA` plays no part in the port; it only decides who takes the
   memory write.

## 11. The bus pins the card uses

| Group | Pins | Signal | Driven by |
|---|---|---|---|
| **Address** | 15-22 | A0-A7 | the 1802 |
| **Data** | 2-9 | D0-D7 | the 1802 when it writes; the boot ROM when it is read |
| **Timing** | 11, 12 | TPA, TPB | the 1802 |
| **Memory** | 13, 14 | `-MRD`, `-MRW` | the 1802 |
| | 26 | `-VMA` | this card (section 7) |
| **I/O** | 29, 28, 24 | N0, N1, N2 | the 1802 |
| **Flags and Q** | 25 | `-EF` | another card; read here through JP1 |
| | 10 | Q | the 1802 |
| **Interrupt, reset** | 23 | `-INT` | another card; pulled up here |
| | 27 | `-RESET` | U1, at power-on |
| **Power** | 1, 30 | +5 V, ground | |

Every line of the bus is described in [The System-5 bus](bus.md).

## 12. The card as built, against the 2005 design

Everything on this page that the 2005 design and the card in the machine do not share, in one place, with the dates:

- **Chips.** The processor is marked HC1802A (the 2005 design: CDP1802), IC1 is a 74LS374 (74LS373), U1 a DS1232
  (CM1232), IC7 a 7400 (74LS00), IC9 a 74ALS138 (74S138). IC6's marking cannot be read (74LS05). The 2005 design
  calls the 1802 U$1 and the bus connector U$2, names its drawing program gave them; the tinted picture of section 2
  keeps them.
- **The boot flip-flop** (IC8B) is rewired by hand: D high, clock from the latched A15. Worked out from where the
  red wires land in the photographs, not traced (section 7).
- **The reset circuit** carries untraced rework at IC5, U1 and the 1802's socket. The card resets only at power-on:
  the RESET button S1 and a low bus `-RESET` do nothing, and the watchdog is off (section 5).
- **Load mode** cannot load RAM with SV5 on Boot/REMAP: after a reset the boot flip-flop is clear, so no card answers;
  after HBIOS has run R0 is FC31, in the ROM window (section 7). Load RAM from the bus driver card with the CPU card
  out, or with SV5 on No ROM; what a reset then does depends on the untraced IC5 / U1 rework. Today it cannot happen:
  SV6, the only way into load mode, is empty. *Correction 2026-12-08: this line said only that load mode after a reset
  writes nowhere; it writes nowhere after HBIOS has run, too.*
- **The 2026 tests (the bring-up).** On 2026-10-31 the card was brought up again: the bus driver card stepped the
  1802's clock and recorded every cycle from power-on, 20,799 of them, and each matched the emulator. For that, IC8's
  clock pin was lifted out of its socket and wired to the bus driver card's spare line SPARE1.
- **The clock jumper.** On 2026-11-01 Ken replaced that wire with a jumper at IC8's clock input: IC7's oscillator in
  one position, SPARE1 in the other. Its place on the card is not recorded (section 4).
- **The crystal** cannot be read; this page assumes 3.52 MHz, so a 1.76 MHz clock (section 4).
- **The 74LS374's timing**: it may capture the high byte before the byte is valid (section 6; finding T1 of the
  timing review).
- **The jumpers as set:** SV2 at H, SV4 at 7, SV5 at 3-4 (Boot/REMAP), JP1 on row 3, JP2-JP4 empty; nothing on the
  front panel header SV6. The ribbon to the IO card is plugged in but nothing on it is used (section 8).
- **The ROM** holds HBIOS v1.0.6 since 2026-11-15.

The photo at the top was taken on 2026-10-07, before the jumper and the v1.0.6 ROM.

## Where to read more

- [CPU card: theory of operation](cpu-card.md): every part, jumper and header, and the known problems.
- The [schematics book](pdf/system5-schematics.pdf): the 2005 design, redrawn, without the rework.
- `hardware/cpu/eagle/rev-a/rework/README.md` in the repository: the rework, worked out from photographs of the card,
  and how the flip-flop's wiring was deduced.
- `hardware/cpu/eagle/rev-a/bringup/README.md` in the repository: the 2026-10-31 bring-up, when the bus driver card
  stepped the 1802's clock and recorded every cycle.
- The [timing review](../../hardware/TIMING-REVIEW.md): finding T1, the 74LS374's race with the high byte.
- [CPU card Rev D](cpu-card-rev-d.md): the 2026 card that is to replace this one.
- [The System-5 bus](bus.md) and [The system and how it works](system.md): the bus and the machine around the card.
