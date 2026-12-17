# Bus driver card: an introduction, with pictures

The bus driver is a test card. A small Arduino board on it, talked to from a laptop over USB, can read or drive every
one of System-5's 28 bus signals. With the CPU card taken out, it **plays the 1802**: it performs the processor's
memory and input/output operations itself, slowly, changing one wire at a time, so that a single card can be tested
alone. With the CPU card in, it **only watches**; it can also supply the CPU's clock one tick at a time and record
every bus cycle. The card in use is **Rev B (BUSDRV-B)**, made in October 2026, built and working since 2026-10-30. (Rev
A, ordered on 2026-10-09, was laid out for four copper layers, but the files sent to the maker described only
two, so those boards were unusable; Rev B is the same circuit laid out again on two layers.) A second version for the
new 36-pin bus, **Rev C**, was ordered on 2026-12-02 and first ran on 2026-12-16; section 10 says what it changes.

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a port, a latch, a gate and a microcontroller are. Neither needs to
have seen System-5 before. The full theory of operation is
[Bus driver card: theory of operation](bus-driver-card.md); the design files and programs are listed at the end.

![The bus driver card Rev B, built, with the bus connector at the bottom](../../hardware/bus-driver/kicad/rev-b/photos/2026-11-15-front-1.jpg)

*Rev B as built (photo 2026-11-15), shown upright, as it stands in the machine: the bus connector at the bottom. The
Arduino Nano is at the top left with its USB socket facing the top edge; the two long chips in the middle are the
MCP23017 I/O expanders, chips that give the Nano more pins (section 3); the six-pin spare header is to the right of
the resistors, and the power LED is in the top right corner.*

![The bus driver card Rev B drawn from its layout, each area tinted in its colour, with a colour key underneath](images/busdrv-b-areas.png)

*The same board drawn from its layout, standing the same way. Each area is tinted in the colour the table in section
2 gives it; the expander picture in section 3 and the stepping picture in section 7 use the same colours.*

## Reading this page

- **Numbers.** Addresses, data bytes and port numbers are hexadecimal (base 16), as 1802 programmers write them:
  `9034` is an address, `55` a byte. A decimal number is marked "decimal" where it appears (the card's commands take
  most numbers in decimal: section 6).
- **Pin numbers** are counted along each card's bus connector, from 1 to 30, as [The System-5 bus](bus.md) lists
  them: pin 1 is +5 V and pin 30 is ground.
- **Two sets of names that look alike.** The bus has address lines A0-A7 and data lines D0-D7. The Arduino Nano's own
  pins are also named A0-A7 and D0-D13. On this page, plain "A4" is a bus line; a Nano pin is always written "the
  Nano's pin A4".

## 1. Where the card sits in the machine

![The machine's cards above the bus twice: above, with the CPU card in and the bus driver only reading; below, with the CPU card out and the bus driver driving the address and control lines; a laptop on a USB cable above the bus driver in both](images/busdrv-in-the-machine.svg)

*Above: the bus driver in the running machine; every arrow into it is a line it reads. Below: the CPU card is out and
the bus driver drives the address and control lines in its place.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer. Ken designed it in 2004-05; its backplane is a board of
2009, and new cards have been drawn for it since 2026. Only one was built, and this page calls it "the machine". It is
a card system: a backplane (a board of sockets, wired pin to pin) lies flat, and each card stands in one of its
sockets. The cards in the machine are:

| Card | What it does |
|---|---|
| CPU card | the CDP1802 processor, its clock and reset, and a 4K boot ROM at F000-FFFF |
| Memory card (MEM3-E) | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video card | the text screen, at 7000-7FFF |
| IO card | the keyboard, on input port 1 and the flag line `-EF` |
| IDE/CF card | the disk, through ports 2 and 3 |
| **Bus driver** (this page) | not part of the running machine: a test card, put in when a card is being tested |

**The bus** is a single row of 30 pins, 0.1 inch apart, along one edge of each card. A pin of one card is joined to
the same pin of every other card, so all cards see the same 30 wires: +5 V, ground and 28 signals. The bus driver is
wired to all 30 (checked against its board's wiring list):

| Pins | Signals | What they mean | How the bus driver uses them |
|---|---|---|---|
| 1, 30 | +5 V, ground | the supply | powers the expanders, the pull-ups and the LED; sensed by the Nano |
| 2-9 | D0-D7 | the data byte | read; driven only in a memory write or an `OUT` |
| 10 | Q | the 1802's one output bit, set and cleared by the program | read; driven as master |
| 11, 12 | TPA, TPB | the two timing pulses of every bus cycle (below) | read, and watched before taking the bus; driven as master |
| 13 | `-MRD` | memory read; in a port cycle it gives the direction (below) | read; driven as master |
| 14 | `-MRW` | memory write | read; driven as master |
| 15-22 | A0-A7 | the address, in two halves (section 5) | read; driven as master |
| 23 | `-INT` | a card asks the 1802 for an interrupt | open collector: read, pulled low or let go |
| 24, 28, 29 | N2, N1, N0 | the port number in a port cycle, 0 otherwise | read; driven as master |
| 25 | `-EF` | a flag a card raises for the program to test (the keyboard: "a key is waiting") | open collector: read, pulled low or let go |
| 26 | `-VMA` | "valid memory address": made on the CPU card; low when the address belongs to a card on the bus, high while the CPU card's own boot ROM answers | read; driven as master |
| 27 | `-RESET` | resets every card | open collector: read, pulled low or let go |

**Who drives the bus.** In the running machine the CPU card is the **bus master**: it is the only card that puts
addresses and timing signals on the bus. Every other card answers. The memory card, for example, waits to see its
address and then a read signal, and only then puts a byte on the data lines.

**Memory and ports.** The 1802 reaches memory with a 16-bit address. It reaches input/output cards differently: not
by an address but by a **port number**, 1 to 7, on the three lines N0-N2. `OUT n` sends a byte from memory to port n:
the 1802 reads the byte from memory (so `-MRD` is low) and the port card takes it off the data lines. `INP n` brings a
byte in: `-MRD` is high, so the port card puts its byte on the data lines, and the 1802 stores it in memory. So the IO
card and the IDE/CF card look only at N0-N2, `-MRD` and the timing pulses, never at the address.

**Why a card that can play the 1802.** A new card, or an old card that has stopped working, is hard to test in a
running machine: if the machine does not start, nothing tells you which card is at fault. Take the CPU card out, put
the bus driver in its place, and the bus driver becomes the master. From the laptop you can then say "read address
9034" or "send 55 to port 3", and watch one card answer, wire by wire. The bus driver was used this way to get the
memory, video and IDE/CF cards working in October 2026, and to check the CPU card (sections 7 and 8).

**Words used on this page.**

- **Master** and **monitor**: the bus driver's two modes. As **master** it drives the bus; as **monitor** it only
  reads it. At power-on it is always a monitor.
- **Bus cycle**: one memory or port access. The 1802 makes one every 8 clock periods; each has two timing pulses,
  **TPA** (early: "the high byte of the address is on the address lines now") and **TPB** (late: "the data is
  valid now").
- **Edge**: the moment a wire changes, low to high (a rising edge) or high to low (a falling edge).
- **Active low**: a signal whose name starts with a minus sign (`-MRD`, the memory read signal) does its job when its
  wire is low, near 0 V. "Asserted" means "doing its job", so an asserted `-MRD` is a low wire.
- **Open collector**: a line that cards may only pull low or let go; a resistor pulls it high when no card holds it.
  The bus has three: `-RESET`, `-INT` and `-EF`. In the running machine the CPU card's resistors pull `-RESET` and
  `-INT` high; with the CPU card out, nothing does (section 8). Two cards pulling the same open-collector line at once
  do no harm.
- **Static logic**: logic with no minimum speed. It holds its state between edges for as long as you like, so it can
  be driven as slowly as you please. The 1802 and the cards' bus logic are static.
- **I²C** (say "I squared C"): a two-wire serial connection between chips, one wire for data (SDA) and one for the
  clock (SCL); not the System-5 bus. Many chips can share the two wires; each has an address.
- **Banner**: the line the firmware prints when it starts. It names the firmware's version with a few short words
  (such as `io-2`).

## 2. The card at a glance

The card has very few parts. Everything clever is in the firmware.

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **The Nano** | teal | A1, an Arduino Nano (ATmega328P) | talks to the laptop over USB; drives the I²C wires to the expanders |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Expander U1** | yellow | U1, MCP23017 at I²C address 20 | data lines D0-D6, address lines A0-A6, two spare outputs |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Expander U2** | orange | U2, MCP23017 at I²C address 21 | D7, A7 and every control and timing line, two spare outputs |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **I²C and reset** | violet | R1, R2 (4.7k, the I²C pull-ups), R3 (10k, holds the expanders' reset pin high) | the wires between the Nano and the expanders |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **Power sense and LED** | pink | R4 10k, R5 100k (the bus power sense), R6 470, D1 (PWR) | tell the Nano whether the bus has power, and light the PWR LED when it does |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **Spare header** | brown | J2, six pins: SPARE1-4, +5 V, GND | four outputs for flying leads; SPARE1 steps the CPU's clock |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Bus connector** | grey | J1, 30 pins | the System-5 bus |
| **Bypass** | (not tinted) | C1, C2 0.1 µF beside the expanders, C3 10 µF | keep the supply steady |

There are no buffer chips and no series resistors between the expanders and the bus: an expander pin is wired
straight to its bus line. A buffer would make the bus lines stronger and protect the expanders from a fault on the
bus; leaving it out keeps the card to two chips and lets every pin both read and drive its line. It was a deliberate
choice, copied from the bus tester of Ken's other computer, YACC1. (Despite its name, the card is not a buffer: it
is called a "driver" because it drives the bus in the CPU's place.)

## 3. One expander pin for each bus line

![U1 and U2 as two rows of 16 squares, port A and port B, each square coloured by the kind of bus line it holds, with that line's pin on the bus connector under it](images/busdrv-expanders.svg)

*Each square is one expander pin, coloured by the kind of line it holds; the number under it is that line's pin on
the bus connector (or on J2, for the four spares).*

**What an MCP23017 is.** It is an "I/O expander": a 28-pin chip with 16 input/output pins, in two ports of eight (GPA
and GPB), each of which can be made an input or an output by writing a register over I²C. As an output a pin drives
its wire high or low; as an input it only reads it. The Nano has too few pins of its own for 28 bus lines, so it uses
two of these chips, and reaches each bus line by writing a register in one of them.

**The map.** Every bus signal has a pin of its own, which can read the line and pull it low; all but the three
open-collector lines can also be driven high. The picture above is the map; each pin is:

| Expander pin | U1 (I²C address 20) | U2 (I²C address 21) |
|---|---|---|
| GPA0 | D0 | D7 |
| GPA1 | D1 | A7 |
| GPA2 | D2 | TPA |
| GPA3 | D3 | TPB |
| GPA4 | D4 | `-MRD` |
| GPA5 | D5 | `-MRW` |
| GPA6 | D6 | `-VMA` |
| GPA7 | SPARE1 (J2 pin 1), output only | SPARE3 (J2 pin 3), output only |
| GPB0 | A0 | Q |
| GPB1 | A1 | `-RESET` |
| GPB2 | A2 | `-INT` |
| GPB3 | A3 | `-EF` |
| GPB4 | A4 | N0 |
| GPB5 | A5 | N1 |
| GPB6 | A6 | N2 |
| GPB7 | SPARE2 (J2 pin 2), output only | SPARE4 (J2 pin 4), output only |

**Why the spares are on pin 7 of each port.** On the MCP23017s made now, GPA7 and GPB7 can only be outputs
(Microchip's data sheet). A bus line has to be readable, so those four pins went to the spare header, and D7 and A7
went to U2.

**How the Nano reaches them.** Two of the Nano's pins (A4 and A5) carry the I²C wires, shared by both expanders; R1
and R2 pull the two wires up, as I²C needs. The two chips are told apart by their three address-select pins: U1's are
all grounded (address 20); on U2 the first of them is tied to +5 V (address 21). One more Nano pin (D4) drives both
expanders' reset pin.

## 4. Safe by design: a monitor first

A card that can drive every bus line can also fight every other card on it. Four rules keep that from happening (they
are listed in the comment at the top of the firmware).

**1. At power-on it only listens.** When an MCP23017 comes out of reset, all 16 of its pins are inputs. So the card
starts as a monitor, and drives nothing until it is told to take the bus.

**2. It refuses to take the bus while a CPU runs.** The command `MASTER:1#` (take the bus) first watches TPA and TPB
for 20 milliseconds. A running 1802 makes about 4,000 bus cycles in that time, so if either pulse changes, a CPU is
running and the command is refused with the message "pull the CPU card" (take it out). It is also refused when the
bus has no power. What it **cannot** see is a CPU card that is in its socket but stopped: an 1802 drives its address
lines even in reset. So the rule for the person at the keyboard is plain: **take the CPU card out before taking the
bus.**

**3. Open-collector lines are only pulled low or let go.** `-RESET`, `-INT` and `-EF` are never driven high. To
assert one, the firmware sets its pin to an output driving low; to let it go, it makes the pin an input again. So the
bus driver can pull `-RESET` in monitor mode too, with other cards in the bus, and no chip is harmed (though with the
CPU card in, the machine is reset, which is the point).

**4. USB never powers the bus.** The Nano runs from its USB cable. Its +5 V pin is **not** connected to the bus;
the expanders, the pull-ups and the LED all run from the bus's own +5 V. R4 and R5 form a voltage divider from the
bus +5 V to the Nano's analog input pin A0: about 4.5 V when the bus is on (the firmware takes anything over about
3.4 V as "on"). While the bus is off the firmware holds the expanders in reset and lets go of the I²C wires, so that
no current flows from the Nano's pins into an unpowered chip and powers it from the side.

| | Monitor | Master |
|---|---|---|
| How it gets there | power-on; `MASTER:0#`; `XRST:0#` (resets both expanders) | `MASTER:1#`, CPU card out, bus powered |
| Data lines D0-D7 | read | read, or driven during a memory write or an `OUT` |
| Address lines, TPA, TPB, `-MRD`, `-MRW`, `-VMA`, Q, N0-N2 | read | driven |
| `-RESET`, `-INT`, `-EF` | read; may be pulled low | read; may be pulled low |
| Spare outputs SPARE1-4 | can be set | can be set |

When it takes the bus, the firmware first writes each line's idle level into the output register (TPA and TPB low,
`-MRD`, `-MRW` and `-VMA` high: nothing asserted) and only then turns the pins into outputs. So no line briefly flips
to its active level during the change-over.

## 5. Playing the 1802, one step at a time

![A memory read drawn twice: above, the bus driver's, eleven steps of one or two I²C transfers each; below, the 1802's, eight clocks in about 4.5 microseconds; the same lines A0-A7, TPA, -VMA, -MRD, TPB and D0-D7 in both](images/busdrv-memory-read.svg)

*The same read twice. The bus driver changes one thing per step, in the order of the table below; the 1802 changes
several lines within one clock. On the CPU card, `-VMA` is made from the high byte captured at TPA.*

**Each step is one or two I²C transfers.** To change a bus line, the Nano writes one expander register over I²C, which
takes about 0.1 ms. A byte on A0-A7 or D0-D7 needs two, because seven of its bits are on U1 and the eighth on U2;
reading D0-D7 is two reads for the same reason. A whole memory read is eleven steps and 16 transfers, so a byte takes
roughly 1.6 ms (an estimate from the I²C speed; it has not been measured), against the 1802's 4.5 microseconds. That
does not matter: the cards' bus logic is static, and waits for each edge however slowly it comes.

**The address comes in two halves.** The 1802 has only eight address pins. It puts the high byte of a 16-bit address
on them first, while TPA is high, and the low byte after. Each card that needs the high byte latches it during TPA
(the memory card's latches, for example, follow A0-A7 while TPA is high and hold them after). The bus driver does the
same: high byte, TPA up, TPA down, low byte.

**Each card sees the order it needs.** The bus driver does not copy every edge of the 1802's order. It keeps the
order each card depends on: the high byte while TPA is high; the low byte, `-VMA` and `-MRD` or `-MRW` set before TPB
rises; the data read while TPB is high. It differs from the 1802 in two places. In a read it puts out the low byte and
`-VMA` before `-MRD`, where the 1802 drops `-MRD` first. In a write it holds `-MRW` low until after TPB falls, where the
1802 raises `-MRW` first, because the 6845 video card takes its byte as TPB falls. A simulation of the firmware's
steps against the cards' wiring lists checked this order (below).

**An `OUT` and an `INP`.** An `OUT` sends one byte to the port named on N0-N2; an `INP` reads one from it. Neither
has an address or `-VMA`: port cards look only at N0-N2, `-MRD` and the timing pulses. At the end of each, N0-N2 go
back to 0, which means "no port".

**The four cycles, step by step.** The table follows the firmware's own description of its cycles:

| Step | Memory read (`RDMEM`) | Memory write (`WRMEM`) | Output to a port (`OUT`) | Input from a port (`INP`) |
|---|---|---|---|---|
| 1 | high byte on A0-A7 | high byte on A0-A7 | the byte on D0-D7 | N0-N2 = the port number |
| 2 | TPA high | TPA high | `-MRD` low | TPA high |
| 3 | TPA low | TPA low | N0-N2 = the port number | TPA low |
| 4 | low byte on A0-A7 | low byte on A0-A7 | TPA high | TPB high |
| 5 | `-VMA` low | `-VMA` low | TPA low | **read D0-D7** |
| 6 | `-MRD` low | the byte on D0-D7 | TPB high | TPB low |
| 7 | TPB high | `-MRW` low | TPB low | N0-N2 = 0 |
| 8 | **read D0-D7** | TPB high | N0-N2 = 0 | |
| 9 | TPB low | TPB low | `-MRD` high | |
| 10 | `-MRD` high | `-MRW` high | let go of D0-D7 | |
| 11 | `-VMA` high | let go of D0-D7 | | |
| 12 | | `-VMA` high | | |

**Two details learned the hard way.** The first version of the firmware left them out, and two cards did not answer.
A simulation that runs the firmware's steps against the cards' wiring lists (netlists), gate by gate, showed why, and
the firmware version of 2026-10-11 (banner word `io-2`) added both:

- **TPB inside memory cycles.** The 6845 video card's CRTC (its CRT controller chip, which makes the screen's timing)
  uses TPB as its "enable": it answers only while TPB is high. Without a TPB pulse in a memory cycle the CRTC never
  answered.
- **`-MRD` low in an `OUT`.** In a real `OUT` the 1802 reads the byte from memory (so `-MRD` is low) while the port
  reads it from the data lines. The IDE/CF and IO cards tell an `OUT` from an `INP` by `-MRD`: `-MRD` high means an
  input, so the card puts its byte on the data lines. Without `-MRD` low, the IDE/CF card drove the bus during every
  `OUT`, against the bus driver's own byte. In the bus driver's `OUT` the byte comes from the bus driver, not from
  memory; `-VMA` stays high, so no memory card answers the `-MRD`.

**More than one byte.** `RDBLK` reads up to 64 bytes and `WRBLK` writes up to 32 in one command; `INBLK` and `OUTBLK`
do the same for a port. Each byte is still one full cycle as above; the block commands only save the time it would
take to send a separate command for each byte.

## 6. Talking to it

![A laptop and the bus driver joined by a USB cable: the command RDMEM:36916# goes out, and the answer Data: 82, Complete and the prompt come back](images/busdrv-talking.svg)

*One exchange: the third row of the table below, drawn out.*

The Nano appears on the laptop as a serial port. The laptop sends a command; the card answers with zero or more
`Data:` lines, then `Complete` (or `Error:` and the reason), then its prompt `>>`. A command is a name, a colon, the
operands and `#`. A command with nothing to say still takes one operand, 0. The operands are decimal, except for the
few commands that take hex, and each command always answers the same way (`RDMEM` in decimal; `SNAP` and the block
commands in hex). The commands have the same shape as those of YACC1's bus tester, so the programs written for it
needed little change.

| You send | The card answers | What happened |
|---|---|---|
| `STATUS:0#` | `Data: bus=on mode=MONITOR` | the bus has power; the card only listens |
| `MASTER:1#` | `Complete` | it watched TPA and TPB, saw no CPU, and took the bus |
| `RDMEM:36916#` | `Data: 82` | one memory read at 9034 (36916 decimal); the card there answered 52 (82 decimal) |
| `OUT:3,85#` | `Complete` | one `OUT 3` cycle with 55 (85 decimal) on the data lines |
| `SNAP:0#` | `Data: D=52 A=34 TPA=0 TPB=0 -MRD=1 ...` | every bus line as it is now, in hex |
| `MASTER:0#` | `Complete` | every pin is an input again |

(The addresses and values in the table are examples, not readings from the machine.)

Nobody types these by hand for long. A program on the laptop sends them from simple commands (`master on`,
`dump 0x7000 64`), and another runs whole test plans: `memory`, `cf`, `video` and `all`, each a list of checks that
end PASS, WARN or FAIL. Both are listed at the end.

## 7. Stepping the CPU card's clock

![The CPU card and the bus driver side by side, a flying lead from the bus driver's J2 pin 1 to the CPU card's clock jumper; below, sixteen SPARE1 edges making one machine cycle, with the bus read after each](images/busdrv-stepping.svg)

*The lead takes the oscillator's place at IC8. Sixteen rising edges on SPARE1 make eight periods of the 1802's clock:
one machine cycle. The dots are the bus driver's reads.*

With the CPU card **in**, the bus driver stays a monitor, but it can still do something useful: be the CPU's clock.

**The wiring.** The CPU card's 1802 clock comes from a crystal oscillator divided by two in IC8, a 74LS74 flip-flop:
each rising edge at IC8's clock input turns the 1802's clock over, so two edges make one clock period. For stepping,
IC8's clock input (pin 3) takes the bus driver's SPARE1 instead of the oscillator. At first that meant lifting the
pin; since 2026-11-01 the card has a jumper for this (added by Ken): oscillator for normal running, SPARE1 for
stepping. Set the jumper back to the oscillator before running the card normally.

**The command.** `CLK:n#` makes n rising edges on SPARE1; each one gives the 1802 one clock edge, and the bus driver
reads the whole bus after each one. Sixteen edges are one machine cycle. The 1802 is static: between edges it simply
waits, so the bus driver can take as long as it likes to read. A line is printed whenever anything on the bus changed.
A program on the laptop turns those lines into one line per bus cycle (address, data, which signals) and compares
them with the emulator: a program, `s5emu`, that simulates the same cards from their wiring lists.

That is how the CPU card was shown to work on 2026-10-31: from power-on, 20,799 bus cycles of HBIOS (the machine's
boot ROM program) starting up agreed with the emulator, cycle for cycle.

## 8. What it has found

With the CPU card out, on the 2009 backplane, the bus driver got the memory, IDE/CF and video cards working on
2026-10-30 and 31:

- **The 2005 memory card:** its RAM was good, but its EPROM read back wrongly in the card, although the chip read
  correctly in a programmer. It also showed that nothing answers at 7000-7FFF, which corrected the emulator's model of
  how the card had been modified.
- **The memory card now in the machine (MEM3-E):** one faulty 74HCT151 chip made two 4K blocks of memory silent; it
  was replaced, and the whole RAM then passed a 35-minute test.
- **The IDE/CF card:** its jumpers (register select on port 2, data on port 3) and its data path, and it read the
  drive's identity: the 16 MB CompactFlash card that still held Ken's ELF/OS (the disk operating system).
- **The 6845 video card:** it answers only at 7000-7FFF; its video RAM and the CRTC's registers work, and it put a test
  screen on the monitor.

With the CPU card in, it checked the CPU card by stepping its clock (section 7). The IO card was not brought up with
the bus driver.

**What the bare backplane showed too.** The 2009 backplane has no pull-up resistors, and with the CPU card out its
resistors are gone too. Nothing then holds `-RESET`, `-INT` and `-EF` high: they float, and in the tests they read
low. The 6845's CRTC takes its reset straight from bus `-RESET`, so it stayed in reset and the screen stayed blank,
until a 10k resistor from `-RESET` (pin 27) to +5 V (pin 1) held the line high. The new bus board, Rev D (ordered
2026-12-02, not built yet), will have pull-ups on these lines.

## 9. The short finder (firmware written, not yet loaded onto the card)

Because every bus line has an expander pin of its own that can read it and pull it low, the card can look for
**shorts**: two bus lines joined by a solder bridge or a bad socket. The method is simple: turn on the expanders'
own weak (100k) pull-ups on every pin, so that a line nobody holds rests high; then drive one line low, alone, for
about a millisecond, and read all the others. Any line that went low with it is joined to it. A test plan walks every
line this way (and drives each line that rests low high, but never an open-collector line) and names each shorted
pair and, when the two are next to each other on the connector, their pin positions. The CPU card must be out (the
command is refused just as `MASTER:1#` is); in the simulation, the memory, video and IDE/CF cards left in caused no false finding.

This was written on 2026-11-21 (banner word `walk-1`, command `WALK`) and has run only in the simulation: **the card
in use still has the firmware of 2026-10-31** (banner `blocks-1 io-2 clk-1`). It cannot find a broken (open) joint,
or a short on the far side of a card's buffer chips.

## 10. What Rev C changes

![The bus driver card Rev C drawn from its layout, tinted in Rev B's colours, with the new parts in lime](images/busdrv-c-areas.png)

*Rev C, drawn the same way and in the same colours as Rev B near the top of the page; the parts Rev B does not have
are lime.*

Rev C (BUSDRV-C) is the bus driver for the new **36-pin bus**: the new bus board, Rev D, adds six pins to the 30.
It was ordered at JLCPCB on 2026-12-02 with the bus board Rev D and the CPU card Rev D; **none of the three is built
yet**, and its firmware has run only in the simulation. It needs the 36-pin bus: it does not fit the 2009 backplane.

**The six new lines.** `-EF1`, `-EF2` and `-EF3` are three more flag lines like `-EF`, so that each of the 1802's four
flag inputs can have a bus line of its own. `-PAUSE` stops the 1802 and, with `-RESET`, sets its mode (run, reset,
pause, load). `-DMAIN` asks the 1802 for a DMA cycle (direct memory access: the 1802 stores a byte from
the bus at an address it keeps in one of its registers, without running an instruction). SC0 is one of the 1802's two state-code
lines, which show the kind of cycle it is in (fetch, execute, DMA, interrupt); in LOAD mode, which makes no fetches,
SC0 low means a DMA cycle has started.

**What stays the same.** U1 and U2 are wired pin for pin as on Rev B, so everything Rev B does, Rev C does the same
way. One firmware program (an Arduino "sketch") runs on both cards: when the bus has power it looks for a third
expander, and says in its banner which card it is on (`BUSDRV-B` or `BUSDRV-C`).

**What is new** (checked against Rev C's wiring list):

| Part | Rev B | Rev C |
|---|---|---|
| Bus connector J1 | 30 pins | 36 pins |
| Third expander | none | **U3, MCP23017 at I²C address 22**: the six new lines; three lines of the DEBUG cable; spares |
| Clock output | none (SPARE1 through an expander) | **CLK OUT**, from one of the Nano's own pins (driven by a hardware timer) through R7 (100 Ω) |
| Probe inputs | none | **PROBE1, PROBE2**, into two Nano pins through 1k each |
| Headers | J2: SPARE1-4, +5 V, GND | J2: CLK OUT, PROBE1, PROBE2, SPARE1-4, +5 V, GND; J3: SPARE5-11, GND |
| DEBUG header | none | **J4**, keyed 2x3, cabled to the CPU card Rev D's DEBUG header (which that card calls its J2, not to be confused with this card's J2): CLK OUT, the CPU's clock, SC0, SC1, two grounds |
| The Nano's name | A1 | U4 |

The Nano is renamed because "A1" is also the name of a bus line printed at the connector; Rev B has the same clash,
and Rev C ends it.

**What that lets it do, with the CPU card in place.**

- **Set the CPU's mode** (`MODE:n#`): run, reset, pause, load, and a **boot reset**, which sends the CPU card Rev D
  back to its boot ROM.
- **Load memory without taking the CPU out** (`DMA`, `LOADBLK`), one byte per DMA cycle. Because an expander pin is far
  too slow to let go of `-DMAIN` before the 1802 starts a second DMA cycle, Rev C does this through the DEBUG cable:
  there CLK OUT **is** the 1802's clock, so the Nano can step the processor and let go of `-DMAIN` in time.
- **Run the CPU at a set speed** (`CLKHZ`, up to 2 MHz), or step it through the cable instead of a flying lead
  (`CLK`).
- **Measure with the probes** (`PROBE`, `PCOUNT`, `PTIME`, `PDELAY`): the level, a count of edges, a period, or the
  delay from a clock edge to the probe's edge, in steps of 62.5 ns.
- **Refuse to take the bus in more situations.** Besides watching TPA and TPB, Rev C refuses while its own clock runs,
  and when the DEBUG cable shows a CPU card answering its clock: it can see a stopped CPU card, which Rev B cannot.

Loading by DMA also needs the CPU card Rev D: its LOADED flag stops the boot ROM from answering after a load. The CPU
card Rev A in the machine today has no such flag.

## 11. What is known about the card in the machine

- **In use and working** since 2026-10-30 (ordered 2026-10-20 at JLCPCB); Ken confirmed on 2026-11-14 that it is in
  use and working.
- **Its firmware** is the build of 2026-10-31 (banner `blocks-1 io-2 clk-1 2026-10-31`). The later firmware (the short
  finder, the boot reset and the code for Rev C) has not been loaded onto it.
- **Not measured:** the time a byte takes (section 5).

## Where to read more

- [Bus driver card: theory of operation](bus-driver-card.md): every part, every command, the stepping and the short
  finder.
- [The System-5 bus](bus.md): the 30 pins and the 36.
- `hardware/bus-driver/kicad/rev-b/README.md`: Rev B's circuit, board and checks; the schematic, board, parts list
  and wiring list (`reports/netlist.net`) are in the same folder. The pin tables on this page were checked against
  that wiring list.
- `hardware/bus-driver/kicad/rev-c/DESIGN.md`: Rev C, its decisions, its board, its firmware, and how it loads by DMA
  one byte at a time (the Nano's pins: D9 CLK OUT, D8 and A1 the probes; U3's GPA0-5 the six new lines, GPB0-2 the
  DEBUG cable's CLOCK, SC0, SC1).
- `embedded/bus-driver/s5-bus-driver/s5-bus-driver.ino`: the firmware; the comment at its top lists every command and
  the four rules of section 4. The Nano's pins on Rev B: A4 / A5 the I²C wires, D4 the expanders' reset, D2 / D3 the
  expanders' interrupt outputs (wired, never read), A0 the bus power sense.
- `software/busdrv/`: the laptop's programs. `s5busdrv.py` sends the commands; `bringup.py` runs the test plans
  (`memory`, `cf`, `video`, `all`, `shorts`), and `BRINGUP.md` says what each check proves; `fwsim.py` is the
  simulation of section 5, which runs the firmware's steps against the cards' netlists; `cputrace.py` turns a
  stepped trace into bus cycles (section 7).
- The reports of section 8, in each card's `bringup/` folder: `hardware/memory/eagle/rev-b/bringup/`,
  `hardware/memory/kicad/rev-e/bringup/`, `hardware/ide-cf/eagle/rev-a/bringup/`,
  `hardware/video-6845/eagle/rev-b/bringup/` and `hardware/cpu/eagle/rev-a/bringup/README.md`.
- `software/s5emu/`: the emulator.
- `hardware/FABRICATED.md`: when each board was ordered and built.
