# Memory card: an introduction, with pictures

The memory card gives System-5 its working memory and its program ROM. The card in the machine is **Rev E**,
called MEM3-E on its silkscreen (the printing on the board); this page and the other System-5 pages call it simply
Rev E. It was built and tested on 2026-10-31 and has been the machine's memory card ever since. It has sockets for
two 32K static RAMs and two 32K EPROMs. Two fields of jumpers decide, for each 4K block of addresses, which chip
answers. In the machine one RAM and one EPROM are fitted. Together they fill 56K of the 64K address space and leave
two 4K gaps for other cards.

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what RAM, ROM, an address and a gate are. Neither needs to have seen
System-5 before. The full theory of operation, with every part and the card's history, is
[Memory card: theory of operation](memory-card.md). The schematic is
`hardware/memory/kicad/rev-e/memory-rev-e-schematic.pdf`.

![The memory card Rev E, upright as it sits in the bus, connector at the bottom](../../hardware/memory/kicad/rev-e/photos/2026-11-15-front-1.jpg)

*Rev E as fitted for the machine, photographed out of the bus on 2026-11-15, upright as it sits in the bus, with
the bus connector at the bottom.*

## 1. Where the card sits in the machine

![The five cards of System-5 above the bus, the memory card outlined](images/memory-in-the-machine.svg)

*All five cards are wired to the same 30 lines; the arrows show which lines each card uses. The CPU card drives the
address; the memory card only listens to it, and drives the data in a read. The IO and disk cards use no address
line.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05. Only one was ever built; this
page calls it "the machine". It is a card system: a backplane (a board of sockets, wired pin to pin) lies flat, and
each card stands in one of its sockets. The cards in the machine are:

| Card | What it does |
|---|---|
| CPU card | the CDP1802 processor, its clock and reset, and a 4K boot ROM at F000-FFFF |
| **Memory card** (this page) | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video card | the text screen; its video RAM and its controller chip answer at 7000-7FFF |
| IO card | the keyboard, read through an input port |
| IDE/CF card | the disk: a CompactFlash card in an IDE adapter, reached through two ports |

**Conventions on this page.**

- A name that starts with a minus sign is **active low**: the signal means "yes" when the wire is at 0 V. `-MRD`
  low means "read now". The schematics draw the same thing as a bar over the name; this page uses the minus sign
  for all of them, bus lines and chip pins alike.
- Addresses and bytes are **hexadecimal** and written without a prefix: 7000 is the hexadecimal number 7000
  (28,672). A range such as 0000-6FFF includes both ends.
- A **4K block** is one sixteenth of the 64K address space, 1000 hexadecimal bytes long, named by the top
  hexadecimal digit of its addresses: block 0 is 0000-0FFF, block 9 is 9000-9FFF, block F is F000-FFFF.
- "**Selected**" or "**enabled**" for a memory chip means its chip-enable pin `-CE` is low: the chip is awake and
  can answer.
- Two colour schemes run through the pictures. **The areas of the card** have the colours of the table in
  section 2 (RAM teal, EPROM yellow, and so on). **The kinds of signal** have their own: address blue, data green,
  control red.

**The bus** is a single row of 30 pins, 0.1 inch apart, along the bottom edge of each card. A pin of one card is
joined to the same pin of every other card. Pin numbers on this page count along the card's own 30-pin connector,
as in [The System-5 bus](bus.md): pin 1 is +5 V and pin 30 is ground. The machine's backplane (a 2009 board) has
six sockets of 36 pins; a 30-pin card such as this one sits in the middle 30 (contacts 4-33), and the three
contacts at each end are extra lines it does not use.

**Sharing a wire.** Every card sees every wire, so at any moment only one chip may **drive** a wire (set it to 0
or 1); all the others must let go of it and only listen. A chip that has let go is said to float its pins.

**Who drives what.** The 1802 on the CPU card is the only **master**: the only chip that starts a transfer. It
drives the address, the two timing pulses and the two memory **strobes** (the pulses that say "read now" and
"write now"). The data lines go both ways: the 1802 drives them when it writes, and the card that owns the address
drives them when the 1802 reads. The memory card never drives anything but the data lines, and only while it is
being read.

**An address in two halves.** An address is 16 bits, 0000 to FFFF, but the 1802 has only eight address pins. It
sends the address in two halves on the same eight wires, called A0-A7 on the bus: first the high byte, then the low
byte. A short pulse, **TPA**, marks the high byte. Every card that needs the high byte has to catch it while TPA is
high and keep it (section 3). So the bus pin called `A3` carries address bit 11 first, and address bit 3 for the rest
of the cycle.

**The signals this card uses:**

- **TPA** ("timing pulse A"): high while the high byte of the address is on A0-A7.
- **`-MRD`** ("memory read"): low while the 1802 wants to read a byte from memory.
- **`-MRW`** ("memory write"; the 1802's own data sheet calls it `-MWR`): pulses low when the 1802 writes a byte.
- **`-VMA`** ("valid memory address"): low when a card on the bus may answer; high while the CPU card's own boot
  ROM is answering, so that no other card answers at the same time.
- **D0-D7**: the eight data lines.

The 1802's second timing pulse, **TPB**, comes near the end of every cycle; this card does not use it.

**A bus cycle** (the 1802 data sheet's "machine cycle") is one transfer of one byte, and lasts 8 clocks. The 1802
runs at about 1.76 MHz, so one bus cycle takes about 4.5 µs. (Nobody has yet checked the marking on the CPU card's
crystal; 1.76 MHz is what the timing review assumes.)

**What the 1802 does with memory.** Every instruction fetch, every read and every write of a byte is one bus cycle
to memory. The 1802's two I/O instructions, `OUT` and `INP`, also use memory, and the memory card cannot tell them
from ordinary cycles. A **port** is one of seven numbered I/O addresses, separate from memory; the 1802 puts the
port number on three bus lines (N0-N2), and the card that owns that port answers. `OUT` sends a byte from memory to
a port, so it is a memory read; `INP` takes a byte from a port and stores it in memory, so it is a memory write. The
card that owns the port takes the byte from the data lines, or puts it there, in the same cycle.

**After a reset.** A reset sets the 1802's program counter to 0000, so its first instruction comes from address
0000, where this card's RAM sits and nothing useful is yet stored. So for a while after a reset the CPU card's boot
ROM answers at every address below 8000 and holds `-VMA` high, keeping every other card quiet. The boot code jumps to its
proper place at F000 or above; once the 1802 first reaches an address of 8000 or above, the CPU card's ROM answers
only at F000-FFFF and lets `-VMA` go low for every other address (the [CPU card page](cpu-card-intro.md) explains
how). From then on this card answers in its own blocks.

## 2. The card at a glance

![The memory card Rev E with each area tinted in its colour, with a colour key underneath](images/memory-rev-e-areas.png)

*The same card drawn from its KiCad board, upright as in the bus, each area tinted in the colour this section's
table gives it. Dashed: IC3 and IC11, sockets empty in the machine.*

Each area keeps its colour in the tinted drawing, the map, the jumper picture, the block diagram and the enable
picture.

| Area | Chips | Type | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **Address in** (violet) | IC7, IC8; IC6, IC9 | CD4050B buffers; CD4042B latches | take A0-A7, `-MRD` and `-MRW` from the bus; catch the high byte of the address during TPA and hold it as A8-A15 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Block decode** (orange) | IC2, IC4, IC13, IC15; RN1-RN4; SV1-SV4 | 74151 multiplexers, one per memory socket; 4.7 kΩ pull-up networks; jumper blocks | for each memory socket, look up the jumper for the 4K block being addressed |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **Bank selects and chip enables** (pink) | IC14, IC12 | 7432 OR gates | combine `-VMA`, the top address bit and each socket's jumper into that socket's `-CE` |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **RAM** (teal) | IC1 (fitted), IC11 (empty) | 62256, 32K × 8 static RAM | hold the bytes the 1802 writes; IC1 answers at 0000-6FFF in the machine |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **EPROM** (yellow) | IC5 (fitted), IC3 (empty) | 27C256, 32K × 8 EPROM | hold a program burned in a programmer; IC5 answers at 8000-EFFF in the machine |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **LEDs** (brown) | LED1-LED5, R1-R5 | LEDs, 470 Ω | a power LED (PWR) and one LED per memory socket, lit while that socket is enabled |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Power and bus** (grey) | U$1; C1, C2, C4-C16 | the bus connector; capacitors | +5 V and ground; places for a 0.1 µF capacitor beside each chip, and one 10 µF capacitor (C8) for the whole card |

The board is 141 × 96 mm with four copper layers: two inner layers are whole sheets of ground and +5 V, and the
signals run on the outside. The connector's odd reference, U$1, is carried over from the 2005 schematic. There is no
C3.

**What is fitted.** In the machine IC1 (the low RAM) and IC5 (the high EPROM) are fitted, with all four 74151s; the
sockets of IC3 and IC11 are empty. The photo shows an Atmel AT27C256 in IC5, a Cypress CY62256 in IC1, 74LS151s in
the four decoder positions (IC2, IC4, IC13, IC15) and 74HC32s in IC12 and IC14. The schematic specifies 74HCT151 for
the four decoders and 74LS32 for IC12 and IC14; the machine runs correctly with the chips in the photo. Of the
fourteen 0.1 µF places, six hold a capacitor in the photo (C5, C6, C9, C12, C13, C16), with C8. The closing section
lists both as not yet confirmed.

## 3. Sixteen address bits on eight wires

Before the card can decode an address it must have all sixteen bits, and the bus carries only eight at a time.

![The start of a bus cycle: the high byte on A0-A7 during TPA, caught by the latches](images/memory-address-latch.svg)

*The latches follow A0-A7 while TPA is high and hold the high byte when it falls. The numbers count clocks; clock k
starts at line k. Worst-case times, from the 1802 data sheet and the chips' data sheets.*

1. **The high byte arrives.** Early in the cycle the 1802 puts address bits 8-15 on A0-A7 and raises TPA.
2. **The latches follow it.** IC6 and IC9 are CD4042B latches, four bits each. A latch of this kind works in two
   ways. While its clock input is high it is **transparent**: each output simply copies its input. When the clock
   falls it **holds**: the outputs keep the value they had at that instant, whatever the inputs do afterwards. TPA
   is the clock. So while TPA is high, the latch outputs copy the high byte; IC6 gives A8-A11 and IC9 gives A12-A15.
3. **TPA falls, and the latches hold.** From now until the next cycle's TPA the card has A8-A15 on the latch
   outputs.
4. **The low byte arrives** on the same eight wires, and goes on to the memory chips as A0-A7.

At that point the card has the whole address: A0-A7 from the bus, A8-A15 from the latches. A CD4042B also has an
inverted output for each bit, and IC9's inverted A15 is used once, for the high bank's select (section 5).

**Why the latch holds at the right moment.** The 1802's data sheet guarantees that the high byte is still on the
wires when TPA falls, so a latch that holds on TPA's falling edge always keeps the right byte. (The CPU card's own
latch works differently; see the [timing review](../../hardware/TIMING-REVIEW.md), finding T1.)

**Why the buffers.** A0-A7, `-MRD` and `-MRW` do not go to the chips straight from the bus. They first pass through
IC7 and IC8, CD4050B **buffers**: each takes an input and repeats it on its output, unchanged, with the strength to
feed several chip inputs. Inside the card each address line feeds a latch and four memory sockets; thanks to the
buffer, each bus wire is loaded by just one chip input on this card. Three groups go in without a buffer: TPA, to the
latches' clock; `-VMA`, to the OR gates of section 5; and D0-D7, to the memory sockets.

## 4. The jumpers

![The two jumper fields with the shunts as fitted in the machine](images/memory-jumpers.svg)

*The two jumper fields, with the shunts as fitted in the machine.*

Near the top of the card are two jumper fields, labelled **HI 32K** (the eight blocks of 8000-FFFF) and **LO 32K**
(the eight blocks of 0000-7FFF). Each block has three pins side by side, labelled on the board **ROM**, **GND** and
**RAM**:

- the middle pin is ground;
- the ROM pin is that block's input on the EPROM socket's 74151;
- the RAM pin is that block's input on the RAM socket's 74151.

Each 74151 input is held at 1 by a 4.7 kΩ resistor to +5 V (one of the eight in a resistor network, RN1-RN4); a
resistor used this way is called a **pull-up**. A shunt (a small jumper plug) from GND to ROM pulls the EPROM's input
for that block to 0, and so gives the block to the EPROM. A shunt from GND to RAM gives it to the RAM. With no shunt,
both inputs stay at 1 and the block is left free for another card. A block has one GND pin and the shunt can reach
only one side, so a block can never be given to both chips. On the board the ROM pins are SV3 and SV4; the GND and
RAM pins are SV1 and SV2, each a two-row header.

**As set in the machine:**

| Field | Blocks | Shunt | Result |
|---|---|---|---|
| LO 32K | blocks 0 to 6 (0000-6FFF) | GND to RAM | IC1, 28K of RAM |
| LO 32K | block 7 (7000-7FFF) | none | free for the 6845 video card |
| HI 32K | blocks 8 to E (8000-EFFF) | GND to ROM | IC5, 28K of EPROM |
| HI 32K | block F (F000-FFFF) | none | free for the CPU card's boot ROM |

Most labels on this card's silkscreen read correctly with the card lying flat, connector to the left, so in the
machine they read sideways; the five LED labels read upright. On later System-5 cards every label is printed to read
upright with the card standing.

## 5. Inside the card

![Block diagram of the memory card: address in, block decode, bank selects and chip enables, the chips and the data path](images/memory-block-diagram.svg)

*From the bus connector on the left to the chips on the right. A dot joins two lines; lines that only cross are not
joined.*

**The address path.** A0-A7 come in through the buffers (IC7, IC8). They go to every memory socket as A0-A7, and to
the latches (IC6, IC9), which capture A8-A15 while TPA is high. A8-A14 go on to every socket. A12-A14 also go to the
three select inputs of all four 74151s. A15 goes to the OR gates only.

**The bank selects.** Two OR gates of IC14 make them:

| Bank select | Gate | Inputs | Low when |
|---|---|---|---|
| low bank | IC14 gate A | `-VMA`, A15 | `-VMA` is low **and** A15 is 0: an address in 0000-7FFF that a bus card may answer |
| high bank | IC14 gate B | `-VMA`, inverted A15 | `-VMA` is low **and** A15 is 1: an address in 8000-FFFF that a bus card may answer |

An OR gate's output is 0 only when both inputs are 0. With active-low signals that is an AND of the two conditions:
"this bank, and a valid address".

**The block lookup.** Each memory socket has its own 74151, an **8-to-1 multiplexer** ("mux"): three select inputs
choose one of its eight data inputs, and its output Y copies that input. The selects are A12-A14, so the mux always
passes on the input for the block being addressed, and that input is the jumper of section 4. Y is 0 when the block
is jumpered to this socket. The 74151's enable pin is wired to ground, so the mux is always active, and its second
output (the inverse of Y) is not used.

**The chip enables.** Four more OR gates each combine one socket's mux output with its bank's select. The picture
below follows one of them, IC5's, gate by gate, for the address 9234.

![IC5's enable, gate by gate: the jumper and pull-up, the 74151, the two OR gates, the chip and its LED](images/memory-enable-chain.svg)

*IC5's enable for the address 9234. Every signal in the chain is active low, so each 0 means "yes".*

The four sockets are built alike. One row per socket:

| Socket | Name | Bank | Jumper pins | Pull-ups | Mux | Chip-enable gate | LED | In the machine |
|---|---|---|---|---|---|---|---|---|
| IC1 | RAM LO | low | SV2, RAM side | RN1 | IC2 | IC14 gate C | LED2 | 62256 fitted; blocks 0 to 6 |
| IC3 | EPROM LO | low | SV3, ROM side | RN2 | IC15 | IC14 gate D | LED4 | empty; no block jumpered |
| IC11 | RAM HI | high | SV1, RAM side | RN3 | IC4 | IC12 gate A | LED3 | empty; no block jumpered |
| IC5 | EPROM HI | high | SV4, ROM side | RN4 | IC13 | IC12 gate B | LED5 | 27C256 fitted; blocks 8 to E |

A socket's `-CE` is low only when its bank select is low **and** its mux output is low: its bank is selected and its
block is jumpered to it. All four muxes work on every cycle, so in a cycle at 9234 the low bank's muxes also look at
block 1 (1000-1FFF), and IC2's output is 0 because block 1 is jumpered to RAM. What stops the low RAM answering is
its OR gate: the low-bank select is high, so the gate's output stays high. IC12's other two gates are spare, their
inputs tied to ground.

**The data path** is nothing but wire: D0-D7 run from the bus connector straight to the data pins of all four memory
sockets. A memory chip drives its data pins only while its `-CE` and its `-OE` (output enable) are both low, and
floats them otherwise. With the jumpers as set, at most one of this card's chips is enabled at a time, so at most one
drives.

**The strobes.** The buffered `-MRD` goes to the `-OE` of all four sockets: a selected chip drives the bus only
during a read. The buffered `-MRW` goes to the `-WE` (write enable) of the two RAMs. Nothing on the card can write
to an EPROM: its programming pin (VPP) is tied to +5 V, and it is written in a programmer off the card.

## 6. Following an address

This section follows three addresses through the card, using the pieces of sections 3 to 5.

![Three addresses bit by bit: the bank, the block and the chip that answers](images/memory-address-walk.svg)

*Three addresses followed through the card: 9234 (the EPROM), 7123 (the 6845 card, not this one) and 0000 just after
a reset, with `-VMA` high (the CPU card's boot ROM answers).*

**Address 9234, a byte of the EPROM.** The cycle is a read, and `-VMA` is low.

- The high byte, 92, arrives while TPA is high. In binary it is 1001 0010, so A15 = 1, A14-A12 = 001 (block 9,
  9000-9FFF) and A11-A8 = 0010.
- A15 = 1, with `-VMA` low, makes the high-bank select low; the low-bank select stays high.
- The two high-bank 74151s (IC13 for the EPROM socket, IC4 for the RAM socket) both pass on their input 1, because
  A14-A12 is 001. In the machine the shunt for block 9 joins IC13's input 1 to ground, so IC13's output is 0. IC4's
  input 1 has no shunt and its pull-up holds it at 1, so IC4's output is 1.
- For EPROM HI (IC5) the OR is of IC13's output (0) and the high-bank select (0): 0, so **IC5 is enabled**. For RAM
  HI (IC11, an empty socket) the OR is of IC4's output (1) and the high-bank select (0): 1, so it stays off.
- IC5 receives A0-A14 = 001 0010 0011 0100, its byte 1234. `-MRD` is low, so it puts that byte on D0-D7. LED5
  (EPROM HI) lights.

**Address 7123, in the gap.** `-VMA` is low here too.

- A15 = 0: the low-bank select goes low. A14-A12 = 111: block 7.
- Neither IC2 (the RAM socket's 74151) nor IC15 (the EPROM socket's) has a shunt on input 7, so both outputs are 1,
  and both `-CE`s stay high.
- Nothing on this card is enabled. The 6845 video card answers instead. Here `-VMA` does not help: only the missing
  jumper keeps this card off the data lines.

**Address 0000 just after a reset.** Block 0 is jumpered to the RAM, so on the address alone IC1 would answer.

- But the CPU card's boot ROM is answering every address (section 1, "After a reset"), so it holds `-VMA` high.
- With `-VMA` high, both bank selects are high, so no chip on this card can be enabled, whatever the address and
  whatever the jumpers say. Only `-VMA` keeps the RAM quiet here.
- At F000-FFFF both protections work: the CPU card holds `-VMA` high whenever its ROM answers, and block F has no
  jumper. Either alone would keep this card quiet there.

**Changing the map.** To have RAM at C000-CFFF instead of EPROM, fit a 62256 in IC11 (with its pull-up network RN3
in place) and move the block C shunt in the HI 32K field from the ROM side to the RAM side. IC11 then answers at
C000-CFFF with its own bytes 4000-4FFF, and IC5's bytes 4000-4FFF can no longer be reached. The rest of the map is
unchanged.

**A wrong jumper.** A shunt on block 7, to either side, makes this card answer at 7000-7FFF as well as the video
card. Every read there then has two cards driving D0-D7 at once: the byte the 1802 reads is garbage, the screen
shows wrong characters, and the two chips fight with large currents for as long as it lasts. A shunt on block F does
no harm while the CPU card holds `-VMA` high at F000-FFFF; but it serves no purpose, and leaving block F free keeps
the card safe with a CPU card set another way.

## 7. The memory map

The 64K address space is sixteen 4K blocks. On this card **the top address bit, A15, picks a half** (a "bank"):
0000-7FFF is the low bank and 8000-FFFF the high bank. Each bank has two sockets, one RAM and one EPROM. A jumper per
block gives the block to one of the two chips, or to neither.

![The 64K memory map: which card answers in each 4K block](images/memory-map.svg)

*The 64K map with the jumpers as set in the machine; each block has the colour of the chip that answers in it.*

As jumpered in the machine:

| Addresses | Who answers | Which bytes of the chip | What is there |
|---|---|---|---|
| 0000-6FFF | this card's RAM, IC1 | its bytes 0000-6FFF | Elf/OS and its programs, and the monitor's stack |
| 7000-7FFF | **not this card**: the 6845 video card | none | the screen's characters at 7000-77FF, the video controller at 7800 |
| 8000-EFFF | this card's EPROM, IC5 | its bytes 0000-6FFF | Mike Riley's Elf/OS v5 installer (since 2026-11-15) |
| F000-FFFF | **not this card**: the CPU card's boot ROM | none | HBIOS: the monitor and the BIOS |

IC1's bytes 7000-7FFF and IC5's bytes 7000-7FFF are never used: blocks 7 and F have no jumper.

The names in the last column: **Elf/OS** is the disk operating system the machine runs, written by Mike Riley; it
loads from the CompactFlash card into RAM. **HBIOS** is the program in the CPU card's boot ROM. It holds the
**monitor** (a small program for typing commands, looking at memory and starting programs) and the **BIOS** (the
routines that Elf/OS calls to use the screen, keyboard and disk). The **installer** is Mike Riley's program that puts
Elf/OS onto a fresh CompactFlash card; it runs from the EPROM when started from the monitor.

Two things follow from the wiring:

- **Each chip sees address bits A0-A14 only.** A15 is used up in choosing the bank. So in the high bank the chip's
  byte is the address minus 8000: the EPROM byte for address 9234 is the chip's byte 1234. A ROM image for IC5 is
  therefore written starting at the chip's byte 0000, and it runs at 8000.
- **A block with no jumper is a gap, not a fault.** Blocks 7 and F have no jumper. No chip on this card is enabled
  there, so the card stays off the data lines, and the 6845 card and the CPU card's ROM can answer. The price is
  that the top 4K of each chip can never be reached; the machine has never needed it.

The software's own view of memory (where Elf/OS loads, where the BIOS keeps its variables) is in the
[Programmer's guide](programmers-guide.md).

## 8. A read and a write

![A read cycle on the memory card](images/memory-read-cycle.svg)

![A write cycle on the memory card](images/memory-write-cycle.svg)

*A read and a write as seen at the card: the bus signals, the latch outputs and one chip's `-CE`. Worst-case times,
from the 1802 data sheet and the chips' data sheets; clock k starts at line k.*

The two pictures are of an instruction such as **LDN**, which loads the 1802's accumulator (called D) from the
address held in one of its sixteen registers, and of one such as **STR**, which stores D at such an address.

**A read.** The latches catch the high byte while TPA is high (section 3). The CPU card decides about `-VMA` from
the high byte, and by about clock 2.2 the decode has settled and the one chip whose bank and block match is
enabled. `-MRD` is low from about clock 1.5, so once the chip's `-CE` and `-OE` are both low (about clock 2.3) it
drives D0-D7. The low byte follows, valid by about clock 3.1. A memory chip needs at most a few hundred nanoseconds,
after its address settles, to put out its byte: IC5's is valid by about clock 3.7. The 1802 takes the byte at clock
7.5, just before TPB falls (200-300 ns after it), about 2.5 µs after the low byte arrived and some 2.1 µs after the byte was ready. `-MRD` goes
high just after clock 8, and the chip lets go of the data lines.

**A write.** The same, but `-MRD` stays high, so no chip drives. The 1802 drives D0-D7 itself and pulses `-MRW` low
from clock 5 to clock 7. A 62256 takes the byte when `-WE` goes back high, at the end of that pulse (a little after
clock 7, through IC8), and the 1802 keeps the data on the wires until after that edge. A write to an address in the
EPROM's blocks does nothing: the EPROM is enabled, but nothing reaches a write pin.

**One small overlap at the start of a read.** The latches keep the previous cycle's high byte until TPA rises, and
with slow parts the new byte has passed through the buffer and the latch only by about clock 2.1, so a chip's
`-CE` can change as late as clock 2.24 (1275 ns). Meanwhile `-MRD` falls for the new read at about clock 2 (1107 ns).
For that moment the chip enabled in the *previous* cycle still has `-CE` low and now `-OE` low too, so it drives the
data lines. That matters only when the new read belongs to another card: a read in block 7 (the video card) straight
after a cycle in which IC1 or IC5 was enabled. Then both cards drive D0-D7 for up to about 230 ns. No data is lost,
because the 1802 takes the byte at clock 7.5, some three microseconds later, long after the old chip has let go;
the cost is a short burst of current and ground noise. With typical parts the latch is quick enough that it does
not happen at all. The machine has always run correctly in spite of it. It is finding C1 of the
[timing review](../../hardware/TIMING-REVIEW.md). The review also lists the step from IC1 or IC5 to the CPU card's boot ROM at F000;
that one does not happen. There `-VMA` rises, and through IC14 and IC12 forces this card's `-CE` high by 996 ns, so
the chip has let go by 1056 ns, before its own `-OE` returns at 1107 ns: 51 ns to spare at 1.76 MHz, 17 ns at 2 MHz
(the review's correction of 2026-12-08).

## 9. The LEDs

Five LEDs stand along the top edge of the card (the front edge, away from the bus). From left to right:

| LED | Label on the board | Lights while |
|---|---|---|
| LED5 | EPROM HI | IC5 is enabled (8000-EFFF in the machine) |
| LED4 | EPROM LO | the IC3 socket is enabled: no block is jumpered to it, so never |
| LED3 | RAM HI | the IC11 socket is enabled: no block is jumpered to it, so never |
| LED2 | RAM LO | IC1 is enabled (0000-6FFF in the machine) |
| LED1 | PWR | +5 V is on |

Each socket's LED is in series with a 470 Ω resistor, between +5 V and that socket's `-CE` line. When the OR gate
drives `-CE` low, current flows and the LED lights; when `-CE` is high there is no voltage across it. The LED needs
no chip in the socket, only the gate. A running program switches the chips on and off many thousands of times a
second, so each LED glows brighter the more of the time its chip is enabled.

## 10. The bus pins the card uses

| Group | Pins | Signal | On the card |
|---|---|---|---|
| **Address** | 15-22 | A0-A7 | through IC7 / IC8 to every socket and to the latches |
| | 11 | TPA | straight to the clock of the latches IC6 and IC9 |
| **Data** | 2-9 | D0-D7 | straight to every socket's data pins |
| **Control** | 13 | `-MRD` | through IC8 to every socket's `-OE` |
| | 14 | `-MRW` | through IC8 to the RAMs' `-WE` |
| | 26 | `-VMA` | straight to the bank-select gates, IC14 A and B |
| **Power** | 1, 30 | +5 V, ground | the two inner planes, which feed every chip and the LEDs |

Not connected on this card: Q (pin 10), TPB (12), `-INT` (23), N0-N2 (29, 28, 24), `-EF` (25) and `-RESET` (27). The
card needs no reset: nothing on it has to be put into a known state at power-up.

Every line of the bus is described in [The System-5 bus](bus.md).

## What is not yet confirmed

- **The clock.** The marking on the CPU card's crystal has not been read; the times on this page assume 1.76 MHz,
  as the timing review does.
- **The chip types.** The photo shows 74LS151s and 74HC32s where the schematic specifies 74HCT151s and 74LS32s;
  the full page's notes on building Rev E give the reason for the 74HCT151. The machine runs with the chips in the
  photo.
- **The capacitors.** The photo shows six of the fourteen 0.1 µF capacitors fitted (C5, C6, C9, C12, C13, C16), and
  C8.
- **Reset on the CPU card.** The CPU card as built carries hand-made changes to its boot circuit; how they are wired
  has been worked out from photographs ([CPU card page](cpu-card-intro.md)).

## Where to read more

- [Memory card: theory of operation](memory-card.md):
  - every part of the card;
  - the earlier revisions (Rev B, reworked, was the memory card until 2026-10-31);
  - the design review's finding that Rev C fixed;
  - building notes, and Rev F, the next revision (drawn, not ordered).
- `hardware/memory/kicad/rev-e/bringup/README.md`: how Rev E was tested on the bench before it went into the machine,
  using the bus driver card (a test card that stands in for the CPU card): RAM over all of 0000-6FFF, the EPROM read
  back over all of 8000-EFFF.
- [The System-5 bus](bus.md) and [The system and how it works](system.md): the bus and the machine around the card.
