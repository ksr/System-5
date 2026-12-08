# VIDEO-G TEXT card: an introduction, with pictures

VIDEO-G is a video card for System-5, drawn in 2026: 64-column text, a graphics layer, a PS/2 keyboard and a PS/2
mouse, on two boards joined by a 40-way ribbon cable. This page is about the first board, **TEXT**, which works alone:
the text screen, the keyboard, every address decode of both boards, and both video outputs. The second board, GFX, adds
the graphics and the mouse ([VIDEO-G GFX card: an introduction](video-g-gfx-card-intro.md)).

**VIDEO-G is drawn but held**: it was on the order of 2026-12-02 until that day, when Ken held it. It is not built.
Everything on this page is the design, not yet on a real board. The emulator has run its decode, its registers and its
keyboard, but not its video path (section 11).

> **Warning: do not plug an IBM 5151, or any other MDA monitor, into the DE-9 socket J3 until the CPU card has a ROM
> with the VIDEO-G HBIOS.** Older ROMs drive J3 at TV timing, and the wrong timing can damage this kind of monitor.
> Section 8 has the details.

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a latch, a gate, a counter and a microcontroller are. Neither needs to
have seen System-5 before. The full theory of operation is [VIDEO-G TEXT card: theory of operation](video-g-text-card.md).
The design files and the design notes, where every decision is recorded with its date, are listed at the end of the
page.

![VIDEO-G TEXT, a 3D render of the board with its parts, the bus connector at the left](../../hardware/video-g/kicad/text-1.0/video-g-text-populated-render-top.png)

*VIDEO-G TEXT as KiCad draws it with its parts fitted (it is not built, so there is no photo). The bus connector is at
the left here; in the machine the card stands on it, so turn the picture a quarter turn to the left: the DE-9 monitor
socket, the RCA composite jack and the PS/2 keyboard socket are then along the top edge, pointing up, and the 40-pin
ribbon header to GFX is on the right-hand side edge. The three long chips in the middle are IC3 the text RAM, IC4 the
6845 and IC12 the character ROM, above the rows of decode chips by the bus.*

![VIDEO-G TEXT drawn from its layout and standing as in the machine, each area tinted in its colour, with a colour key underneath](images/video-g-text-areas.png)

*The same board turned to stand as it does in the machine, the bus connector at the bottom. Each area is tinted in
the colour the table in section 2 gives it. The decode sits by the bus, the picture path above the 6845, the keyboard
and the video sockets along the top edge.*

## 1. Where the card sits in the machine

![TEXT and GFX standing side by side in the bus board, seen from the side, TEXT the taller; the 40-way ribbon looping round their side edges between them, a monitor and a PS/2 keyboard cabled to TEXT's top edge and a PS/2 mouse to GFX's](images/video-g-text-in-the-machine.svg)

*TEXT and GFX stand in neighbouring slots, joined by the ribbon round their side edges. The monitor and the keyboard
plug into TEXT, the mouse into GFX.*

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05: a backplane lying flat, and cards
standing in its sockets. Its 2005 video card is the 6845 card; in 2026 two successors were drawn. One, the 6845 card
Rev B-Clean-Keyboard, keeps the 2005 circuit and adds a keyboard (in 2005 the keyboard was on the IO card); it was
ordered. The other is VIDEO-G, which goes
further: a new text circuit, graphics, and a mouse. **Only one of the two is ever fitted** (Ken, 2026-11-20): both
answer in the same addresses.

**Where VIDEO-G comes from.** Its circuit is YACC1's Video V2.0 (YACC1 is another of Ken's computers), moved onto the
System-5 bus and cut down.

**The bus** has 36 positions: the 30 lines of the 2005 bus and six more. On this page a bus position is numbered as
[The System-5 bus](bus.md) numbers the 36-pin slots: **position 1 is ground**, 30 is +5 V. TEXT has the 36-pin
connector, for its keyboard flag (section 7), so it needs the bus board Rev D. GFX has the 30-pin one.

**Words used on this page.**

- **Memory-mapped**: the card is reached by memory addresses, as memory is, not by `INP`/`OUT` port numbers. VIDEO-G
  uses no I/O port at all (Ken, 2026-11-17).
- **Block 7**: the addresses 7000-7FFF, one sixteenth of the 1802's 64K, selected by A15-A12 = 0111.
- **Active low**: a signal whose name starts with a minus sign (`-MRD`) does its job when its wire is low.
- **TPA, TPB**: the two timing pulses in each bus cycle, early ("the high byte of the address is on the address lines
  now") and late ("the data is valid now"). **T** is one 1802 clock period; a bus cycle is 8 T.
- **6845**: the CRT controller chip of the 2005 card and many 1980s computers. It counts out the screen, character by
  character and line by line, makes the sync pulses, and gives the address of each character to fetch.
- **Hex**: addresses and byte values on this page are hexadecimal: 41 (65 in decimal) is the code for A.
- **Dots**: the picture's smallest points. A character is 8 dots wide and 8 scan lines tall here.

## 2. The card at a glance

| Area | Colour in the pictures | Parts | What it does |
|---|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3e8ff;border:3px solid #7e22ce;border-radius:3px"></span> **Block decode** | purple | IC1 (74HCT373), IC2 (74LS85), SV1, RN1 | "is this address in my 4K block?" |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#faf5ff;border:3px solid #a855f7;border-radius:3px"></span> **Register decode** | purple, lighter | IC5-IC7 (74HCT138 ×3), gates of IC17-IC21 | which register inside the block, and read or write |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dbeafe;border:3px solid #1d4ed8;border-radius:3px"></span> **Text RAM** | blue | IC3 (IDT7134, dual-port) | 2K of characters; the bus on one side, the 6845 on the other |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **CRT controller** | yellow | IC4 (HD68B45) | counts out the screen; write-only |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Clocks** | orange | Y1 (12 MHz), IC16, IC15 (74F163A), R1-R3, R11-R13 | the dot clock and the character clock |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#dcfce7;border:3px solid #15803d;border-radius:3px"></span> **Character path** | green | IC11 (latch), IC12 (character ROM), IC13 (shift register), IC14, IC22 | turns character codes into a row of dots |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#bbf7d0;border:3px solid #14532d;border-radius:3px"></span> **Dot combine and outputs** | green, darker | gates of IC19-IC21, IC23 (7416), R4, R5, J2 (RCA), J3 (DE-9), JP1, JP2 | text and graphics dots into composite and TTL video |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fee2e2;border:3px solid #b91c1c;border-radius:3px"></span> **Keyboard** | red | IC10 (ATmega328P), Y2 (16 MHz), J4 (PS/2), IC9 (key latch), IC24 (KEY-READY), J5 FTDI, JP3, R7-R10, F1, C27-C29 | reads the keyboard, holds the key |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fff1f2;border:3px solid #be123c;border-radius:3px"></span> **Status** | red, lighter | IC8 (74HCT244) | the status byte at 7804 |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#f3f4f6;border:3px solid #4b5563;border-radius:3px"></span> **Ribbon** | grey | J6 (2×20) | to GFX |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffffff;border:3px solid #6b7280;border-radius:3px"></span> **Power LED** | white | LED1, R6 | on while the card has power |

188 × 106.6 mm, four copper layers (a ground plane and a +5 V plane inside), 24 chips.

## 3. The address map

![Block 7 as a tall bar: 7000-77FF the text RAM, row r and column c at 7000 + 64r + c; 7800-7BFF the registers, eight repeating; 7C00-7FFF the graphics window on GFX; and 7800-7807 enlarged as a table of what each address reads and writes, and on which board](images/video-g-text-memory-map.svg)

*The card's 4K block, and its eight register addresses close up. The table below gives the same.*

| Address | Read | Write | On |
|---|---|---|---|
| 7000-77FF | text RAM | text RAM | TEXT |
| 7800 | (FF) | the 6845's address register | TEXT |
| 7801 | (FF) | the 6845's data register | TEXT |
| 7802 | **the key** (clears KEY-READY) | (nothing) | TEXT |
| 7804 | **status** | the control register | read on TEXT, written on GFX |
| 7806 | the mouse byte (clears MOUSE-READY) | the Y register | GFX |
| 7C00-7C3F | the graphics window, repeated to 7FFF | the same | GFX |

The registers repeat every 8 addresses through 7BFF; A0 is used only by the 6845, so 7803, 7805 and 7807 repeat 7802,
7804 and 7806. With no GFX board, GFX's addresses do nothing.

**The text RAM is a picture of the screen.** The character at row r, column c is at **7000 + 64 × r + c**: 64 bytes a
row. Write 41 (ASCII "A") to 7000 and an A appears in the top left corner. The low 7 bits of a byte are the character,
bit 7 shows it in reverse video.

**The status byte** (7804):

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| Meaning | 1 | 0 | GFX-PRESENT | MONITOR (1 = IBM 5151) | DE | VSYNC | MOUSE-READY | KEY-READY |

Bits 7 and 6, always 1 and 0, are the card's ID. GFX-PRESENT says whether the GFX board is on the ribbon; MONITOR
which monitor the jumper says. DE (display enable: high while the beam draws the picture) and VSYNC tell a program
where the beam is. Neither board needs them to avoid snow (section 5); they are for a program that wants a change to
land between frames, such as switching the graphics page that is shown.

## 4. The decode

![The decode as a tree: BOARDSEL from IC1 and IC2; A11 splits it into -TXTCE for the text RAM and UPPER; A10 splits UPPER into the registers and WSEL for the graphics window; the registers go to three 74HCT138s, IC5 always, IC6 with -MRD and IC7 with -MRW, each with the strobes it makes](images/video-g-text-decode.svg)

*The first two splits are on one address line each (A11, then A10); the third is on read or write, and A2 and A1
then pick an output inside each decoder. The gate that makes each signal is named in its box; the strobes marked GFX
go to the other board on the ribbon.*

**Is it my block?** IC1, a 74HCT373, follows A0-A7 while TPA is high and holds the high byte of the address as TPA
falls. IC2, a 74LS85 4-bit
comparator, compares the latched A12-A15 with **SV1**, a jumper block of four pairs pulled up by RN1: each fitted shunt
makes its bit 0. One shunt on the A15 pair gives 0111, block 7, where HBIOS expects the card. The comparator's
"equal" output is BOARDSEL, but only while `-VMA` is low (its cascade input is VMA, `-VMA` inverted), so the card
answers only when the CPU card says the address is a real memory address.

**Inside the block,** gates split it by two address lines (checked against the netlist):

| Signal | Means | Made by |
|---|---|---|
| `-TXTCE` | BOARDSEL and A11 = 0: 7000-77FF, the text RAM | IC20D |
| UPPER | BOARDSEL and A11 = 1: 7800-7FFF | IC18D |
| WSEL | UPPER and A10 = 1: 7C00-7FFF, the graphics window (to GFX) | IC19D |

With UPPER and A10 = 0 (7800-7BFF), three 74HCT138 decoders look at A1 and A2:

| Decoder | Also needs | Outputs |
|---|---|---|
| IC5 | (nothing) | the 6845's chip select, 7800/7801 |
| IC6 | `-MRD` low | `-RDKEY` (7802), `-RDSTAT` (7804), `-RDMOUSE` (7806, to GFX) |
| IC7 | `-MRW` low | `-WRCRTC` (7800/7801), `-WRCTL` (7804, to GFX), `-WRY` (7806, to GFX) |

Each read strobe lasts the whole of `-MRD`, so the data stays on the bus past the moment the 1802 takes it. Each write
strobe lasts the whole of `-MRW`, and a register takes the byte as it ends.

## 5. The text RAM and the 6845

**A RAM with two doors.** IC3, an IDT7134, is a dual-port RAM: two complete sets of address, data and control pins, both
able to reach every byte at any time. The bus has one port, the 6845 the other. So the 1802 can write a character in
the middle of a frame and the picture never flickers or shows "snow", and neither side waits for the other. (The bus
sees 2K of its 4K: its A11 is tied low on the bus side.)

**The 6845 is write-only** (Ken, 2026-11-24). Its R/W pin is on ground, so it never drives the bus. Its E (enable) pin
is `-WRCRTC` inverted (IC21C): high exactly while a write to 7800/7801 is in progress, two clock periods, and at no
other time. As first drawn, E was TPB inside `-MRW`, which at 2 MHz could be as short as 75 ns against the 220 ns the
chip needs; now even a 1 MHz part meets the bus timing. The cost: its cursor and light-pen registers cannot be read
back, which no System-5 software does. (The design notes, section 4, have the margins and the other ways that
were weighed.)

## 6. Making the picture

![The character pipeline as six boxes, the 6845, the RAM's second port, the latch IC11, the ROM IC12, the shift register IC13 and the screen, with the letter A, code 41, followed through it; the ROM's eight lines for A drawn as dots with line 3 (44) highlighted, the same eight dots leaving the shift register, and the 12 MHz dot clock and 1.5 MHz character clock underneath](images/video-g-text-pipeline.svg)

*One character on one scan line. The A is drawn from the card's own character ROM: line 3 is 44, two dots. Eight dot
clocks make one character clock.*

1. **Clocks.** Y1 and inverters of IC16 make the **12 MHz dot clock**. IC15, a 74F163A counter, is reloaded with 8 every
   time it reaches 15, so it counts 8, 9, ... 15, 8: one character every 8 dots, a **1.5 MHz character clock**. One of
   its outputs clocks the 6845. (It must be a fast F or ALS part, for the timing to the shift register.)
2. **Fetch.** The 6845 puts a character's address on its MA0-MA11 pins, into the RAM's second port, and its scan-line
   number (0-7 within the row) on RA0-RA2.
3. **Latch.** IC11 latches the character code's 7 bits as the character clock ticks.
4. **Character ROM.** IC12, an AT28C64B, gets address = code × 8 + scan line, and puts out the eight dots of that line of
   that character: one byte, bit 7 the leftmost dot.
5. **Shift.** IC13, a 74LS166 shift register, loads the eight dots at the character clock and shifts them out one per
   dot clock.
6. **Reverse video and cursor.** IC22A combines the character's bit 7 with the 6845's CURSOR output by XOR; IC14 delays
   that, and the display-enable signal DE, by two characters so that they line up with the dots coming out of the
   pipeline; IC22B XORs it into the dots, turning them inside out where wanted.
7. **Combine with graphics.** The text dots pass while TEXT-ON is high (IC19A). The graphics dots, GDOT, come from GFX
   on the ribbon. The rule, as wired (IC20A, IC21A, IC21B):

   ```
   dot = (text OR graphics), but off where both are on and XORM = 1, and off outside DE
   ```

   so the control register on GFX can show text, graphics, both laid over each other, or both by XOR. With no GFX board,
   TEXT's own resistors hold TEXT-ON high and GDOT and XORM low: plain text. (Those 10k pull-downs work only because
   every input on those nets is an HCT part; an LS input held low through 10k reads 1, and the whole screen would
   light. The design notes say: do not fit LS parts there. IC19 is a 74LS08, but none of its inputs is on a pulled-down
   net: of its inputs only TEXT-ON and `-RESET` have resistors, pull-ups, which an LS input accepts.)
8. **Outputs.** IC23, a 7416 with open-collector outputs, drives the video and the two sync signals. R5 pulls the sync
   node up and R4 joins the video to it: **composite video** on J2, the RCA jack. The DE-9, J3, carries the same signals
   as TTL levels (pins 1 and 2 ground, 7 video, 8 HSYNC, 9 VSYNC through JP2) for an IBM 5151 monochrome monitor.

## 7. The keyboard

The keyboard section is the one the 6845 keyboard card copied, part for part ([6845 video card Rev B-Clean-Keyboard:
an introduction](video-6845-kbd-card-intro.md), section 6, follows a key step by step). In short:

- **IC10**, an ATmega328P microcontroller with a 16 MHz crystal, runs VIDEO-G's PS/2 program in its keyboard mode. It
  reads the PS/2 keyboard on J4 and turns each key into ASCII as the 2005 keyboard decoder did: Enter 0D, Backspace 08, Esc 1B,
  F1-F12 80-8B, editing and arrow keys 90-9A.
- It puts the code on eight lines and pulses LDDATA, which clocks it into **IC9**, the key latch, and sets
  **KEY-READY** (IC24B).
- KEY-READY is status bit 0. Through IC23D (open collector) it also pulls one bus flag line low, chosen by **JP3 KBD
  FLAG**: as set, `-EF3` (Ken, 2026-11-28: "EF3, as on the 2005"), which CPU Rev D takes to the 1802's EF3.
- Reading 7802 puts the key on the bus and clears KEY-READY at TPB. The bus `-RESET` clears it too, and holds the
  ATmega in reset; the keyboard is ready about 1.5 s after a reset.
- J5 is the FTDI header to load the ATmega's program.

## 8. Two monitors

![The two video outputs side by side: J2, the RCA jack, for a composite monitor, with JP1 on 1-2 (or no shunt); J3, the DE-9, for an IBM 5151, with JP1 on 2-3 and JP2 on 2-3 (minus), its pins named; and the warning not to connect a 5151 until the VIDEO-G HBIOS with its table is burned](images/video-g-text-monitors.svg)

*The two settings, and the warning that goes with the second.*

The card can drive a composite monitor at TV rates, or an IBM 5151 (the PC's monochrome monitor) at its own rates.
**JP1 MONITOR** says which: open or 1-2 for NTSC, 2-3 for the 5151. It only sets status bit 4; it is **the HBIOS that
reads it and loads the 6845's table**:

| | NTSC (composite, J2) | IBM 5151 (TTL, J3) |
|---|---|---|
| Text | 64 × 25 | 64 × 31 |
| Graphics, with GFX | 512 × 200 | 512 × 248 shown |
| Line rate, frame rate | 15.79 kHz, 60.3 Hz | 18.52 kHz, 50.05 Hz |
| JP2 VSYNC | not used (J3 not used) | - |

The NTSC values are a first cut, to be set on the bench. The 5151's table is 31 rows, not 32, so that row 31, where
HBIOS keeps its cursor, is not shown. The 5151 runs at about 18.43 kHz; 18.52 kHz (81 characters a line, 0.47 % fast)
is the nearest the card's 12 MHz crystal allows. No source gives the 5151's lock range, so only a real 5151 on the
bench will show that it locks.

**Why the warning.** Any ROM before the VIDEO-G HBIOS (written 2026-12-01) loads the TV table whatever JP1 says, so J3
then runs at 15.79 kHz, and a wrong line rate can damage an MDA monitor. That HBIOS is not burned yet (Ken,
2026-12-01: "Add table and warning").

**Again: J3 runs at NTSC rates until the VIDEO-G HBIOS with the 5151 table (2026-12-01) is burned**, whatever JP1 says.
Set JP1 to 5151 and JP2 to - only with that ROM in the CPU card.

## 9. The ribbon to GFX

J6, a 2×20 header on the card's side edge, joins GFX's J4 pin for pin by a 40-way ribbon. (The two boards number
their parts separately: TEXT's J2 is the RCA jack and its J4 the keyboard socket, GFX's J2 is the mouse socket and its
J4 the ribbon header.) Both boards' design scripts
read one pin map (listed at the end of the page).

| Pins | Signals | Direction |
|---|---|---|
| 1, 16, 18, 20, 22, 25, 32, 34, 37-40 | ground | |
| 2-15 | MA0-MA10, RA0-RA2: where the 6845 is on the screen | to GFX |
| 17, 19, 21, 23, 24 | the dot clock, the character clock and three timing signals derived from the counter | to GFX |
| 26, 29, 30, 31 | `-WRCTL`, WSEL, `-WRY`, `-RDMOUSE`: GFX's decoded selects (WSEL is the graphics window's, the others its registers') | to GFX |
| 27, 28 | TEXT-ON, XORM: the control register's text bits | from GFX |
| 33, 35, 36 | GDOT (the graphics dots), MOUSE-READY, GFX-PRESENT | from GFX |

The two fast clocks each have a ground wire on both sides.

**The cable has a twist to it.** The two headers face the same way on boards standing the same way, so the cable runs
round the side edge between the two slots, and that bend turns the far socket over. It needs its two sockets on
opposite faces of the cable (or a common cable given one half-twist). A cable made the usual way, both sockets on one
face, cannot be plugged in at both ends: the boxed headers' notches refuse its sockets' key tabs, so nothing is
harmed. A socket without a key tab goes on either way round, so check that pin 1 meets pin 1 with both boards in the
bus before relying on the cable.

## 10. The bus positions the card uses

Checked against the netlist.

| Positions | Lines | This card |
|---|---|---|
| 1, 30 | ground, +5 V | power |
| 4 | `-RESET` | read: resets the 6845, KEY-READY and the ATmega; RN2 pull-up |
| 5 | `-VMA` | read: the block decode; RN2 pull-up |
| 6, 31, 32, 33 | `-EF`, `-EF1`, `-EF2`, `-EF3` | one pulled low by KEY-READY, through JP3 (as set, `-EF3`); RN2 pulls `-EF` up |
| 9-16 | A7-A0 | read |
| 17, 18 | `-MRW`, `-MRD` | read |
| 20 | TPA | read: latches the high address byte |
| 19 | TPB | read: clears KEY-READY |
| 22-29 | D7-D0 | read in writes; driven by the RAM, the key latch, the status buffer (and GFX's registers) in reads |
| 2, 3, 7 | N0-N2 | not connected: the card uses no I/O port |

## 11. What is known, and what is not

- **Held, not ordered** (Ken, 2026-12-02), **not built**. Its last check before it was held: `pcb-check --layers 4
  --tests`, no failures, no warnings.
- **Tested in the emulator:** its hardware mode runs TEXT and GFX from their netlists, each memory cycle in the 1802's
  order; the tests decode every address and every SV1 setting, run TEXT alone, and boot Elf/OS 5.1.1. The 6845's bus
  timing has its own tests. Neither of the emulator's two modes (the fast one and the hardware one) draws the
  picture's timing: the video path has not been tried at all.
- **Software:** the character ROM, the keyboard program and the VIDEO-G HBIOS exist and have run only in emulation; the HBIOS is not burned.
- **A Motorola 6845** allows E high for 25 µs at most, which a paused or stepped CPU exceeds; the Hitachi part on the
  parts list has no limit.

## Where to read more

- [VIDEO-G TEXT card: theory of operation](video-g-text-card.md): every part, the ribbon and the firmware.
- `hardware/video-g/DESIGN.md`: the design, decision by decision.
- [VIDEO-G GFX card: an introduction](video-g-gfx-card-intro.md): the graphics and the mouse.
- [6845 video card: an introduction](video-6845-card-intro.md): the 2005 card, for the 6845 and the dual-port RAM.
- `hardware/video-g/kicad/text-1.0/`: the design files (schematic, board, wiring list `reports/netlist.net`). The
  pictures on this page were checked against that board and wiring list.
- `hardware/video-g/kicad/common/ribbon.py`: the ribbon's pin map, read by both boards' design scripts.
- The software: the character ROM `firmware/video-g-chargen` (the A in the pipeline picture is from it), the keyboard
  program `embedded/video-g-ps2`, the VIDEO-G HBIOS `firmware/hbios/video-g`.
- The emulator: `python3 -m s5emu --hw --video g`; its tests are `software/s5emu/tests/test_hw_videog.py` and, for the
  6845's bus timing, `software/s5emu/tests/test_hw_videogbus.py`.
