# 6845 video card: an introduction, with pictures

The 6845 video card gives System-5 its text screen: 16 rows of 64 characters on a composite monitor (the kind of
monitor or TV that takes one video cable, with a yellow RCA plug). It is named after its main chip, the 6845 CRT
controller (CRT: cathode-ray tube, the picture tube of the monitors of the time). The card in the machine is
**Rev B**, built in 2005. Its video circuit is the one Bob Haas published in BYTE magazine in May 1979 ("Single Chip
Video Controller"), almost gate for gate. The part that connects it to the computer's processor, and the dual-port
video RAM (section 5), are the work of System-5's designer and builder, Ken Rother.

The page is written for two readers: an electronics builder who reads schematics and knows 74-series logic (the
standard family of small logic chips), and a hobbyist who knows what RAM, ROM, an address, a gate and a flip-flop
are. Neither needs to have seen System-5 before. A fuller, more technical page and the schematic are linked at the
end. A new version of the card, with a keyboard socket added, is on order; it has its own page, also linked at the
end.

![The 6845 video card Rev B, built, with the bus connector at the left](../../hardware/video-6845/eagle/rev-b/photos/2026-10-07-front-1.jpg)

*Rev B as built, photographed in October 2026. Here the bus connector is along the left edge; in the machine the
card stands with that edge at the bottom. The two large chips are the dual-port video RAM (left) and the 6845
(right).*

## Reading this page

- **Active low.** A signal whose name starts with a minus sign (`-MRD`) is "on" when its wire is low, near 0 V.
- **Hexadecimal.** Addresses and bytes are hexadecimal, written without a prefix: 7000 is the hexadecimal number
  7000, and a range such as 7000-77FF includes both ends. Counts and sizes (64 characters, 263 scan lines, 9 MHz)
  are ordinary decimal numbers. So in "7000 + 64 × row + column" the 7000 is hexadecimal and the 64 decimal: row 1,
  column 0 is at 7040.
- **A 4K block** is one sixteenth of the 64K address space, named by the top hexadecimal digit: 7000-7FFF is block 7.
- **A bus cycle** is one memory or port access by the processor: one read or one write.
- **Gates** are named by their chip and a letter: IC5 gate B in the text, IC5B in the pictures.
- **Colours.** Each area of the card has its own colour, listed in the table in section 2; the pages for the other
  cards use the same colours for the same kinds of job. Wires are coloured by what they carry: address blue, data
  green, control red.

## 1. Where the card sits in the machine

![System-5's five cards above the bus, the 6845 video card marked, with arrows for who drives the address, the data and the control lines](images/video-in-the-machine.svg)

**The machine.** System-5 is Ken Rother's computer built round the RCA 1802 processor, designed in 2004-05. Only one
was built; this page calls it "the machine". It is built from plug-in cards: a backplane (a board of sockets, wired
pin to pin) lies flat, and each card stands in one of its sockets. The cards in the machine are:

| Card | What it does |
|---|---|
| CPU card | the 1802 processor, its clock and reset, and a 4K boot ROM at F000-FFFF |
| Memory card | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| **6845 video card** (this page) | the text screen; its video RAM and its controller chip answer at 7000-7FFF |
| IO card | the keyboard, read through an input port (an address the processor reads with its `INP` instruction) |
| IDE/CF card | the disk: a CompactFlash card in an adapter for the IDE disk connector, reached through two ports |

The memory card leaves a gap at 7000-7FFF, between its RAM and its EPROM. That 4K block belongs to this card.

**The bus** is a single row of 30 pins, 0.1 inch apart, along one edge of each card. A pin of one card is joined to
the same pin of every other card, so all cards see the same 30 wires. Pin numbers on this page are the ones in
[The System-5 bus](bus.md): pin 1 is +5 V and pin 30 is ground.

**The screen is memory.** To the 1802 the screen is a block of memory: a program writes the character code for row
r, column c (both counted from 0) into address 7000 + 64 × r + c, and the character appears there. The card reads
that memory on its own, sixty times a second, and turns it into the video signal. No program has to "draw" anything.

**HBIOS** is the program in the CPU card's boot ROM: the machine's BIOS (the basic input and output routines that
other programs call) and its monitor (a small program for looking at and changing memory). Mike Riley wrote it in
2005; the machine runs a version extended in 2026. At power-on it loads the 6845's registers with the values from
the BYTE article and clears the screen. After that, **a key press travels like this**: the IO card holds the key's
code in its input port and pulls the flag line `-EF` low; HBIOS sees the flag (the 1802 reads it as EF3), reads the
code with `INP 1`, and writes it at the cursor's address in 7000-73FF. Then it moves the cursor on: it keeps the
cursor's place at 77FE-77FF, in the video RAM past the end of the screen, and copies it into two of the 6845's
registers, which draw the cursor (section 9). At the end of the bottom row it moves every row up one.

**An address in two halves.** An address is 16 bits, A0-A15, but the 1802 has only eight address pins, which are
A0-A7 on the bus. It sends the high byte (A8-A15) first, while a short pulse called **TPA** is high, then the low
byte (A0-A7) on the same wires. A card that needs the high byte catches it while TPA is high (section 3).

**The bus signals this card uses:**

- **Address:** A0-A7, carrying both halves of the address in turn.
- **Data:** D0-D7, the eight data lines.
- **Control:**
  - **TPA**: high while the high byte of the address is on A0-A7.
  - **TPB**: a second pulse, near the end of each bus cycle. It times the 6845's transfers with the processor.
    (The 6845 draws the picture on a separate clock made on the card, section 7.)
  - **`-MRD`** ("memory read"): low while the 1802 reads memory.
  - **`-MRW`** ("memory write"): low while the 1802 writes memory. The 1802's own pin is called MWR; the bus has
    always called the line `-MRW`, and the board is printed so.
  - **`-VMA`** ("valid memory address"): low when the address is meant for a card on the bus. The CPU card holds it
    high while its own boot ROM is answering.
  - **`-RESET`**: low at power-on; it resets the 6845.

The pins are listed with their numbers in section 4.

## 2. The card at a glance

![The 6845 video card drawn standing as in the machine, each area tinted in its colour, with a colour key underneath](images/video-rev-b-areas.png)

*The card as its design file draws it, standing as it does in the backplane. Each area has the colour given in the
table below.*

Read the table as a map. Each area has its own section below, given in the last column; there is no need to follow
every row yet.

| Area | Parts | What it does | Section |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **High-address latch** (violet) | IC2 (74LS373) | holds A8-A15 once TPA has fallen, to the end of the bus cycle | 3 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Block decode** (orange) | IC4 (74LS85 comparator), SV1 (jumper block), RN1 (a pack of 10 kΩ resistors), IC5 gates A and B, IC6 gates E and F | responds only to addresses in the 4K block set by the jumpers; picks the RAM or the 6845 inside it | 3 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **Video RAM** (teal) | IC1 (IDT7134, 4K × 8 dual-port RAM) | holds the characters; the 1802 writes it from one side, the card's picture circuit reads it from the other | 5 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **CRT controller** (pink) | IC3 (HD6845, sold by Hitachi as HD46505) | counts characters and scan lines, makes the sync pulses and the cursor, and addresses the RAM for the picture | 6, 8 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Clocks** (lime) | Q1 (9 MHz crystal), R2 and R3 (1 kΩ), IC6 gates A-C, IC8 (74LS163 counter), IC5 gate C; R4 (1 kΩ pull-up) | the dot clock (9 MHz) and the character clock (dot clock ÷ 6) | 7 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Character pipeline** (yellow) | IC10, IC7 (74LS174, six flip-flops each), IC12 (2732 font ROM), IC11 (74LS166 shift register) | turns each character code into dots | 8 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **Reverse, cursor and blanking** (brown) | IC13 (74LS86, exclusive-OR), IC9 (74AS175, four flip-flops), IC5 gate D | reverse video, the cursor, and a dark margin round the text | 9 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **Video out** (brown) | IC14 (7416 open-collector drivers), R5 (33 Ω), R6 (270 Ω), the RCA jack, X1 (9-pin D connector) | mixes dots and sync into composite video | 10 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Bus connector and unfitted parts** (grey) | the bus connector (U$1 in the design file); C1-C15, LED1, R1 | the 30 bus pins; places on the board for capacitors and a power LED | 4 |

IC5 and IC6 each work for more than one area. The drawing colours IC5 as decode (its gate C makes the character
clock, its gate D the blanking) and IC6 as clocks (its gates E and F are decode).

The table lists the parts actually fitted to the card. They differ from the original 2005 schematic in three places:

| Place | 2005 schematic | On the card | More |
|---|---|---|---|
| IC4 | 74S85 | 74LS85 | the same comparator, in the slower, lower-power family |
| IC8 | 74HC160 | 74LS163 | the 74LS163 is the part that works; section 7 says why |
| IC9 | 74LS175 | 74AS175 | the faster version of the same chip; why it was fitted is not recorded |

**Not fitted:** none of the fifteen capacitors (fourteen 0.1 µF bypass capacitors, one beside each chip to steady its
supply, and C8, 10 µF, across the supply where it enters the card), and neither the power LED, LED1, nor its
resistor R1. Every chip is in a socket.

**Not used:** IC6 gate D; five of IC7's six flip-flops (only bit 6 of the code needs one); IC13 gates C and D;
IC14 gates D, E and F; and four of the 6845's outputs (MA12, MA13, RA3, RA4).

## 3. The bus side: answering in block 7

![The decode: IC2 latches the high byte and passes A8-A10 on to the RAM; IC4 compares A15-A12 with SV1's 0111, enabled by NOT -VMA; IC6E inverts A11; IC5A and IC5B split block 7 into the 6845's -CS and the video RAM's -CE](images/video-decode.svg)

**Catching the high byte.** IC2 is a 74LS373, a **transparent latch**: while TPA is high its outputs copy A0-A7, and
when TPA falls they hold. So from the moment TPA falls until the bus cycle ends, the card has the high byte, A8-A15,
to work with. A8-A10 go on to the video RAM, A11 to the RAM-or-6845 choice, A12-A15 to the block decode.

**Which 4K block.** IC4, a 74LS85, is a **4-bit comparator**: it compares two 4-bit numbers and says whether they are
equal. One number is A15-A12, the top hexadecimal digit of the address. The other comes from SV1, a jumper block of
four pairs of pins, one pair for each bit. A resistor in RN1 pulls each bit up to 1; a jumper (a small cap that joins
two pins) pushed onto a pair connects that bit to ground and makes it 0. In the machine one jumper is fitted, on pins
1-2, which makes the top bit 0: the jumpers read 0111, which is 7. So the card answers in block 7, 7000-7FFF.

The comparator also has a "cascade" input (A=B in), meant for joining several comparators into a wider one. The
chip's "equal" output can be true only if that input is true too. The card feeds it `-VMA`, turned upside down by
IC6 gate F, so the card answers only when the address is in block 7 **and** the CPU card says the address is for the
bus. That matters just after a reset: until the first jump to the ROM's own addresses at F000, the CPU card's boot
ROM answers at every address, block 7 included, and holds `-VMA` high. Without the check the video RAM would answer
at the same time and the two would fight over the data lines.

**RAM or 6845.** Address bit A11 divides the block into two halves of 2K each. IC6 gate E turns A11 upside down to
make NOT A11.

| Addresses | A11 | Selected by | Device |
|---|---|---|---|
| 7000-77FF | 0 | IC5 gate B: NAND of "block 7" and NOT A11 | the video RAM's bus port |
| 7800-7FFF | 1 | IC5 gate A: NAND of "block 7" and A11 | the 6845 |

A NAND's output is low only when both its inputs are high, so each makes an active-low chip select.

**How the bus sees the video RAM.** The RAM's bus port takes A0-A7 straight from the bus and A8-A10 from the latch
IC2. Its own A11 is tied low, so the bus reaches the first 2K of the 4K chip. Its output enable (the pin that lets the
chip put data on the wires) is `-MRD`, and its read/write input is `-MRW`. Its data pins go straight to D0-D7.

**How the bus sees the 6845.** The 6845 shows the 1802 only two addresses. At **7800** a program writes the number of
the internal register it wants (this is the 6845's "address register": it holds a register number, not a memory
address); at **7801** it then writes that register's value. To put 64 in register 1, the number of characters on a
row, a program writes 01 to 7800, then 40 to 7801. The chip's RS (register select) pin, wired to A0, tells the two
addresses apart; since no other address bit reaches it, the pair repeats every two bytes up to 7FFF.

TPB drives the 6845's E pin, which times each transfer. `-MRW` drives its R/W pin, so whenever `-MRW` is high the
6845 takes the cycle to be a read and puts data on D0-D7. (Only its cursor and light-pen registers, R14-R17, can be
read; the rest can only be written.) The bus `-RESET` drives its reset pin, which is active low.

## 4. The bus pins the card uses

| Group | Pins | Signal | On the card |
|---|---|---|---|
| **Address** | 15-22 | A0-A7 | the latch IC2; the RAM's A0-A7; A0 is also the 6845's RS |
| **Data** | 2-9 | D0-D7 | the RAM's bus port and the 6845's data pins |
| **Control** | 11 | TPA | the latch's enable |
| | 12 | TPB | the 6845's E |
| | 13 | `-MRD` | the RAM's bus-port output enable |
| | 14 | `-MRW` | the RAM's bus-port read/write; the 6845's R/W |
| | 26 | `-VMA` | turned upside down, the comparator's A=B input |
| | 27 | `-RESET` | the 6845's reset |
| **Power** | 1, 30 | +5 V, ground | |

Not connected on this card: Q (pin 10, the 1802's one output bit), `-INT` (23, the interrupt request), N0-N2 (29, 28,
24, which name the port in an input or output instruction) and `-EF` (25, a flag line the processor can test). Every
line of the bus is described in [The System-5 bus](bus.md).

## 5. The video RAM: two doors to the same memory

The IDT7134 is a **dual-port RAM**: one memory array with two complete sets of address, data and control pins,
called ports. Each port works independently, as if it were the chip's only one. The chip maker calls them the left
and the right port. On this card the right port belongs to the bus: this page calls it the **bus port**. The left
port belongs to the card's picture circuit: the **display port**. On the display port the 6845 supplies the address,
the data goes to the character pipeline (section 8), and nothing is ever written.

![The IDT7134 as one box: the display port on the left, reading only, and the bus port on the right; inside, the chip's 4K, the first 1K the 64 by 16 screen](images/video-dual-port.svg)

Because both ports can reach the memory at the same moment, the 1802 never has to wait for the picture circuit, and
the screen does not flicker when the 1802 writes. Earlier video cards that shared one memory between the processor
and the picture had to choose: make the processor wait, or let the screen show "snow" when the two collided. Nothing
inside this chip stops the two ports from using the same byte at the same instant, though. If the display port reads
a byte at the very moment the 1802 writes it, it may get a garbled code: at worst, one wrong character for one
frame, a sixtieth of a second.

**What is stored where.** The screen is 64 × 16 = 1024 characters, the first 1K of the RAM: from the bus, 7000-73FF.
The other half of the 2K that the bus can reach, 7400-77FF, is ordinary RAM that never appears on the screen; HBIOS
keeps its copy of the cursor position in its last two bytes, 77FE-77FF. The display port could address the whole 4K,
but the 6845's settings never take it past the first 1K, so the chip's upper 2K are reached by neither side.

## 6. How a text screen is drawn

A monitor of this kind draws its picture with one moving spot. The spot sweeps across the screen from left to right,
drawing one **scan line**, then flies back and draws the next line a little lower. When it reaches the bottom it
flies back to the top and starts the next **frame**. Here there are 263 scan lines to a frame and 60 frames a second.

The card's job is to make the spot bright or dark at the right instant, and to tell the monitor when to start a new
line and a new frame. Those two signals are **horizontal sync** and **vertical sync**.

Text is built from **cells**. A cell is 6 dots wide and 9 scan lines tall: the character's shape takes five dots of
the width and eight of the lines (the first of them always blank), and the rest is the gap before the next
character and the next row. So one row of text is nine scan lines, and the 16 rows take 144 of the 263 lines. The
other lines are dark, above and below the text; vertical sync comes during them.

Along each scan line the card puts out 95 cell widths, called **character times**: 64 for the text, then a dark
margin, the horizontal sync, and another dark margin. One character time is six dots.

So the card needs two clocks: one for each dot (9 MHz), and one for each character (1.5 MHz).

## 7. The clocks

**The dot clock.** Q1, a 9 MHz crystal, with three inverters of IC6 (gates A and B, each with a 1 kΩ resistor, R2 or
R3, from its output back to its input, and gate C as a buffer) makes an oscillator. Each tick is one dot.

**The character clock.** A cell is 6 dots wide, so the card needs a clock at one sixth of the dot clock. IC8, a
74LS163 4-bit counter, counts dots: 0, 1, 2, 3, 4, 5. A NAND gate (IC5 gate C) watches two of the counter's outputs,
the ones worth 1 and 4, and goes low at the count of 5. That low output is the **character clock**: a short low
pulse, one dot time in six. It also goes to the counter's clear input. (R4 holds the counter's other control inputs,
and the clear inputs of the flip-flops, high.)

The 74LS163's clear input is **synchronous**: a low on it has no immediate effect, and the counter clears at the next
tick of the dot clock. So the count reaches 5, stays there for one whole dot time, and the next tick takes it to 0: a
cycle of six. The 74HC160 shown in the 2005 schematic clears **asynchronously**, at the instant its clear input goes
low, so it would never stay at 5 and would divide by five. The card has the right part.

**The 6845's clock** is a different output of the counter, the one worth 4, which is high during counts 4 and 5. It
too gives one pulse per character, 1.5 MHz. It is the clock by which the 6845 draws the picture; TPB, from the bus,
times only its transfers with the processor.

## 8. From a character code to dots on the screen

This is the heart of the card: a pipeline (a row of stages, each handing its result to the next) that does the same
steps for every character position, 1.5 million times a second.

![The pipeline as coloured stages, 6845 to video RAM to flip-flops to font ROM to shift register to the XOR and NAND; under it the letter A's eight ROM bytes as a grid of dots, and line 3 going out one dot per dot clock](images/video-pipeline.svg)

Two words are kept apart here. A **row** is a row of text, one of the 16. A **line** is a scan line; "line 3 of the
character" is the fourth of the nine scan lines of its row, counting from 0.

1. **The 6845 names a position.** For each character position it puts out a **refresh address** (MA0-MA11): which
   byte of the RAM holds the character there. It also puts out the character's line number (RA0-RA2; the 6845 calls
   it the "row address"): which of the character's scan lines is being drawn at this moment, counting from 0 at the
   top.
2. **The RAM gives the character code.** The refresh address goes to the RAM's display port, and the code comes out
   on its data pins.
3. **Flip-flops hold the code.** When the character clock ends its low pulse, IC10 and IC7 (two 74LS174s, six
   flip-flops each) capture bits 0 to 6 of the code. Holding it lets the RAM move on to the next position while the
   rest of the pipeline works on this one. Bit 7 takes another path (section 9).
4. **The font ROM gives one line of dots.** IC12 is a 2732 EPROM holding the font. It has eight bytes for each
   character, one per line, one after another, so the byte wanted is at (code × 8) + line number: the seven code bits
   on its address pins A3-A9, the line number on A0-A2. The byte that comes out holds that line's dots: bit 7 is the
   leftmost dot, then bits 6, 5, 4 and 3. Bits 2-0 are not used.
5. **The shift register sends the dots out one at a time.** While the character clock is low, IC11 (a 74LS166)
   loads the five dots, with zeros on its last three inputs, which are wired to ground. At each dot clock it shifts
   one out, leftmost first. Six dots are shifted out before the next load: the character's five, then one dark dot
   that makes the gap before the next character.

**Example: an "A".** Its code is 41 (hexadecimal, as are the addresses here). The ROM bytes for it are at 41 × 8 = 208
to 20F. Its top line is blank, the next is `..#..`, then `.#.#.`, `#...#`, `#...#`, `#####`, `#...#`, `#...#`.

**Nine scan lines for each row of text.** HBIOS sets the 6845 for nine scan lines per row, but the font has only eight
lines per character, and only three of the 6845's line-number outputs are connected to the ROM. On the ninth line
the number reads as 0 again, and line 0 of every character in the font is blank. So two blank lines separate each row
of text from the next: the ninth line of the upper row and the first line of the lower.

## 9. Reverse video, the cursor and the dark margins

- **Reverse video.** Bit 7 of the character code does not go to the flip-flops or the ROM. A character with bit 7 set
  is shown **reversed**: dark dots on a lit cell.
- **The cursor.** The 6845 has a CURSOR output, high while it is drawing the cell where the cursor is. HBIOS tells it
  where that is by writing the position into two of the 6845's registers, R14 and R15, as well as into its own copy
  at 77FE-77FF (the 6845's copy draws the cursor; HBIOS's copy is the one the program works from). IC13 gate A, an
  exclusive-OR, combines bit 7 with CURSOR: its output is 1 when exactly one of them is 1. That output means "reverse
  this cell". So the cursor reverses whatever is under it; a character that is already reversed appears normal while
  the cursor is on it. The 6845 also blinks the cursor by itself.
- **Lining up.** The dots of a character come out two character times after the 6845 named its position: one for the
  flip-flops, one for the shift register. Three other signals belong to that same position but arrive at once: bit 7
  (straight from the RAM), CURSOR, and DISPLAY ENABLE (the 6845's output that is high only inside the 64 × 16 text
  area). So "reverse this cell" and DISPLAY ENABLE would be two character times early. IC9, a 74AS175 with four
  flip-flops, delays each of them by two character times, through two flip-flops in a row clocked by the character
  clock.
- **Applying them.** IC13 gate B, another exclusive-OR, combines the delayed "reverse" signal with the stream of dots:
  where it is 1, every dot of the cell flips. Then a NAND (IC5 gate D) lets the dots through only while the delayed
  DISPLAY ENABLE is high, so the margins round the text stay dark. (Dark outside the text area is called
  **blanking**.)

## 10. Composite video out

![One scan line of 95 character times: dots between black and white for the first 64, a dark margin, sync at 0 V for 8 character times from 77, then dark again](images/video-scan-line.svg)

A composite video signal carries the picture and the timing on one wire, as three voltage levels: **sync** (the
lowest, which tells the monitor to start a new line or a new frame), **black**, and **white**. The card makes the
three levels with three outputs of IC14 and two resistors. IC14 is a 7416, whose outputs are "open collector": each
can pull its wire to ground or let go of it, nothing else. One output is the **video driver**, which carries the
dots; the other two are the **sync drivers**.

- **Sync:** a sync driver, one for the 6845's horizontal sync and one for its vertical sync, pulls the output
  straight to ground, 0 V.
- **Black:** the video driver pulls the output down through R5 (33 Ω). With the monitor connected, the output sits
  at about 0.4 V.
- **White:** the video driver lets go. Only R6 (270 Ω to +5 V) and the monitor's 75 Ω input to ground are left, and
  the output rises to about 1.1 V.

The 7416 also turns its input upside down: a lit dot makes the NAND's output low, and the video driver then lets go.

The RCA jack carries this signal. X1, a 9-pin D connector (a DE-9), carries the picture signal and the two sync
signals on separate pins, for a monitor that takes them separately.

**The display format.** At power-on HBIOS writes sixteen values into the 6845's registers. They are the values the
BYTE article gives for 16 rows of 64 characters with a 9 MHz crystal. The main ones:

| What | Setting | Result |
|---|---|---|
| characters per row, shown / in all | 64 / 95 | one scan line every 95 character times: 63.3 µs, a line rate of 15.8 kHz |
| rows of text, shown / in all | 16 / 29 | 29 rows of 9 scan lines make 261; a further setting (R5 = 2) adds 2 lines, for 263: a frame 60 times a second |
| scan lines per row | 9 | the character's 8 lines and one more (section 8) |
| cursor | lines 0-8, blinking | a block over the whole cell |

All sixteen are listed on the theory-of-operation page, linked below.

## 11. Status and known problems

- **The card works in the machine**, with the settings above. It has also been tested on its own, in October 2026,
  with the CPU card removed and a test card driving the bus: it responds in block 7 and nowhere else, every byte of
  the 2K of video RAM stores and returns data, and the 6845's cursor registers can be written and read back.
- **The `-RESET` line must be held high.** The 6845's reset comes straight from bus pin 27, and the backplane in the
  machine has no pull-up resistor on that line (a resistor that holds it high while nothing pulls it low). In the
  machine the CPU card holds the line high. If the CPU card is removed, something else has to: a 10 kΩ resistor to
  +5 V is enough. Otherwise the 6845 stays in reset and the screen stays blank.
- **One known fault: two chips drive the data lines at once, briefly.** At the end of each write to a 6845 register,
  `-MRW` rises while TPB is still high. For that moment the 6845 takes the cycle for a read and starts to put data
  on D0-D7, while the 1802 is still putting the byte it writes there: for about a quarter of a microsecond the two
  drive the same wires. The register still takes the right value and the screen works, and the card has run this
  way since 2005, but it is not good practice. The new version of the card removes the fault: on it the 6845's R/W pin
  is tied to ground, so the 6845 can only be written and can never drive the data lines.

## Where to read more

- [6845 video card: theory of operation](video-6845-card.md): every part, the full register table, building notes
  and the timing findings (this fault is T2 there).
- [6845 video card Rev B-Clean-Keyboard: an introduction](video-6845-kbd-card-intro.md): the new version of the
  card, with a PS/2 keyboard socket, on order.
- [The System-5 bus](bus.md) and [The system and how it works](system.md): the bus and the machine round the card.
- For the files: the comparison with the BYTE article, part by part, is `hardware/video-6845/BYTE-COMPARISON.md`; the
  schematic and board are in `hardware/video-6845/kicad/rev-b/`, and the schematic is also in the schematics book,
  `docs/manual/pdf/system5-schematics.pdf`; the October 2026 test is written up in
  `hardware/video-6845/eagle/rev-b/bringup/README.md`; the timing review is
  [hardware/TIMING-REVIEW.md](../../hardware/TIMING-REVIEW.md).
