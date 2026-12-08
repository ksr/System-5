# 6845 video card Rev B-Clean-Keyboard: an introduction, with pictures

This card is the machine's console on one board: the 2005 6845 video card's text display, unchanged in how it makes
the picture, with a PS/2 keyboard added. It is the video card of the 2026 machine. It was ordered on 2026-12-02 and
**is not built yet**: everything on this page is the design, checked in the emulator, not yet on a real board.

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a port, a latch, a gate and a microcontroller are. Neither needs to
have seen System-5 before. The video half is the 2005 card's, and its own introduction explains it from the crystal to
the composite signal: read [6845 video card: an introduction](video-6845-card-intro.md) first; this page explains what
is new. The full theory of operation is
[6845 video card Rev B-Clean-Keyboard: theory of operation](video-6845-kbd-card.md); the design files are listed at the
end of the page.

![The 6845 video card Rev B-Clean-Keyboard, a 3D render of the board with its parts, the bus connector at the left](../../hardware/video-6845/kicad/rev-b-clean-keyboard/video-6845-rev-b-clean-keyboard-populated-render-top.png)

*Rev B-Clean-Keyboard as KiCad draws it with its parts fitted (the card is not built, so there is no photo). The bus
connector is at the left here; in the machine the card stands on it, so turn the picture a quarter turn to the left:
the PS/2 keyboard socket, the composite video jack and the power LED are then along the card's top edge, facing you.
Most of the board is the 2005 video circuit. The new parts are IC16 to IC22 and the PS/2 socket along the right-hand
edge of this picture, the FTDI header J4 along its bottom edge, IC15 beside SV1 at the top of this picture, and JP1
beside the bus connector.*

![The 6845 video card Rev B-Clean-Keyboard drawn from its layout and standing as in the machine, each area tinted in its colour, with a colour key underneath](images/video-kbd-areas.png)

*The same board turned to stand as it does in the machine, the bus connector at the bottom. Each area is tinted in
the colour the table in section 2 gives it: the 2005 video circuit in blue fills most of the card, the keyboard runs
across the top.*

## 1. Where the card sits in the machine

![The 2026 machine seen from the side: the CPU, memory, IDE/CF and IO panel cards and this card standing in the bus board Rev D, a PS/2 keyboard and a monitor plugged into this card's top edge, and a green arrow from this card down through the bus to the CPU card](images/video-kbd-in-the-machine.svg)

*The card is the machine's console: the keyboard and the monitor both plug into its top edge. A key goes from the
keyboard to the card's ATmega, and the 1802 on the CPU card reads it over the bus. Any slot will do; the order drawn
is only an example.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05: a backplane lying flat, and cards
standing in its sockets. In 2026 six new boards were drawn and ordered (2026-12-02, none received or built yet): the
bus board Rev D, CPU Rev D, the IO panel, the front panel, the bus driver Rev C, and this card. With the memory and IDE
cards already built, they make "the 2026 machine". The picture leaves out two of them: the front panel does not stand
in a slot (it hangs on a ribbon cable from the IO panel), and the bus driver stands in the bus only with the CPU card
out, to test the other cards.

**How the 1802 reaches a card.** An address is 16 bits, but the 1802 has only eight address pins, so it sends the
address in two halves on the same eight bus lines, A0-A7: first the high byte, marked by a short pulse **TPA**, then
the low byte. Every card that needs the high byte catches it while TPA is high and keeps it. `-MRD` low means the
1802 is reading memory, `-MRW` low that it is writing, and a second pulse, **TPB**, comes near the end of every cycle.
`-VMA` ("valid memory address") is low when a card on the bus may answer; the CPU card holds it high while its own
boot ROM answers. Only the CPU card drives these lines; each card decides for itself, from the address, whether to
answer.

**Why this card.** In the 2005 machine the screen is on the 6845 video card and the keyboard on the IO card, through
a chain of three chips (a PAK-VI keyboard decoder, a PIC microcontroller and a CDP1852 port). The 2026 IO panel has no
keyboard. Ken asked (2026-11-20) for a clean copy of the 2005 video card ("Rev B-Clean") with keyboard support added,
taking the keyboard section from VIDEO-G, a larger video card drawn in 2026 (drawn but held, not ordered). The two
cards are never fitted together: both answer in the same addresses (Ken, 2026-11-20).

**The bus** has 36 positions: the 30 lines of the 2005 bus and six more. On this page a bus position is numbered as
[The System-5 bus](bus.md) numbers the 36-pin slots: **position 1 is ground**, 30 is +5 V. This card uses one of the new
lines, `-EF3` as set (section 7), so it has the 36-pin connector and needs the bus board Rev D.

**Words used on this page.**

- **Memory-mapped**: the card is reached by memory addresses, as memory is, not by `INP`/`OUT` port numbers. The 1802
  reads the key with an ordinary memory read.
- **Block 7**: the addresses 7000-7FFF, one sixteenth of the 1802's 64K, the one where A15-A12 = 0111. The 2005
  card lives there, and this one too. SV1 sets it: a shunt on a pair makes that bit 0, an open pair 1, so one shunt
  on the A15 pair gives 0111 = 7.
- **Active low**: a signal whose name starts with a minus sign (`-MRD`, the memory read signal) does its job when its
  wire is low. **Open collector**: a line that cards may only pull low or let go; the flag lines are open collector.
- **TPA, TPB**: the two timing pulses in each bus cycle, early ("the high byte of the address is on the address lines
  now") and late ("the data is valid now").
- **Front edge**: the edge farthest from the bus connector. With the card standing in the machine it is the top edge,
  and the pictures call it that.

## 2. The card at a glance

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dbeafe;border:3px solid #1d4ed8;border-radius:3px"></span> **The 2005 video circuit** | blue | IC1 (IDT7134, a 4K × 8 dual-port RAM of which the bus reaches 2K), IC3 (HD6845), IC2, IC4-IC14, Q1, SV1, J2 | the text screen, as on Rev B (its own introduction) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3e8ff;border:3px solid #7e22ce;border-radius:3px"></span> **Register decode** | purple | IC15 (74HCT138) | splits 7800-7807 into the 6845, the key and the status |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#faf5ff;border:3px solid #a855f7;border-radius:3px"></span> **Read strobes** | purple, lighter | IC16 (74HCT32), IC17 (74HCT00) | the key and status read enables; KEY-READY's clear |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **6845 enable and KEY-READY** | yellow | IC18 (74HCT74) | one chip, two jobs: its A half makes the 6845's E (section 5), its B half is the KEY-READY flip-flop (section 6) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dcfce7;border:3px solid #15803d;border-radius:3px"></span> **Keyboard controller** | green | IC21 (ATmega328P), Y1 (16 MHz) with C25, C26, J3 (PS/2), F1, R8, R9, J4 FTDI, R7 and C24 (its reset), R10 | reads the PS/2 keyboard, turns each key into ASCII |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#bbf7d0;border:3px solid #14532d;border-radius:3px"></span> **Key latch and flag** | green, darker | IC19 (74HCT374), IC20 (74HCT244), IC22 (7416), JP1, R11 | hold the key for the 1802; tell it a key is waiting |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffffff;border:3px solid #6b7280;border-radius:3px"></span> **Power LED** | white | LED1, R1 | in the front corner, as on the other new cards |

The board is 190.5 × 106.565 mm with four copper layers (a ground plane and a +5 V plane inside); every part of the
2005 circuit stands where it stood, and the whole board was routed afresh on 2026-11-28.

**What was changed in the 2005 circuit itself:** the 6845's light-pen input, open on Rev B, is grounded (Ken: "Yes
tie light pen to gnd"); its chip select now comes from IC15; its R/W and E pins are rewired (section 5). The video
path, from the 9 MHz crystal to the composite output, is Rev B's gate for gate.

## 3. The memory map

![Block 7 drawn twice as a tall bar: on Rev B, 7000-77FF the text RAM and 7800-7FFF the 6845; on this card, 7000-77FF the text RAM, 7800-7BFF the registers and 7C00-7FFF nothing; and 7800-7807 drawn close up as the 6845, the key, the status and nothing, two addresses each](images/video-kbd-memory-map.svg)

*The same 4K block on both cards. Rev B's 6845 answers in the whole upper half; this card answers only in 7800-7BFF,
in groups of eight addresses that repeat.*

SV1 ADDRESS BLOCK is Rev B's: one shunt on the A15 pair puts the card at 7000.

| Address | Read | Write |
|---|---|---|
| 7000-77FF | the text RAM | the text RAM |
| 7800 | (nothing) | the 6845's address register |
| 7801 | (nothing) | the 6845's data register |
| 7802 or 7803 | **the key**: reading it also clears KEY-READY | (nothing) |
| 7804 or 7805 | **status**: bit 0 KEY-READY, bit 2 VSYNC, bit 3 DE, bit 7 always 1, the rest 0 | (nothing) |
| 7806, 7807, and 7C00-7FFF | (nothing) | (nothing) |

The eight addresses 7800-7807 repeat every 8 through 7BFF. A read where the card puts nothing reads FF on the bus
board Rev D, whose pull-ups hold the data lines high. So with no card in block 7 the status reads FF, whose bit 0
looks like "a key is waiting": a program cannot tell from bit 0 alone that the card is there.

**Why these addresses.** VIDEO-G has its key at 7802 and its status at 7804 with the same bits. So the BIOS written for
VIDEO-G, **the VIDEO-G HBIOS, runs on this card as it is**: it reads the status until bit 0 is 1, then reads the key.
Its 6845 settings (64 characters by 25 rows, eight scan lines a row, a 1.5 MHz character clock) also fit Rev B's
circuit: 9 MHz divided by 6 is 1.5 MHz, and Rev B's character ROM draws eight lines a character.

**And the catch.** The HBIOS in the machine today, v1.0.6, waits for keys from the 2005 IO card's port 1. With this
card it shows the screen but takes no key. **The CPU card's ROM must hold the VIDEO-G HBIOS**, which has run only in
the emulator and is not burned yet.

## 4. Finding the register: one more decoder

![The decode chain as boxes: IC2 latches A8-A15, IC4 compares A12-A15 with SV1 while -VMA is low, IC5A adds A11 = 1 and gives -UPPER, IC5B with A11 = 0 selects the RAM; -UPPER enables IC15, which with A10, A1 and A2 gives -CRTCCS to the 6845, -SELKEY to IC16 and the key latch, and -SELSTAT to IC16 and the status buffer](images/video-kbd-decode.svg)

*Rev B's three steps in blue, and the one new chip in purple. The names on the wires are the netlist's.*

On Rev B, the decode works in three steps ([6845 video card: an introduction](video-6845-card-intro.md)): IC2 latches
the high address byte at TPA; IC4 compares A12-A15 with SV1 while `-VMA` is low ("this is block 7"); and a gate of IC5
picks the upper half of the block, A11 = 1 (7800-7FFF), as the 6845's chip select. On this card that last signal is
named **-UPPER**, and it goes to one new chip:

**IC15**, a 74HCT138 decoder, is enabled while -UPPER is low and A10 is low (7800-7BFF). Its select inputs are A1 and
A2, and A0 is left out, so each output covers two addresses:

| A2 | A1 | Addresses | Output | Goes to |
|---|---|---|---|---|
| 0 | 0 | 7800, 7801 | -CRTCCS | the 6845's chip select (A0 picks its two registers) |
| 0 | 1 | 7802, 7803 | -SELKEY | the key latch, with `-MRD` |
| 1 | 0 | 7804, 7805 | -SELSTAT | the status buffer, with `-MRD` |
| 1 | 1 | 7806, 7807 | (unused) | |

**IC16**, four OR gates, makes the read enables: -RDKEY = OR(-SELKEY, `-MRD`) and -RDSTAT = OR(-SELSTAT, `-MRD`), each
low only when its address is selected **and** the 1802 is reading. Its third gate makes KRDT for KEY-READY's clear
(section 6); the fourth is unused, its inputs on ground. IC15's third select input is on ground too, so only its first
four outputs can be chosen.

**A fine point.** IC15 looks at A1 and A2 directly on the bus, so early in each cycle, while TPA is high and those pins
still carry the high byte, it may pick a different output for a moment. For 7800-7807 the early choice is the 6845,
which only acts on a write (section 5), and KEY-READY is cleared only at TPB, so nothing happens early. A read in
7A00-7BFF can briefly enable the key latch, inside the card's own block, where no other card answers.

## 5. The 6845 is write-only

![Two timing pictures of one bus cycle writing to the 6845. Rev B: -MRW low from 5 T to 7 T, TPB and E high from 6.5 T to 7.5 T, R/W following -MRW, and a red band on the data lines from 7 T to 7.5 T where E and R/W are both high. This card: E high from 5 T to 7 T, R/W low all the time, and no red band](images/video-kbd-write-timing.svg)

*One write on each card, in clock periods T of the bus cycle. On Rev B the last half period of E is a read; on this
card the 6845 is never asked to read.*

The 6845 comes from the Motorola 6800 family, which times its bus with an **E** (enable) pulse and an **R/W** pin
(high = read, low = write). On Rev B, E is TPB and R/W is `-MRW`. That had two faults, found in the 2026 timing review
(finding T2):

- In a write, the 1802 raises `-MRW` before TPB ends. For that moment the 6845 sees "E high, R/W high": a **read**. It
  drives the data lines while the 1802 is still driving them.
- In a cycle that reads nothing, TPB still comes, and if the address happens to be 7800-7FFF the 6845 drives the
  bus.

Nothing in System-5's software reads the 6845 (not HBIOS, GBASIC or Elf/OS), so Ken chose (2026-11-24): "Write-only".

- **R/W (IC3 pin 22) is on ground**: always "write". The 6845 never drives the data lines.
- **E (pin 23) is CRTE**: high exactly while `-MRW` is low. It is made by IC18A, the spare half of the KEY-READY
  flip-flop chip, used as an inverter: its clear is tied low, and `-MRW` goes to its preset. A 74HCT74 with both
  preset and clear low puts its Q output high; with only clear low, low. So Q follows "`-MRW` low".

E is now high for the whole write strobe, two clock periods, and at no other time. That suits any grade of 6845 (the
6845 is sold in speed grades, 1, 1.5 and 2 MHz), also with CPU Rev D at 2 MHz: the emulator's timing tool finds E high
406 ns longer than a 1 MHz part needs, worst case. The registers
that can no longer be read are the cursor and light-pen ones, which nothing reads.

## 6. The keyboard, from key to 1802

![Three strips of boxes: the key from the keyboard through the PS/2 socket and the ATmega into the key latch IC19 and on to the data lines; LDDATA setting KEY-READY in IC18B, which goes to status bit 0 through IC20 and through IC22 and JP1 to -EF3; and the read of 7802, from -SELKEY through IC16 to the key latch driving the data lines, and KEY-READY cleared at TPB](images/video-kbd-key-path.svg)

*The key's journey in three parts: into the latch, the flag raised, and the read that takes the key and lowers the
flag. The table below goes through the same steps.*

**The keyboard controller.** **IC21** is an ATmega328P microcontroller, the chip of the Arduino Uno, with a 16 MHz
crystal (Y1). It runs the same program as VIDEO-G's, `embedded/video-g-ps2`, in its keyboard mode. The keyboard plugs
into **J3**, a PS/2 socket; its clock and data lines go to two of the ATmega's pins, pulled up by R8 and R9 (4.7k), and
its +5 V comes through **F1**, a 0.5 A self-resetting fuse. The program reads the keyboard's scan codes and turns each
key into ASCII, as the 2005 keyboard decoder did: Enter is 0D, Backspace 08, Esc 1B. Keys typed while the 1802 is
busy wait in a 63-byte queue in the ATmega.

**A key, step by step** (checked against the netlist):

| Step | What happens | Parts |
|---|---|---|
| 1 | The ATmega puts the key's code on its eight output lines, MD0-MD7. | IC21 |
| 2 | It pulses **LDDATA**. The rising edge copies MD0-MD7 into the key latch, and sets **KEY-READY**. | IC19 (74HCT374), IC18B |
| 3 | KEY-READY (the netlist calls it KREADY) is bit 0 of the status byte at 7804. Through one gate of **IC22**, an open-collector 7416, it also pulls a bus flag line low, chosen by JP1. | IC20, IC22, JP1 |
| 4 | The 1802 reads 7804, sees bit 0 set, and reads 7802. -RDKEY enables the key latch's outputs onto the data lines. | IC16, IC19 |
| 5 | During TPB of that read, KRDT (IC16's OR of -RDKEY and TPB inverted) goes low; IC17 turns it into KCLR, the flip-flop's clear, and KEY-READY falls. The flag line is let go. | IC16, IC17, IC18B |
| 6 | The ATmega watches KEY-READY on one of its own pins; when it has been clear for at least 1 ms, it may load the next key. The 1 ms is there because the read's enable lasts to the end of the cycle, after TPB: the next key must not reach the latch while the 1802 is still taking this one. | IC21 |

The status byte is put on the bus by **IC20**, a 74HCT244, while -RDSTAT is low: KEY-READY on bit 0, the 6845's VSYNC
(vertical sync) on bit 2 and DE (display enable) on bit 3, +5 V on bit 7, ground on the rest. VSYNC and DE let a
program write to the screen between frames.

**Reset.** The bus `-RESET` clears KEY-READY (through IC17). IC17 also inverts `-RESET` into RESETH, and another gate
of IC22 inverts that again, open collector, onto the ATmega's reset pin (held up by R7): so the ATmega is held in
reset while `-RESET` is low. After a reset there is no stale key.

**J4 FTDI** is a six-pin header for an FTDI serial cable, to load the ATmega's program through its bootloader (it needs
the Arduino Uno bootloader burned first).

## 7. The flag line: JP1 KBD FLAG

![JP1 drawn as four rows of two pins, -EF1, -EF2, -EF3 and -EF on pins 1, 3, 5 and 7, EFOC on every even pin, the shunt on pins 5 and 6; a red line along the bus line -EF3 to CPU Rev D's JP4, the same block with EF3 on its even pins and its shunt also on pins 5 and 6](images/video-kbd-jp1.svg)

*One shunt on this card and one on the CPU card, both on the `-EF3` row, take KEY-READY to the 1802's EF3.*

**JP1** is a 2×4 block: one row each for `-EF1`, `-EF2`, `-EF3` and `-EF`, the other end of every row EFOC, the 7416's
output. One shunt puts KEY-READY on that bus flag line. **It is set to `-EF3`** (Ken, 2026-11-28: "EF3, as on the
2005"), which CPU Rev D, with its flag jumpers straight across, takes to the 1802's EF3. A program can then wait for a
key with `BN3` ("branch if EF3 is not set"): a `BN3` that branches to itself waits for a key, exactly as on the 2005
machine.

The VIDEO-G HBIOS does not use the flag (it reads the status byte). GBASIC, a graphics BASIC written for VIDEO-G, reads
keys only through EF3, so with any other setting it would take no key.

## 8. What stays from the 2005 card

Everything that makes the picture: the 9 MHz dot clock divided by 6 (IC8, a 74LS163), the dual-port text RAM (IC1),
the 2732 character ROM (IC12), the shift register (IC11), the reverse video and cursor by XOR, the 7416 output stage
and the composite video levels. [6845 video card: an introduction](video-6845-card-intro.md) follows a character from
the RAM to the screen. In short: a program writes a character's ASCII code into the text RAM (with the VIDEO-G HBIOS,
at 7000 + 64 × row + column); the 6845 steps through the RAM in time with the picture, the character ROM turns each
code into dots line by line, and the shift register sends the dots out to the composite jack. On this card the
composite jack, J2, moved to the front edge beside the PS/2 socket (Ken: "it is
messy to have keyboard and video connector on different edges"); its track now runs 138 mm to get there, the first
thing to look at on a built card (the design notes).

## 9. The bus positions the card uses

Checked against the netlist. Pads 1-30 of the connector are the 2005 card's 30 pins, on the same holes.

| Positions | Lines | This card |
|---|---|---|
| 1, 30 | ground, +5 V | power |
| 4 | `-RESET` | read: resets the 6845, KEY-READY and the ATmega |
| 5 | `-VMA` | read: the block decode |
| 6, 31, 32, 33 | `-EF`, `-EF1`, `-EF2`, `-EF3` | one pulled low by KEY-READY, through JP1 (as set, `-EF3`); R11 pulls `-EF` up on the card |
| 9-16 | A7-A0 | read |
| 17, 18 | `-MRW`, `-MRD` | read |
| 19, 20 | TPB, TPA | read |
| 22-29 | D7-D0 | read in writes; driven by the RAM, the key latch and the status buffer in reads |
| 2, 3, 7, 8, 21, 34, 35, 36 | N0-N2, `-INT`, Q, `-DMAIN`, SC0, `-PAUSE` | not used |

## 10. What is known, and what is not

- **Ordered at JLCPCB on 2026-12-02, not built.** It needs the bus board Rev D. Its base,
  Rev B-Clean (the 2005 card cleaned up, without the keyboard), is a design only and will not be ordered: asked on
  2026-11-20 whether Rev B-Clean should go on the order list beside this card, Ken answered "no version with keyboard
  only", that is, only the version with the keyboard is ordered.
- **Tested in the emulator**, from the card's own netlist: one set of tests runs the card
  alone cycle by cycle (what answers at each address, the key and KEY-READY, each setting of JP1), then the whole 2026
  machine with the VIDEO-G HBIOS, keys typed on this card, and Elf/OS 5.1.1, with no two cards ever driving the bus at
  once. Another checks the 6845 inside a bus cycle, edge by edge: run on Rev B's wiring it finds the two faults of
section 5, and on this card's it finds none.
- **Untried outside the emulator:** the card, the ATmega's program in this card, and the VIDEO-G HBIOS. The ATmega
  needs the Uno bootloader and the program loaded through J4; the CPU card needs the VIDEO-G HBIOS burned.

## Where to read more

- [6845 video card Rev B-Clean-Keyboard: theory of operation](video-6845-kbd-card.md): every part, the layout and the
  tests.
- `hardware/video-6845/kicad/rev-b-clean-keyboard/README.md`: the full record, decision by decision.
- [6845 video card: an introduction](video-6845-card-intro.md): the video circuit this card keeps.
- `embedded/video-g-ps2/README.md`: the ATmega's program and the key codes.
- `hardware/TIMING-REVIEW.md`: finding T2.
- `hardware/video-6845/kicad/rev-b-clean-keyboard/`: the design files (schematic, board, wiring list
  `reports/netlist.net`). The pictures on this page were checked against that board and wiring list.
- The emulator's tests of this card: `software/s5emu/tests/test_hw_videokbd.py` (the card alone, then the whole
  machine) and `software/s5emu/tests/test_hw_crtcbus.py` (the 6845 inside a bus cycle).
- `hardware/FABRICATED.md`: when each board was ordered and built.
