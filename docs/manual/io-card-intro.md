# IO card (1861 video and keyboard): an introduction, with pictures

The IO card is System-5's keyboard interface. A PS/2 keyboard plugs into it; the card turns each key press into a
character code and holds it at input port 1 until the processor reads it. What is typed appears on the screen through
another card, the 6845 video card. The card in the machine is **Rev A**, made in January 2005. It also carries a
second, separate circuit, for an RCA CDP1861 graphics chip (the "Pixie" of the early 1802 computers). Every part of
that circuit is fitted except the 1861 itself, whose socket is empty; this page calls it the **1861 half**, and it has
never been tried. The page is mostly about the keyboard.

The page assumes you know what a latch, a gate and a microcontroller are; you need not read schematics or have seen
System-5 before. A fuller description, the schematic and the card that is to replace this one are linked at the end.

![The IO card Rev A, built, with the bus connector at the top](../../hardware/io-1861-keyboard/eagle/rev-a/photos/2026-10-07-front-1.jpg)

*Rev A as built, photographed in October 2026. In the photo the bus connector is at the top; in the machine the card
stands the other way up, on its connector. The PS/2 socket is at the left, the empty 1861 socket in the middle, the
grey ribbon to the CPU card at the right, and the five LEDs along the bottom edge.*

## Reading this page

- **Active low.** A signal whose name starts with a minus sign (`-EF`) is doing its job when its wire is low, near
  0 V.
- **Hexadecimal.** Byte values and addresses are hexadecimal: 31 is hex 31 (49 in decimal), the ASCII code of the
  character "1".
- **Part names.** The names are the ones printed on the board. Most chips are IC1, IC2 and so on; a few parts drawn
  from a different library got names such as U$1 and U$5. Both kinds are just labels.
- **Colours.** Each area of the card has its own colour, listed in the table in section 2. Wires are coloured by what
  they carry: address blue, data green, control red.
- **A strobe** is a short pulse that tells a chip "take the data now".

## 1. Where the card sits in the machine

![The five cards of System-5 above the bus, the IO card outlined](images/io-in-the-machine.svg)

*The five cards share the same 30 lines, listed under the picture; the arrows show which lines each card uses. The IO
card uses no address lines: the processor picks it by a port number and tests its flag (both explained below).*

**The machine.** System-5 is Ken Rother's computer built round the RCA 1802, an 8-bit processor of the 1970s,
designed in 2004-05. Only one was built; this page calls it "the machine". It is built from plug-in cards: a
backplane, a board of sockets wired pin to pin, lies flat, and each card stands in one of its sockets. The cards in
the machine are:

| Card | What it does |
|---|---|
| CPU card | the 1802 processor, its clock and reset, and a 4K boot ROM at F000-FFFF |
| Memory card | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video card | the text screen, at 7000-7FFF |
| **IO card** (this page) | the keyboard, on input port 1 and the bus flag line `-EF` |
| IDE/CF card | the disk, through ports 2 and 3 |

**HBIOS** is the program in the CPU card's boot ROM: the routines other programs call to read the keyboard, write to
the screen and use the disk, and a small monitor. It is the program that reads this card.

**The bus** is 30 wires. Each card meets them through a row of 30 pins, 0.1 inch apart, along one edge. Pin numbers on
this page are those of the card's bus connector, as [The System-5 bus](bus.md) lists them: pin 1 is +5 V and pin 30
is ground.

**Ports.** The 1802 reaches memory by address, and input and output devices by **port number**. Its instruction
**`INP n`** reads a byte from port n:

- While it runs, the 1802 puts n on three wires, the **N lines** (N0-N2). Three wires give the values 0 to 7, but 0
  means "no input or output is happening", so the ports are 1 to 7.
- An 1802 input always does two things with the byte: it takes it into its D register (the accumulator), and it also
  writes it into memory, at the address held in one of its registers. So during an `INP` the processor is writing
  memory, and the bus line **`-MRD`** ("memory read") stays high. During the opposite instruction, `OUT n`, it reads
  memory to fetch the byte it sends, so `-MRD` is low. That is how a port can tell an input from an output.
- The selected port puts its byte on the data lines, D0-D7.

This card answers to port 1 and ignores the address lines (section 4 shows how).

**Flags.** The 1802 has four flag inputs, EF1 to EF4. A program can test any one with a single branch instruction.
The bus has one flag line, **`-EF`** (pin 25). This card pulls it low while a character is waiting, and on the CPU card
a jumper, JP1, connects `-EF` to the 1802's EF3. In the machine no other card uses `-EF`.

**The bus signals this card uses:** N0-N2 (the port number), `-MRD` (input or output), `-EF` (the card's flag),
`-RESET` (low at power-on; it resets the card's chips) and D0-D7 (the data). TPA and TPB (two timing pulses in every
bus cycle) and `-INT` (the interrupt request) also come onto the card, but only the 1861 half uses them.

## 2. The card at a glance

![The IO card Rev A with each part outlined in its area's colour, with a colour legend underneath](images/io-rev-a-areas.png)

*A drawing of the board, the way it stands in the machine (bus connector down). Each part is outlined in the colour
of its area, as in the table below; the picture in section 3 uses the same colours. The note under the colour legend
says how the drawing's chip types and the card's differ.*

| Area | Parts | What it does |
|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Keyboard decoder** (lime) | X1 (the PS/2 socket, a 6-pin mini-DIN), U$5 (PAK-VI), U$6 (the ceramic resonator that clocks it) | understands the keyboard's signals and sends each character as a serial byte |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Serial to parallel** (yellow) | IC1 (PIC16F84A microcontroller), Q1 (its 4 MHz crystal) with C1, C2 | receives that serial byte and presents it on eight wires |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **Input port** (teal) | U$1 (CDP1852 port chip), SV1 (flag jumper), LED2 with R3 | holds the byte for the 1802 and pulls the flag low |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Port decode** (orange) | IC12 (74ALS138 decoder), SV2 (KEYBOARD PORT jumper), IC11 (74LS04 inverters) | recognises port number 1 and enables the input port |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **1861 half** (brown; not used) | U$3 (the 1861's empty socket), IC13 (74LS32), IC14 and IC15 (74LS00), IC16 (74LS02), IC2 (74LS74), SV6 (VIDEO PORT jumper), R13-R15, the RCA jack, LED4 with R4 | would show graphics straight from memory; never tried |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **Ribbon** (pink) | SV3 (2 × 8 header, printed "Video/Keyboard") | to the CPU card: the 1861's clock, state codes, DMA request and flag, and the keyboard flag's other route |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Bus and power** (grey) | U$2 (the bus connector), C3-C14 (bypass capacitors), LED1 with R1 | the 30 bus pins; +5 V and ground for every chip |

The other LEDs sit with the areas they report on: LED3 (with R2) with the PIC, LED5 (with R5) with the PAK-VI.

The types above are the chips in the photo. The 2005 drawing differs in three places: it has a 74LS138 at IC12 (the
card has the 74ALS138, a faster, lower-power version), a 74S32 at IC13 (the card has a 74LS32) and a PIC16F84 at IC1
(the card has the PIC16F84A, its successor). The port chip is a CDP1852 made by Solid State Scientific, marked
SCP1852.

## 3. How a key press reaches the 1802

![The keyboard path as five coloured steps, and below it the key 1 followed through: its scan code, the serial byte 31 bit by bit, the PIC's strobe, the flag and the INP 1 that reads it](images/io-key-path.svg)

*The five steps, each in its area's colour, and below them the key 1 followed from step to step. The serial byte and
the PIC's strobe are drawn to scale; the pauses before the serial byte and before `INP 1` are not.*

1. **The keyboard sends a scan code.** A PS/2 keyboard talks in its own language: when a key goes down or up it sends
   a code for the key (not for the character), one bit at a time on its DATA wire, timed by pulses on its CLOCK wire.
   The key 1 sends 16. Both wires enter the card at the socket X1, which also gives the keyboard +5 V and ground.
2. **The PAK-VI turns scan codes into characters.** The PAK-VI, made by AWC Electronics, is a ready-made keyboard
   decoder chip. It reads the keyboard's codes and, for each character typed, sends the character's code from its TX
   pin as a serial byte: a start bit, eight data bits and a stop bit, at 9600 baud (9600 bits a second, 104 µs a bit).
   The key 1 gives 31. LED5 (PAK/DA) is driven by its "data available" output and is lit while that output is high.
3. **The PIC turns the serial byte into eight wires.** IC1 is a PIC16F84A microcontroller running a short program.
   It receives each serial byte on pin RA0, puts the eight bits on its pins RB0-RB7, then raises pin RA2 for one
   millisecond: that pulse is **the strobe**. At power-on it flashes LED3 (PIC) twice, to show it is running.
4. **The 1852 holds the byte and pulls the flag low.** U$1 is a CDP1852, an 8-bit latch made for the 1802 family.
   Its MODE pin is grounded, which makes it an input port. Its eight inputs are wired to the PIC's RB0-RB7, and its
   clock input to RA2. While the strobe is high the 1852 follows its inputs; when the strobe falls it keeps the byte
   and pulls its service request output, **`-SR`**, low. `-SR` low means "a character is waiting".
5. **The 1802 sees the flag and reads the byte.** The jumper SV1 is at the end printed BUS, as in the machine, so
   `-SR` drives the bus line `-EF`, and the CPU card's JP1 passes it to EF3. HBIOS's keyboard routine is two
   instructions:

   ```
   inchar: BN3 inchar    ; branch back to itself while EF3 says no character is waiting
           INP 1         ; read port 1: the byte goes to D, and to memory
   ```

   During the `INP 1` the 1852 is selected (section 4) and puts the byte on D0-D7, and `-SR` goes high again:
   reading the port clears the flag.

(With SV1's jumper at the other end, printed EFK, `-SR` would go to the CPU card over the ribbon instead of onto the
bus.)

**Why two chips between the keyboard and the port?** The PAK-VI delivers characters only as serial bytes; the 1852
accepts only eight wires in parallel. The PIC does nothing but translate between the two: its whole loop is "receive
a byte, put it on RB0-RB7, pulse RA2". No note survives of why the design used two chips rather than one.

**What the 1802 receives.** One byte for each character typed: the ASCII code for the ordinary keys, and codes 80 and
above for the function, arrow and editing keys. The keyboard's other codes (a key let go, Shift, Ctrl, Caps Lock) are
dealt with inside the PAK-VI; the card passes on only the bytes it sends. Exactly how the PAK-VI treats Shift, Ctrl
and Caps Lock (for instance whether a letter key alone gives a capital or a small letter) is in its maker's data
sheet, which the project's papers do not include.

**A key typed before the last was read** replaces it. The PIC and the 1852 keep only one byte: the next strobe copies
the new byte over the old one, and `-SR` stays low. So if a program is slow to read, earlier characters are lost.

## 4. Selecting the port

**Which port.** IC12, a 74ALS138 decoder, has eight outputs, one for each value of N0-N2. Each goes low only when the N
lines carry its number. Outputs 1 to 7 go to two jumper blocks, SV2 (printed KEYBOARD PORT) and SV6 (VIDEO PORT, for
the 1861 half); output 0 is not used. A jumper on SV2 picks one of the seven; in the machine it is on the pins at the
end printed 14, which are port 1. The 1852's first select input, CS1, is wanted high, so one inverter of IC11 turns
the decoder's low output into a high one.

**Which way.** The 1852's second select input, CS2, is wired to `-MRD`. In an `INP`, `-MRD` is high; in an `OUT` it is
low, so the 1852 does not drive the data lines. The 1852 puts its byte on D0-D7 only while CS1 and CS2 are both
high: port 1 **and** an `INP`. So `OUT 1` does nothing on this card.

## 5. The 1861 half, briefly

The CDP1861 makes a black-and-white picture, 64 dots across and up to 128 lines down, straight from memory. For each
line it asks the 1802 for eight bytes. The 1802 pauses its program and puts each byte from memory on the data lines
(this is DMA, direct memory access), and the 1861 sends the bits out as dots.

The chip needs four connections to the 1802 that the bus does not carry: the processor's clock, its two state-code
lines (which say what kind of cycle the 1802 is in), the 1861's DMA request and the 1861's flag. They come from the CPU
card over the ribbon on SV3.

A second port jumper, SV6 (VIDEO PORT), would give the 1861 a port number. Reading that port (`INP`) turns the display
on and writing it (`OUT`) turns it off; no data passes, the instruction itself is the command. IC2, a 74LS74
flip-flop, remembers which and drives LED4. The on and off pulses come from a small timing circuit, IC13 to IC16 with
four inverters of IC11: a latch of NAND gates, worked by TPA and TPB, limits each input or output to the right
moment of the bus cycle, and gates with `-MRD` split it into an "in" pulse and an "out" pulse. (The IDE/CF card
has the same circuit.)

**In the machine none of this is used.** The 1861's socket is empty, SV6 has no jumper, and the CPU card does not
connect the 1861's flag. The 1861 half has never been tried, so nobody knows whether it works. The ribbon is plugged
in in the photo, but with SV1's jumper at BUS nothing the keyboard needs travels on it.

## 6. The LEDs

Along the top edge of the card as it stands in the machine, from right to left (in the photo, which is upside down,
along the bottom from left to right):

| LED | Printed | Resistor | Shows |
|---|---|---|---|
| LED1 | PWR | R1 | +5 V is on |
| LED2 | KEYPRESS | R3 | meant to show `-SR`, a character waiting (see below) |
| LED3 | PIC | R2 | the PIC's RA1 pin: two flashes at power-on, then off |
| LED4 | Video | R4 | the 1861's display on or off (IC2); not used |
| LED5 | PAK/DA | R5 | the PAK-VI's "data available" output |

**LED2, as drawn,** has its anode on `-SR` and its resistor R3 to +5 V. Wired that way it can never be forward biased,
so it would never light. Whether the built card is wired as drawn has not been checked.

## 7. The bus pins the card uses

| Group | Pins | Signal | On the card |
|---|---|---|---|
| **I/O** | 29, 28, 24 | N0, N1, N2 | the port decoder IC12 (N2 sits apart from the other two on the connector) |
| **Control** | 13 | `-MRD` | the 1852's CS2; the 1861 half's in and out pulses |
| | 11, 12 | TPA, TPB | the 1861 half's timing circuit; the 1861 |
| **Flag** | 25 | `-EF` | the 1852's `-SR`, through SV1 at BUS |
| **Interrupt** | 23 | `-INT` | the 1861's interrupt output (the 1861 is not fitted) |
| **Reset** | 27 | `-RESET` (printed -RES) | the 1852, the PIC, the PAK-VI and the 1861 |
| **Data** | 2-9 | D0-D7 | the 1852's outputs; the 1861's inputs |
| **Power** | 1, 30 | +5 V, ground (printed VCC, GND) | the card and the keyboard |

Not connected on this card: A0-A7 (15-22), `-MRW` (14), `-VMA` (26) and Q (10). Every line of the bus is described in
[The System-5 bus](bus.md).

## 8. What has been tested

- **The keyboard works.** With all five cards fitted the machine starts and accepts typing (first checked in November
  2026), and it has been used with this keyboard ever since.
- **The 1852's first select, CS1, is wired to be active high.** That has not been checked against a CDP1852 data
  sheet, but the machine works with it: if the chip wanted the opposite, it would drive the data lines in every
  memory write and the machine could not run.
- **The 1861 half** has never been tried.

## Where to read more

- [IO card: theory of operation](io-card.md): every part, the 1861 half in more detail, and the headers.
- [IO panel card: an introduction](io-panel-intro.md): the new IO card of 2026, which will replace this one. It is
  made for the new backplane, whose bus has 36 pins (the 30 of this bus and six more); it is ordered, not yet built.
- [The System-5 bus](bus.md) and [The system and how it works](system.md): the bus and the machine round the card.
- For the files: the schematic and board are in `hardware/io-1861-keyboard/kicad/rev-a/`, and the schematic is also in
  the schematics book, `docs/manual/pdf/system5-schematics.pdf`; the PIC's program is
  `hardware/io-1861-keyboard/pic-ps2-firmware/keyboard.c`; the November 2026 test is written up in
  `hardware/cpu/eagle/rev-a/bringup/README.md`. A newer HBIOS (v1.0.7, burned but not yet in the machine) has a
  command, `@F1E0`, that shows the code of each key pressed.
