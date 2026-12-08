# IDE/CF card: an introduction, with pictures

The IDE/CF card is System-5's disk interface. It connects an IDE drive to the 1802 through two I/O ports, eight
bits at a time. In System-5 the "drive" is a 16 MB CompactFlash card in a small CompactFlash-to-IDE adapter, and it
holds the operating system, Mike Riley's Elf/OS, with its programs and files. The card in the machine is **Rev A**,
made in February 2005. Its circuit is Mike Riley's 8-bit IDE design, with jumpers added so that its two port numbers
can be changed.

This page explains the card with pictures, for two kinds of reader: an electronics builder who reads schematics and
knows 74-series logic, and a hobbyist who knows what a port, a register, a gate and a latch are. Neither needs to have
seen System-5 before. A fuller description and the schematic are linked at the end.

![The IDE/CF card Rev A in 2005, with a 16 MB CompactFlash card in its adapter](../../hardware/ide-cf/eagle/rev-a/photos/2005-03-front-1.jpg)

*Rev A in March 2005, with its CompactFlash adapter fitted. In the photo the bus connector runs along the right edge;
in the machine the card stands with that edge at the bottom. The adapter is screwed to the empty half of the board
(left in the photo). The grey ribbon joins the card's 40-pin IDE header to the adapter; the red and black wires carry
+5 V to the adapter.*

## Reading this page

- **Active low.** A signal whose name starts with a minus sign (`-MRD`) is active when its wire is at 0 V. The IDE
  standard writes the same thing with a bar or a trailing minus (DIOR-); this page writes a minus sign in front.
- **Numbers.** Register numbers, commands and data bytes are hexadecimal: 20 means hex 20, which is 32 in decimal.
  Pin numbers are decimal.
- **A bus cycle** is one memory or I/O access by the 1802: eight clocks, about 4.5 µs at 1.76 MHz.
- **A strobe** is a short pulse that tells a chip "act now": take the byte, or put yours on the lines.
- **Part names** are the ones printed on the board. Most chips are IC1, IC2 and so on; the bus connector, drawn from a
  different library, is U$1. Both kinds are just labels.
- **Colours.** Each area of the card has its own colour, listed in the table of section 2; the pictures of sections 4
  and 5 use the same colours for the same parts. Wires are coloured by what they carry: address blue, data green,
  control red.

## 1. Where the card sits in the machine

![The five cards of System-5 above the bus, the IDE/CF card outlined](images/ide-in-the-machine.svg)

*All five cards are wired to the same 30 lines, which are listed under the picture; the arrows show which groups of
lines each card uses. The IDE/CF card uses no address lines: the 1802 reaches it by port number, on N0-N2, and moves
its bytes on D0-D7.*

**The machine.** System-5 is Ken Rother's computer built round the RCA 1802, an 8-bit processor of the 1970s,
designed in 2004-05. Only one was built; this page calls it "the machine". It is built from plug-in cards: a
backplane, a board of sockets wired pin to pin, lies flat, and each card stands in one of its sockets. The cards in
the machine are:

| Card | What it does |
|---|---|
| CPU card | the CDP1802 processor, its clock and reset, and a 4K boot ROM at F000-FFFF |
| Memory card | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video card | the text screen, at 7000-7FFF |
| IO card | the keyboard, read through input port 1 |
| **IDE/CF card** (this page) | the disk, reached through ports 2 and 3 |

**The bus** is a single row of 30 pins, 0.1 inch apart, along one edge of each card. A pin of one card is joined to
the same pin of every other card, so all cards see the same 30 wires. On this page, pin numbers are the card's
bus-connector pin numbers, as listed in [The System-5 bus](bus.md): pin 1 is +5 V and pin 30 is ground.

**Memory and I/O.** The 1802 reaches memory by address, and I/O devices by **port number**, 1 to 7. This card never
looks at the address lines; it answers two ports, 2 and 3.

**How the 1802 does I/O.** The 1802 has two I/O instructions, and both move a byte between a port and memory in one
bus cycle. The memory address is the one in the 1802 register that the program has chosen for the purpose (register
X); `INP` and `OUT` use it, so a loop of 512 `INP`s with that register counting up fills a 512-byte buffer.

- **`OUT n`** (n = 1-7) sends a byte **from memory to port n**. In its bus cycle the 1802 puts n on its three **N
  lines** (N0-N2) and reads memory: the memory card puts the byte on the data lines, and the port picks it up from
  there. The 1802 itself never holds the byte.
- **`INP n`** takes a byte **from port n into memory** (and into the 1802's accumulator, the D register, too). The
  1802 puts n on the N lines and writes memory: the port puts its byte on the data lines, and the memory card stores
  it.

So a card with ports watches two things: the N lines (which port) and `-MRD` (which way). In an `OUT`, `-MRD` is low,
because memory is being read; in an `INP`, `-MRD` stays high. When no I/O instruction is running, the N lines are 0.

**The signals this card uses from the bus:**

- **N0-N2**: the port number, 0 when no I/O is going on.
- **`-MRD`** ("memory read"): low in an `OUT`, high in an `INP`.
- **TPA** and **TPB**: two timing pulses in every bus cycle, TPA near the start and TPB near the end. The card uses
  them to time its strobes.
- **`-RESET`**: low at power-on; it resets the drive.
- **D0-D7**: the eight data lines.

## 2. The card at a glance

![The IDE/CF card Rev A with each area tinted in its colour, with a colour key underneath](images/ide-rev-a-areas.png)

*The board drawn as it stands in the machine, bus connector down. Each area is tinted in the colour of the table
below.*

| Area | Parts | What it does |
|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Port decode** (orange) | IC4 (74LS138 decoder), SV1 and SV2 (port jumpers) | turns the 3-bit port number on N0-N2 into a separate line for each port; the jumpers pick which two ports belong to the card |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Direction and timing** (lime) | IC1 (74LS04 inverters), IC2 and IC3 (74LS00 NAND gates), IC5 (74LS32 OR gates) | tells an `INP` from an `OUT` and times the strobes within the bus cycle |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **Strobes** (pink) | IC6 (74LS32 OR gates), R13 and R14 (330 Ω) | combine port and direction into the latch enable and the drive's read and write strobes |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **Register-select latch** (violet) | IC7 (74LS75 latch) | remembers which drive register the next port 3 access will reach |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **IDE connector** (teal) | JP1 (2 × 20 header) | the 40-pin IDE cable to the drive |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Bus and power** (grey) | U$1 (the bus connector), JP2 (2-pin header), LED1 with R1, C1-C8 | the 30 bus pins; +5 V out to the adapter; the PWR LED; the bypass capacitors |

The chip types given are those fitted in the 2005 photo (IC2's marking cannot be read there; the table gives the
schematic's type). One of IC1's six inverters makes the latch enable, for the strobes; IC1 is counted with direction
and timing, where four of the others work (the sixth is unused).

## 3. An IDE drive in one paragraph

An IDE drive (and a CompactFlash card, which speaks the same language) is controlled entirely through a small set of
**registers**, one byte each, inside the drive. Three address wires (DA0-DA2) and two chip-select wires (`-CS0`,
`-CS1`) choose a register; a pulse on `-DIOW` writes the byte on the data wires into it, and a pulse on `-DIOR` reads
it out. To read a sector (512 bytes), the computer writes the sector number into four registers and the command "read
sectors" into the command register, waits until the status register says the drive has data ready ("data request"),
and then reads the **data register** 512 times. Writing a sector is the same, with "write sectors" and 512 writes.
(Section 7 gives the full order, with the sector count and the drive byte.) An IDE drive's data path is 16 bits wide;
this card uses only the low 8 bits, and HBIOS switches the drive to 8-bit mode at start-up (section 7).

| Register number | Read | Write |
|---|---|---|
| 0 | data | data |
| 1 | error | features |
| 2 | sector count | sector count |
| 3, 4, 5 | the sector number, bits 0-7, 8-15, 16-23 | the same |
| 6 | drive and head (and sector number bits 24-27) | the same |
| 7 | status | command |
| E | alternate status | device control |

(Registers 0-7 form the "command block", selected by `-CS0`; register E is in the "control block", selected by
`-CS1`. These are the registers HBIOS uses.)

## 4. Two ports for many registers

The drive has a dozen registers and the card has two ports. So the card uses them like this:

- **Port 2 picks a register.** An `OUT 2` sends a register number; the card stores it in its latch, IC7, and from then
  on the latch drives the drive's register-address wires.
- **Port 3 is whichever register port 2 has picked.** `OUT 3` writes a byte into it; `INP 3` reads it.

![Port 2 points IC7 at one of the drive's registers; port 3 reads or writes that register; below, the byte 07 written to port 2 bit by bit, with the IDE pin each bit reaches](images/ide-two-ports.svg)

*Port 2 is a pointer, port 3 the register it points to. The byte 07 names register 7: status when read, command when
written.*

**What the latch holds.** IC7 is a 74LS75, four **transparent latches**: while its enable is high its outputs copy
D0-D3, and when the enable goes low they hold the last value. The card enables it only during an `OUT 2`, so it keeps
the low four bits of the last byte written to port 2:

| Data bit | Goes to | IDE connector pin | Meaning |
|---|---|---|---|
| D0 | DA0 | 35 | register number, bit 0 |
| D1 | DA1 | 33 | register number, bit 1 |
| D2 | DA2 | 36 | register number, bit 2 |
| D3 = 0 | `-CS0` low | 37 | the command block (registers 0-7) |
| D3 = 1 | `-CS1` low | 38 | the control block (so a byte of 0E selects the device control register) |

Bit D3 drives both chip selects, `-CS0` from the latch's output and `-CS1` from its inverted output, so exactly one of
them is low at all times.

## 5. The strobes: when the card acts

![The card's logic as blocks: IC4 and the jumpers pick the port, the direction and window blocks say which way and when, and IC6 combines them into the latch enable, -DIOW and -DIOR](images/ide-logic.svg)

*The logic in blocks, with the gates of each block named. The waveforms further down show the same signals in time.*

**Which port.** IC4, a 74LS138 decoder, has eight outputs, each of which goes low only when N0-N2 hold its number.
Output 0 ("no I/O") goes to the direction logic; outputs 1-7 go to the two jumper blocks. SV1 picks which output
becomes the card's register-select port, SV2 which becomes its data port. In the machine SV1 is on port 2 and SV2 on
port 3 (confirmed on the card in 2026, section 10).

**Which way.** The direction block combines "an I/O instruction is running" (output 0 high) with `-MRD`: one output
is active for an `OUT` (`-MRD` low), the other for an `INP` (`-MRD` high).

**When.** The 1802 puts the port number on the N lines for the whole of the I/O instruction's bus cycle, but the data
are valid for only part of it. The card cuts out a window with TPA and TPB:

- Two NAND gates, each feeding its output back into the other, make a **set/reset latch**: TPA sets it and TPB clears
  it, so it is high from the start of TPA to the start of TPB.
- Two more combine that latch with TPA and TPB into a **window** that opens when TPA ends and closes when TPB ends.
- An `INP` uses the whole window: the card asks the drive for its byte as soon as TPA ends; the drive keeps it on the
  data lines until TPB ends, and the memory card stores it in that time.
- An `OUT` uses TPB only: by then the memory card has had most of the cycle to put its byte on the data lines.

![An OUT 3 and an INP 3 drawn as waveforms, one above the other: N0-N2, -MRD, -MRW, TPA, TPB, the card's window, -DIOW or -DIOR, and D0-D7 with who drives them](images/ide-strobes.svg)

*One bus cycle each, at 1.76 MHz, the clock rate the timing review assumes (the CPU card's crystal marking cannot be
read in the photos). In an `OUT 3` the drive is written only during TPB; in an `INP 3` it is read for the whole
window, from the end of TPA to the end of TPB.*

**The three strobes.** IC6 holds four OR gates (a 74LS32), three of them used. With active-low inputs, an OR gate's
output is low only when both inputs are low, that is, when "this port" **and** "this way, now" are both true.

| Strobe | Active when | Does |
|---|---|---|
| latch enable (IC7) | an `OUT` to the register-select port, during TPB: IC6 goes low, and an inverter of IC1 makes the enable high | makes IC7 follow D0-D3; IC7 keeps them when TPB ends |
| `-DIOW` (IDE pin 23) | an `OUT` to the data port, during TPB: low | the drive takes the byte when `-DIOW` rises, at the end of TPB |
| `-DIOR` (IDE pin 25) | an `INP` from the data port, from TPA's end to TPB's end: low | the drive puts the register's byte on D0-D7 |

R13 and R14 (330 Ω) pull `-DIOR` and `-DIOW` high when nothing drives them low.

## 6. The data path

There is no buffer: D0-D7 run from the bus connector straight to the IDE connector's DD0-DD7 (pins 17, 15, 13, 11, 9,
7, 5 and 3). The drive puts data on them only while `-DIOR` is low. DD8-DD15, the drive's upper data byte, are not
connected. The drive's reset input (pin 1) is the bus `-RESET`. JP2 brings +5 V and ground out for the adapter's
power plug.

## 7. Reading a sector, step by step

This is what HBIOS, the boot ROM on the CPU card, does to read one 512-byte sector, in its routine `rdide`. The table
follows HBIOS v1.0.6, the version in the machine since 2026-11-15. Each register is reached the same way: `OUT 2` with
the register number, then `OUT 3` (write) or `INP 3` (read).

| Step | Byte sent by `OUT 2`, then the port 3 access | What happens on the card and in the drive |
|---|---|---|
| 1. wait until the drive is ready | 07, then `INP 3` again and again | the status register, until "busy" (80, bit 7) is clear and "ready" (40, bit 6) is set |
| 2. the drive | 06, then `OUT 3` with E0 combined with sector bits 24-27 | E0 means "the first drive, addressed by sector number": its bit 6 is the LBA bit. Its low four bits carry bits 24-27 of the sector number |
| 3. one sector | 02, then `OUT 3` 01 | the sector count |
| 4. the sector number | 03, 04, 05, then `OUT 3` each time | bits 0-7, 8-15 and 16-23 of the sector number |
| 5. the drive again | 06, then `OUT 3` the same byte | the routine sends the drive byte twice, before and after the sector number |
| 6. the command | 07, then `OUT 3` 20 | 20 is "read sectors" |
| 7. wait for the data | (still 07) `INP 3` again and again | the status register again, until "data request" (08, bit 3) is set |
| 8. the data | 00, then `INP 3` 512 times | each `INP 3` pulses `-DIOR`; the drive gives the next byte and the memory card stores it |

On the card, each `OUT 2` makes one latch-enable pulse, each `OUT 3` one `-DIOW` pulse, and each `INP 3` one `-DIOR`
pulse.

**At start-up** HBIOS resets the drive through its device control register (`OUT 2` 0E, then `OUT 3` 04 to start a
software reset and `OUT 3` 00 to end it) and puts it in **8-bit mode**: it writes 01 to the features register
(register 1), then the SET FEATURES command, EF. A CompactFlash card supports 8-bit mode; most hard drives do not, so
in practice the card works only with CompactFlash cards, which is how it is used.

**The LBA bit.** In HBIOS v1.0.6 the drive byte always has the LBA bit set, whatever the program asking for the
sector passes. Elf/OS v5 relies on that. Earlier versions sent the caller's byte as it was, and with the bit clear the
drive read the sector number as a cylinder/head/sector address.

## 8. How the machine uses the card

- **Booting.** When the machine is told to boot (the monitor's `B` command, or a jump to FF00), HBIOS resets the
  drive and sets 8-bit mode as above, reads sector 0 into memory at 0100 and starts it there. That sector is Elf/OS's
  boot loader, which loads the rest of Elf/OS.
- **Running.** Elf/OS reads and writes sectors through HBIOS's read and write routines, as in section 7.
- **No interrupt.** The card has no interrupt or flag line: the 1802 learns that the drive is ready, or has data, by
  reading the status register again and again.

## 9. The bus pins the card uses

| Group | Pins | Signal | On the card |
|---|---|---|---|
| **I/O** | 29, 28, 24 | N0, N1, N2 | the port decoder IC4 |
| **Control** | 13 | `-MRD` | the direction logic |
| | 11, 12 | TPA, TPB | the timing window |
| | 27 | `-RESET` | the drive's reset (IDE pin 1) |
| **Data** | 2-9 | D0-D7 | straight to the drive's DD0-DD7; D0-D3 also to the latch |
| **Power** | 1, 30 | +5 V, ground | the card, the LED and JP2 for the adapter |

Not connected on this card: A0-A7 (15-22), `-MRW` (14), `-VMA` (26), Q (10), `-INT` (23) and `-EF` (25). The card
needs no `-MRW`: in an `INP` the memory card does the writing.

Every line of the bus is described in [The System-5 bus](bus.md).

## 10. What is known about the card in the machine

- **The jumpers and the data path** were checked on 2026-10-30 using the bus driver card, a test card that drives the
  bus in place of the CPU, with the CPU card removed: register select on port 2, data on port 3; the latch, the data
  lines, HBIOS's start-up commands and the drive's IDENTIFY command (which returns its name and size) all work.
- **The CompactFlash card** is a 16 MB card (31,360 sectors). Since 2026-11-15 it has held Elf/OS 5.1.1, and the
  machine boots from it.
- **One tight timing path.** In an `INP 3` the drive lets go of the data lines when TPB ends, and the memory card
  finishes its write a little before that. The waveforms in section 5 draw the two half a clock apart; once the delays
  of the gates and of the memory card's buffer are counted, 49 ns are left at 1.76 MHz, which would run out at about
  2.2 MHz. This is item T6 of the timing review.
- **No other card uses ports 2 and 3**, and nothing in HBIOS but its disk routines reaches them. Mike Riley's BIOS,
  written for his ELF2000, also has code that looks for a serial port and a clock on ports 2 and 3; that code is left
  out of System-5's build, so it never reaches the drive.

## Where to read more

- [IDE/CF card: theory of operation](ide-cf-card.md): every part, the full register and status list, the jumpers and
  the known issues.
- The schematic: `hardware/ide-cf/kicad/rev-a/`, and in the schematics book, `docs/manual/pdf/system5-schematics.pdf`.
- `hardware/ide-cf/eagle/rev-a/bringup/README.md`: the 2026-10-30 bring-up from the bus driver card.
- HBIOS's disk routines, in Mike Riley's source, `firmware/hbios/v1.0.4/orig_bios/bios.asm` (`resetide`, `rdide`,
  `wrtide`, `bootide`), and HBIOS v1.0.6's change to them, `firmware/hbios/v1.0.6/README.md`. HBIOS is that BIOS with
  Ken's System-5 code added (`firmware/hbios/NOTICE.md`); this page calls it HBIOS throughout. The code for the
  ELF2000's serial port and clock is under `#ifdef ELF2K` there, which System-5's build leaves undefined.
- The timing path: item T6 of `hardware/TIMING-REVIEW.md`.
- The 2005 drawing has a 74S32 (a faster version of the 74LS32) at IC5; the photo shows a 74LS32 there, as at IC6.
- [The System-5 bus](bus.md) and [The system and how it works](system.md): the bus and the machine around the card.
