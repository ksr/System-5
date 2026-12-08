# VIDEO-G GFX card: an introduction, with pictures

GFX is the graphics half of VIDEO-G, the video card pair drawn for System-5 in 2026. It adds a graphics layer of
512 × 200 dots (or 512 × 248 shown on an IBM 5151, of 256 lines in the page) in two pages, the control register that mixes it with the text, and a
PS/2 mouse. It does not work alone: it stands in the slot next to the TEXT board and takes the screen timing and its
address decode from TEXT over a 40-way ribbon.

**VIDEO-G is drawn but held**: it was on the order of 2026-12-02 until that day, when Ken held it. It is not built.
Everything on this page is the design, not yet on a real board. Its decode, registers, window, write slot and mouse
have run in the emulator; the picture's timing has not (section 9).

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a latch, a multiplexer, a counter and a microcontroller are. Neither needs
to have seen System-5 before. Read [VIDEO-G TEXT card: an introduction](video-g-text-card-intro.md) first: it has what
the two boards share (the address map, the status byte, the display formats, the ribbon), and this page does not repeat
it. The full theory of operation is [VIDEO-G GFX card: theory of operation](video-g-gfx-card.md). The design files and the
design record are listed at the end of the page.

![VIDEO-G GFX, a 3D render of the board with its parts, the bus connector at the left](../../hardware/video-g/kicad/gfx-1.0/video-g-gfx-populated-render-top.png)

*VIDEO-G GFX as KiCad draws it with its parts fitted (it is not built, so there is no photo). In the machine it stands
on its bus connector, the left edge here, with the mouse socket and the PWR LED along the top edge, the socket
pointing up, and the ribbon header on the side edge, level with TEXT's.*

![VIDEO-G GFX drawn from its layout and standing as in the machine, each area tinted in its colour, with a colour key underneath](images/video-g-gfx-areas.png)

*The same board turned to stand as it does in the machine, the bus connector at the bottom. Each area is tinted in
the colour the table in section 2 gives it: the mouse along the top, the multiplexers above the RAM, the CPU's gates
and the registers by the bus.*

## 1. Where the card sits in the machine

![Left: TEXT and GFX standing side by side in the bus board, the ribbon looping round their side edges, the mouse socket on GFX's top edge. Right: the screen as two sheets, the text layer from TEXT above the graphics layer from GFX, both brought together on the screen](images/video-g-gfx-layers.svg)

*GFX stands beside TEXT and adds a second sheet under the text: the control register says whether each is shown, and
how the two are mixed.*

**The machine** is System-5, Ken Rother's RCA 1802 computer: a backplane lying flat, cards standing in its sockets.
VIDEO-G is one of the two 2026 video choices (the other, ordered, is the 6845 card Rev B-Clean-Keyboard); **only one is
ever fitted**. GFX is an optional half of VIDEO-G: TEXT alone gives text and the keyboard; TEXT and GFX together add
graphics and the mouse.

**Where it comes from.** Its circuit is the graphics layer of YACC1's Video V2.0 (YACC1 is another of Ken's computers),
without that card's direct mode, and with its plane register replaced by a Y register (section 4).

**The bus.** GFX has the **30-pin** bus connector, and takes very little from it: D0-D7, A0-A5, `-MRD`, `-MRW`, TPB and
`-RESET`. Everything else, including which of its registers is being addressed, comes from TEXT on the ribbon.

**Words used on this page** are the TEXT page's, and:

- **Pixel line**: one row of 512 dots across the screen, 64 bytes, numbered y from 0 at the top.
- **Page**: one complete screen of graphics. The RAM holds two; one is shown while the program draws on either.
- **Multiplexer** (74HCT157): a set of switches that passes one of two groups of inputs to its outputs, chosen by one
  select line.

## 2. The card at a glance

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dbeafe;border:3px solid #1d4ed8;border-radius:3px"></span> **Graphics RAM** | blue | IC1 (AS6C62256, 32K) | two pages of 16K |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3e8ff;border:3px solid #7e22ce;border-radius:3px"></span> **Address multiplexers** | purple | IC2-IC5 (74HCT157 ×4) | give the RAM either the CPU's address or the display's |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#faf5ff;border:3px solid #a855f7;border-radius:3px"></span> **Y register** | purple, lighter | IC10 (74HCT374), written at 7806 | which pixel line the CPU sees in the window |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dcfce7;border:3px solid #15803d;border-radius:3px"></span> **CPU read and write** | green | IC6 (read latch), IC7 (write buffer), IC13A (write request), gates of IC14, IC16, IC17 | the CPU's half of each character time |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Display path** | yellow | IC8 (latch), IC9 (shift register), IC16D (tinted with the rest of IC16, green) | the display's half: eight dots out per character |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Control register** | orange | IC19 (74HCT273), written at 7804 | text and graphics on or off, XOR, pages, mouse |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fee2e2;border:3px solid #b91c1c;border-radius:3px"></span> **Mouse** | red | IC11 (ATmega328P), Y1, J2 (PS/2), IC12 (mouse latch), IC13B (MOUSE-READY), J3 FTDI, IC15 (its reset), IC18 (the read's clear) | reads the mouse, holds each byte |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Ribbon** | grey | J4 (2×20) | from TEXT |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffffff;border:3px solid #6b7280;border-radius:3px"></span> **Power LED** | white | LED1, R7 | on while the card has power |

The standard 141 × 96 mm card, four copper layers, 19 chips.

## 3. The control register

IC19, a 74HCT273, takes a byte written to 7804 (TEXT decodes the address and sends the strobe on the ribbon). Its bits,
checked against the netlist:

| Bit | Name | When 1 |
|---|---|---|
| 0 | TEXT-OFF | the text is hidden (it goes to TEXT inverted, as TEXT-ON) |
| 1 | GFX-ON | the graphics dots are shown |
| 2 | XOR | where text and graphics both have a dot, it is off (text XOR graphics); when 0, either one lights it |
| 3 | DPAGE | page 1 is shown (0: page 0) |
| 4 | CPAGE | the CPU reads and writes page 1 (0: page 0) |
| 5 | MOUSE-ON | the mouse reports |
| 6, 7 | | spare |

The bus `-RESET` clears it: text on, graphics and mouse off, page 0 for both. Without GFX, TEXT's own resistors give the
same: text on, no graphics. GFX ties GFX-PRESENT on the ribbon high, so TEXT's status bit 5 tells software the board is
there.

## 4. Drawing: the window and the Y register

![The screen, 512 by 200 dots, with pixel line 120 highlighted; IC10, the Y register, holding 120 and pointing at it; the 64-byte window 7C00-7C3F drawn as a strip under the screen, the width of the line; and byte 7C05 enlarged as eight dots, bits 7 to 0 from left to right, two of them lit](images/video-g-gfx-window.svg)

*The Y register picks the line; the window's 64 bytes are that line, left to right. The example byte, 60 at 7C05, lights
dots 41 and 42 of line 120.*

The graphics RAM holds 32K, far more than fits in the card's corner of block 7. So the CPU sees it **one pixel line at a
time**, through a **window**:

- **7806, write: the Y register** (IC10). Write the pixel line number y: 0-199 (or 0-255 on the 5151's table, of
  which 0-247 are shown: lines 248-255 are kept in the RAM but are below the picture).
- **7C00-7C3F: the window**, 64 bytes, the pixel line y. Byte n holds dots 8n to 8n+7, **bit 7 the leftmost**. (The 64
  bytes repeat through 7FFF.)

**Setting a pixel** at (x, y): write y to 7806, then read 7C00 + x/8, OR in the bit for x mod 8 (80 for the first dot,
01 for x mod 8 = 7, the eighth), and write it back. Dots, like lines, count from 0. Reading works the same way. Which page the window shows is CPAGE.

## 5. One RAM, two users

![One character time as eight dot clocks, counts 8 to 15: counts 8-11 the CPU's half and 12-15 the display's; QCR from TEXT and NMUX, its inverse; the RAM's address switching from CPAGE, Y and A0-A5 to DPAGE, RA and MA; WEPH high at counts 9-10 and 13-14; -WE low at counts 9-10 when a write is waiting; and the points where IC6 and IC8 latch their bytes](images/video-g-gfx-slots.svg)

*The RAM's two users take turns inside every character time, four dot clocks each (83 ns a dot clock). The CPU's
write, when there is one, is the pulse at counts 9-10.*

**The problem.** The display must read a byte of graphics for every character it draws, 1.5 million times a second,
without a gap. The CPU must also read and write the same RAM, whenever it likes. A dual-port RAM like TEXT's would solve
it, but GFX uses an ordinary 62256 and shares it in time instead.

**The answer: two halves of every character time.** TEXT's character counter runs 8, 9, ... 15, eight dot clocks, 667 ns
at 12 MHz. GFX takes one signal from it, QCR, and inverts it: NMUX is high for **counts 8-11, the CPU's half**, and low
for **counts 12-15, the display's half**. NMUX drives the four multiplexers:

| RAM address bits | 14 | 13-11 | 10-6 | 5-0 |
|---|---|---|---|---|
| display's half | DPAGE | TEXT's 6845's scan line RA2-RA0 | its MA10-MA6 | MA5-MA0 |
| CPU's half | CPAGE | Y2-Y0 | Y7-Y3 | A5-A0 |

**Why the display needs no counter of its own.** The 6845 on TEXT already counts character positions (MA) and scan lines (RA)
for the text. GFX simply uses them as the RAM address, with the scan line on the top bits: the RAM is laid out as 8
"planes" of 2K, plane n holding scan line n of every character row. And because y = 8 × row + scan line, the CPU's
address (Y2-Y0 on the same top bits, Y7-Y3 below) lands on exactly the byte the display will show for line y. It is all
wiring, and it is why TEXT's 6845 must keep its start address at 0.

**The display's half.** IC8 latches the byte as the character clock rises; IC9, a 74LS166, loads it at the next
character and shifts it out one dot per dot clock, bit 7 first. IC16D passes the dots only while GFX-ON: that is GDOT,
sent back to TEXT on the ribbon, where TEXT combines it with the text dots and blanks it outside the picture.

**The CPU's half, reading.** IC6 latches the CPU-half byte at the end of **every** CPU half, whether anyone asked or not,
and puts it on the data lines while the window is addressed and `-MRD` is low. So a read of the window waits for
nothing: the byte was latched long before the 1802 takes it.

**The CPU's half, writing.** WSEL is TEXT's select for the window, 7C00-7FFF, sent on the ribbon. GWR (IC16A,
WSEL AND NOT `-MRW`) is high while a write to the window is in progress, and is noted at the next character clock:
WRQ, IC13A.
Then, inside the CPU's half, the RAM's write pulse is:

```
-WE = NAND(WRQ, NMUX, WEPH, GWR)        IC17A: low at counts 9-10, 167 ns
```

WEPH, from TEXT, is high at counts 9-10 and again at 13-14; NMUX is low at 13-14, so only the first pulse reaches the
RAM. GWR in the gate ends the pulse if `-MRW` rises first. IC7 drives the byte onto the RAM only while `-WE` is low.
In a CPU half with a write waiting (WRQ), the RAM's output enable is held off (IC16B), so the RAM and the buffer never
drive at once; in every other CPU half it is on, and IC6 latches the byte for reads.

**Why it works, by design.** The 1802 holds `-MRW` low for 2 T: 1.0 µs on the CPU Rev D's 2 MHz, 12 dot clocks,
against a 667 ns character time. A write that just misses the start of a CPU half waits up to 667 ns and then needs
counts 8-10: about 917 ns in all, 11 dot clocks. The netlist model agrees: 11 dot clocks of `-MRW` give a whole `-WE`
from any counter phase, 10 do not. So 2 MHz has one dot clock (83 ns) to spare; 917 ns is 2 T at about 2.18 MHz, which
the design record (section 5) gives as "about 2.1 MHz". The ribbon's few nanoseconds of delay are still to be checked
(section 9).

## 6. The mouse

IC11 is the same ATmega328P, running the same program, as TEXT's keyboard controller (listed at the end of the
page). One resistor, R6, pulls its pin PD7 low, and that tells the program it is a **mouse** controller.

- It reports only while **MOUSE-ON** (control bit 5) is 1. When MOUSE-ON rises it resets the mouse and turns reporting
  on; when it falls, it turns reporting off and empties its queue (a byte already in IC12, the latch, stays: see the
  rule below).
- Each byte goes into IC12, the mouse latch, with a pulse on LDDATA, which also sets **MOUSE-READY** (IC13B). That is
  TEXT's status bit 1, on the ribbon.
- A read of 7806 gives the byte and clears MOUSE-READY at TPB. `-RESET` clears it too, and holds the ATmega in reset.
- The mouse sends the standard PS/2 packets of three bytes (buttons and signs, X movement, Y movement), queued whole.
  The program's README has the layout and a polling loop.

**One rule for a driver:** before setting MOUSE-ON, read 7806 once if status bit 1 is already set: a byte left in the
latch when MOUSE-ON last fell stays there until it is read.

## 7. When the ribbon is off

If the ribbon is unplugged, loose, or TEXT is out, GFX must not drive the bus on its own. R8 (10k) holds WSEL low and R9-
R11 hold the three strobes from TEXT high, so GFX never drives D0-D7 and its registers keep still. (R8 can hold WSEL
low only because the inputs on it are HCT parts, IC16 and IC17; an LS input cannot be held low through 10k. Holding a
line high, as R9-R11 do, works for either. The design record says IC16 and IC17 must be HCT for R8, and IC14 for the
1802's unbuffered TPB, `-MRD` and `-MRW`.)

## 8. Software

**GBASIC** is an integer BASIC for Elf/OS with graphics commands: PSET, LINE, BOX, CIRCLE, ELLIPSE,
two pages, OR or XOR mixing. It was made and tested under ELF/OS 0.2.6; under Elf/OS v5 its memory map likely clashes
with the kernel's (untested; its README). Its tests compare every pixel with Python models. GBASIC reads keys only
through EF3, which is why TEXT's KBD FLAG is set to `-EF3`. A short demonstration, vgdemo, runs under Elf/OS v5. The
VIDEO-G HBIOS only writes 00 to the control register at start.

## 9. What is known, and what is not

- **Held, not ordered** (Ken, 2026-12-02), **not built**. Its last check before it was held: `pcb-check --layers 4
  --tests`, no failures, no warnings.
- **Tested in the emulator,** in its two modes: the fast mode models both boards (its debugger can save the screen as
  a picture); the hardware mode runs GFX from its netlist with TEXT, and its tests check the multiplexer wiring, the write slot
  through the gates and graphics drawn by a program.
- **A write can get a second, shorter `-WE`:** a write that starts just before a character boundary gets its whole write
  pulse in one CPU half, and `-MRW` is still low when the next half's count 9 comes. The same byte goes to the same
  place, so nothing is lost (the design record, section 10).
- **Still to check:** the slot timing was reviewed for YACC1's V2.0; the ribbon adds about 5 ns to the 6845's addresses
  and the clocks, to be checked with System-5's numbers (the design record, section 7).
- **Nothing of it has run on hardware**: the board, the mouse program and GBASIC have run only in the emulator and in the
  firmware's host simulation. Neither mode draws the picture's timing.

## Where to read more

- [VIDEO-G GFX card: theory of operation](video-g-gfx-card.md): every part and the slot timing.
- [VIDEO-G TEXT card: an introduction](video-g-text-card-intro.md): the address map, the status byte, the formats and
  the ribbon.
- `hardware/video-g/DESIGN.md`: the design record; sections 3, 5 and 6 are GFX's, 7 and 10 the timing notes.
- `hardware/video-g/kicad/gfx-1.0/`: the design files (schematic, board, wiring list `reports/netlist.net`). The
  pictures on this page were checked against that board and wiring list, and TEXT's for the ribbon's timing signals.
- `embedded/video-g-ps2/README.md`: the mouse (and keyboard) program, the packet layout and a polling loop.
- `software/gbasic/README.md`: the graphics BASIC. `software/elfos-v5/vgdemo`: the short demonstration.
- The emulator: `python3 -m s5emu --video g` (the debugger's `png` command saves the screen) and
  `python3 -m s5emu --hw --video g`; the tests are `software/s5emu/tests/test_hw_videog.py`.
