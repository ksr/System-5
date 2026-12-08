# VIDEO-G 1.0 - design

The next System-5 video card (Ken, 2026-11-01): 64-column text plus a one-bit graphics layer, a PS/2 keyboard and
mouse, on **two boards** joined by a short ribbon. It replaces the 6845 card (Rev B) and the IO card (its keyboard; the
1861 comes out). Status: **both boards drawn, reworked to the memory map and routed (2026-11-17), not ordered**; on the next order
until 2026-12-02, then **held, not ordered** (Ken, 2026-12-02: the other six System-5 boards were ordered that day);
**TEXT's 6845 is write-only since 2026-11-24** (Ken; sections 4 and 9) and TEXT was routed again;
both pass `pcb-check`, Ken's check before an order on every system since 2026-11-06 (TEXT no failures, 0 warnings;
GFX the same since it got its own power LED that evening; [`kicad/README.md`](kicad/README.md#before-ordering),
"Before ordering"). **Since then (2026-11-28 to 11-30):** the design review's changes (HCT parts on TEXT, R8-R11 on GFX
and GFX routed again; sections 4 and 5), KBD FLAG set to -EF3 (section 3), and silkscreen changes on both boards
(`J2 COMPOSITE`, `J3 TTL 5151`, the FTDI headers marked BLK / TX / RX / DTR). The boards as they are passed
`pcb-check --layers 4 --tests` with no failures and 0 warnings: TEXT at `aea1d29` and GFX at `87b8e1b` (2026-11-29 / 30;
the folders are the same on `main` at `dd383b4`). KiCad masters in `kicad/text-1.0` and `kicad/gfx-1.0`, generated from each board's `gen/netlist.py`
and `gen/place.py` by `kicad/common/build.sh` ([README.md in `kicad/`](kicad/README.md)).

**Decided 2026-11-17 (Ken): everything memory-mapped, no I/O ports.** The 6845, the keyboard, the status and control
registers, the mouse and the Y register moved from ports 1 and 4-7 into the card's own block, beside the text RAM
(section 3); KEY-READY also pulls a bus flag line, the one JP3 KBD FLAG picks (set to -EF3 since 2026-11-28, which
CPU Rev D takes to EF3; section 3), and the VIDEO-G HBIOS polls it in the status register, so either CPU card will do. VIDEO-G uses no port at all: port 4 is free for the IO panel card, and the
ELF/OS boot loader's `OUT 4` is harmless. HBIOS backwards compatibility is not a concern (Ken). The boards, the
VIDEO-G HBIOS, s5emu's model and GBASIC were all reworked the same day; the port version is in the git history.

It is YACC1's Video V2.0 (in the YACC1-D repository, <https://github.com/ksr/YACC1-D>:
`hardware/cards/video/kicad/v2.0/v20_netlist.py`, theory `docs/cards/video-v2.md`, both removed there on 2026-11-18
and kept in its history before commit `4f9950f`; PS/2 firmware `embedded/video-ps2`; copied, never modified) moved onto the System-5 bus and
cut down, so the parts below keep V2.0's circuit wherever the text says nothing else.

## 1. The two boards

| Board | Silkscreen | What is on it | Works alone? |
|---|---|---|---|
| **TEXT** | VIDEO-G 1.0 TEXT | bus decode (every register is memory-mapped), 6845, text RAM, character ROM, dot clock, the status register, PS/2 **keyboard**, the dot combine and both video outputs | **yes**: a 64-column text card with a keyboard (text always on) |
| **GFX** | VIDEO-G 1.0 GFX | graphics RAM (two pages), its address multiplexers and slot logic, the Y register, the graphics shifter, the **control register (7804)**, PS/2 **mouse** | no: it takes the display timing and every decode from TEXT |

Both are System-5 cards, 4 layers (In1 GND, In2 +5V), in neighbouring slots: GFX with the 30-pin connector where
every card has it, TEXT with the 36-pin one since 2026-11-18 (its positions 1-30 in the same place; section 9).
**GFX is the standard 141 x 96 mm card; TEXT is 188 x 106.6 mm** - the same bus edge and card-guide corner at the GND
end, 47 mm taller, and 10.4 mm more along the backplane at the +5V end for the six added positions. Its 24 ICs (four 600-mil or 28-pin) and the DE-9
(21 mm deep at the front edge) need about 11,000 mm2 of socket cells, against the standard card's ~9,000 usable; even
with the keyboard moved off it would need ~167 mm. **Approved by Ken, 2026-11-17: 188 mm fits.** A **40-pin ribbon
(2 x 20 IDC, about 10 cm)** joins them: both headers lie along the same side edge, 78-138 mm from the bus edge (pins 83.6-131.9 mm), so
the cable goes round that side edge between the slots. Because both headers face the same way on boards that stand the
same way, the bend round the edge turns the far socket over: the cable is a 40-way IDC ribbon with its two sockets on opposite faces of the cable (or a common same-face cable given one half-twist, which is the same thing), pin 1 to pin 1 (the
independent review of 2026-11-28, VG-S4; Ken: "Document the cable"; a common same-face cable is refused by the
shrouds' keys, so a wrong one cannot be plugged in). Board-layout rules
of 2026-10-24 apply (jacks, LEDs and jumpers labelled; references outside parts; IC types beside them), and
`cottageworker.com` beside the board name.

### The bus: the existing 30 pins only (Ken, 2026-11-01; TEXT 36 pins since 2026-11-18)

*As first drawn (2026-11-01):* both boards worked on **today's 30-pin bus**: the standard 30-pin connector, in the 2009
backplane (or bus Rev D) next to the CPU, memory and IDE cards, using nothing from slot pins 31-36 (-EF1-3, -PAUSE,
-DMAIN, SC0) and needing no other card changed except the CPU EPROM's video driver (section 8).

**Since 2026-11-18 only GFX is a 30-pin card.** TEXT has the 36-pin connector, so that its JP3 KBD FLAG can pick -EF1,
-EF2 or -EF3 (positions 31-33) as well as -EF (section 3, section 9): it needs the bus Rev D, and does not fit the 2009
backplane (a 36-pin card's +5V would meet D2 there). The table below is of the 30 pins both boards share.

| Pin | Signal | TEXT | GFX |
|---|---|---|---|
| 1, 30 | +5V, GND | yes | yes |
| 2-9 | D0-D7 | text RAM, 6845, key latch, status | window reads/writes, Y register, control register, mouse byte |
| 11 | TPA | high-address latch | - |
| 12 | TPB | KEY-READY clear | MOUSE-READY clear |
| 13 | -MRD | text RAM, read enables | window reads |
| 14 | -MRW | text RAM, write strobes, 6845 E | window writes |
| 15-22 | A0-A7 | high byte (latched), A0-A10 | A0-A5 |
| 24, 28, 29 | N2, N1, N0 | not used: no I/O ports (2026-11-17) | - |
| 25 | -EF | KEY-READY, open collector, when JP3 KBD FLAG picks it (one of four; set to -EF3 on the 36-pin connector since 2026-11-28) | - |
| 26 | -VMA | block decode | - |
| 27 | -RESET | the 6845, KEY-READY, ATmega | control register, flags, ATmega |
| 10, 23 | Q, -INT | not used | not used |

**Pull-ups TEXT carries, because the 2009 backplane has none:**
- **-EF, 10k (needed).** The CPU card has no pull-up on it either (JP1 straight to the 1802's EF3); the IO card's
  CDP1852 drove it push-pull. TEXT drives it open collector, so without a pull-up EF3 would float.
- **-VMA, 10k.** The CPU card drives it from an open-collector 74LS05 and nothing pulls it up: it works today because
  every input on it is LS (the memory card's 74LS32, the 6845 card's 74LS04), and an open LS input reads high. TEXT's
  -VMA input is LS too (74LS85 cascade, as on the 6845 card), and the pull-up gives it a clean edge.
- **-RESET, 10k.** The CPU card pulls it up (R3), but with the CPU card out (bus-driver bring-up) it floats; a floating
  -RESET is what held the 6845 in reset on 2026-10-31.

Each is harmless in parallel with bus Rev D's 10k. The other lines (TPA, TPB, -MRD, -MRW) are always driven
push-pull by the 1802 or by the bus driver.

**The bus driver** reaches every register and the window with its memory reads and writes, as it reaches the memory
card: the card answers ordinary memory cycles only.

Dropped from V2.0: 6-dot / 80-column mode (fixed 8 dots), direct mode (the shared slots always work at the 1802's
speed: section 5), the text-only build (TEXT alone is that build), the keyboard command path and -INT (HBIOS polls;
the ATmega drives the keyboard LEDs itself), the dot-clock divider (IC21 and SV4).

## 2. Display formats

12 MHz dot clock, 8 dots a character: **1.5 MHz character clock**, the same as the 6845 card's 9 MHz / 6, so the
horizontal values barely change. The **MONITOR** jumper (status bit 4, read at 7804) tells HBIOS which table to load: 1-2 or open NTSC (0), 2-3 MDA / IBM
5151 (1). Open is a 0 because RN3's 10k holds MONITOR low into IC8, a 74HCT244 (at most 1 µA in: about 10 mV); with
the 74LS244 first drawn it would have read 1 (the review of 2026-11-28, VG-S1; `software/s5emu/tests/test_videog_pulldowns.py`).

| | NTSC (RCA composite, or DE-9 at TV rates) | MDA (DE-9 to an IBM 5151) |
|---|---|---|
| Text | **64 x 25** | **64 x 31** (Ken, 2026-12-01; 64 x 32 first planned: below) |
| Graphics | **512 x 200** | **512 x 248** shown (the page holds 512 x 256: below) |
| Lines / frame | 15.79 kHz, 262 lines, 60.3 Hz | 18.52 kHz, 370 lines, 50.05 Hz |
| R0-R9 | 94, 64, 76, 8, 31, 6, 25, 28, 0, 7 | 80, 64, 68, 10, 45, 2, 31, 39, 0, 7 (YACC1's, which passes its vidsim for the 5151, with R6 = 31) |
| Text RAM used | 1,600 bytes | 2,048 bytes |
| Graphics page | 12,800 bytes | 16,384 bytes |

> **Warning: do not connect an IBM 5151, or any MDA monitor, to J3 (the DE-9) until an HBIOS with the 5151 table is
> burned.** The VIDEO-G HBIOS (`firmware/hbios/video-g`) has had the table since 2026-12-01, but it is not burned: with
> any ROM before it J3 runs at NTSC rates (15.79 kHz, 60.3 Hz) whatever JP1 says, and a wrong line rate can damage an
> MDA monitor. With that ROM in the CPU card: set **JP1 to 5151 and JP2 to -, both,** before connecting a 5151. Whether
> a 5151 locks to the table is not yet tried (`hardware/video-g/DESIGN.md` section 2). (Ken, 2026-12-01: "Add table
> and warning", after YACC1 V1.4's X2, which could not drive a 5151.)

**The 5151's table against the 5151** (checked 2026-12-01; the 6845's two data sheets in
`../private-resources/shared/datasheets/`): 12 MHz / 8 = 1.5 MHz character clock.
- Line: 1.5 MHz / 81 = **18.519 kHz**, against the 5151's 18.432 kHz: 87 Hz, **+0.47 %** high.
- Frame: (45 + 1) x 8 + 2 = 370 lines, **50.05 Hz**, against 50 Hz: **+0.10 %**.
- HSYNC: R3's low half, 10 characters = **6.67 us**, starting 4 characters (2.67 us) after the 64 shown and ending 3
  characters (2.0 us) before the line's end; positive from the 6845, as the 5151 wants it (+H).
- VSYNC: **16 lines = 864 us** on either part: the Hitachi HD6845S takes R3's high half, and 0 there is 16 (its data
  sheet: "1 to 16"); the Motorola MC6845's is fixed at 16. It starts at row 39 (line 312), 64 lines after the 248 shown
  at R6 = 31, and leaves 42 lines to the frame's end. Positive from the 6845; JP2 on - makes it the 5151's -V.
- Shown: 64 characters, 42.7 us of the 54.0 us line; 248 of 370 lines (R6 = 31; 256 at the 32 rows first planned: the
  timing is the same).

**What is not known (not guessed):** no source here gives the 5151's tolerance or lock range, its sync-width needs, or
IBM's own MDA register values to compare HSYNC with: private-resources has the 6845's data sheets, nothing on the 5151.
The 5151's figures above (18.432 kHz / 50 Hz, -V, +H) are from YACC1-D's documents (`docs/procedures/VIDEO-BRINGUP.md`).
YACC1-D's `tools/vidsim.py` calls a table a 5151 match within 2 % of the line rate and 8 % of the frame rate, but those
windows are its own working figures, with no source given; this table is inside them. So +0.47 % is close, and **a real
5151 on the bench is the only proof** (`BACKLOG.md`).

**64 x 31, not 64 x 32** (Ken, 2026-12-01: "A: 64 x 31 (Recommended)"): HBIOS has no RAM of its own and keeps its cursor
in the text RAM's last two bytes, 77FE / 77FF. At 64 x 32 the whole 2K is on the screen and those two bytes would show
at the bottom row's end; the 6845 is write-only and the RAM below 7000 is Elf/OS's. With R6 = 31 row 31 (77C0-77FF) is
not shown, so the cursor stays hidden, as at 64 x 25. TEXT gates its combined dots with the 6845's DE (IC21B), so the
graphics end with the text: **512 x 248** shown; the page's last 8 lines (row 31's MA, 7C0-7FF) are kept in its RAM but
not shown.

The NTSC values are a first cut (R2/R3 to centre the picture on the bench). Cells are 8 x 8: the 28C64 character ROM
holds a 128-character font: `firmware/video-g-chargen/` (System-5's 6845-card font, 5 x 7 glyphs with lower case,
centred in the 8-dot cells; V2.0's 8-dot font has only 64 characters and HBIOS writes lower case). The 6845's VSYNC is 16 lines wide on both tables (the MC6845
ignores R3's upper half; real MDA cards used a 6845 too). The 6845's start address (R12/R13) stays 0: the graphics
layer assumes MA = 64 x row + column (section 5).

Combine (V2.0's): dot = text dot (if TEXT-ON) OR graphics dot (if GFX-ON), or XOR of the two when XOR = 1.

## 3. Address map (memory-mapped; Ken, 2026-11-17)

Everything is in the card's 4K block (block 7, the BLOCK jumper: the 6845 card's decode, 74HCT373 on TPA and 74LS85
with -VMA): VIDEO-G uses no I/O port and does not look at N0-N2. Inside the block A11 picks the text RAM (0) or the
upper half (1); in the upper half A10 picks the registers (0) or the graphics window (1), and three 74HCT138 decode
A1-A2 for the registers (A0 is the 6845's RS; each pair repeats through 7BFF). Reads happen while -MRD is low and
writes while -MRW is low, as for any memory.

| Address | Read | Write | Board |
|---|---|---|---|
| 7000-77FF | text RAM (the IDT7134's bus port, 2K, as on the 6845 card): row r, column c at 7000 + 64r + c | the same | TEXT |
| 7800 | - | **6845 address register** | TEXT |
| 7801 | - (write-only since 2026-11-24: 7800 and 7801 read FF) | **6845 data** | TEXT |
| 7802 | **key** (ASCII; the read clears KEY-READY at TPB) | - | TEXT |
| 7804 | **status**: 0 KEY-READY, 1 MOUSE-READY, 2 VSYNC, 3 DE, 4 MONITOR (1 = MDA), 5 GFX-PRESENT (1 = GFX fitted), 7..6 = 10 (card ID) | **control**: 0 TEXT-OFF, 1 GFX-ON, 2 XOR, 3 DPAGE, 4 CPAGE, 5 MOUSE-ON, 7..6 spare; cleared by -RESET = text on, graphics and mouse off | TEXT reads, GFX writes (decoded on TEXT) |
| 7806 | **mouse byte** (3-byte PS/2 packets; the read clears MOUSE-READY at TPB) | **Y register**: the pixel line seen at 7C00-7C3F | GFX (decoded on TEXT) |
| 7C00-7C3F | **graphics window: pixel line Y** (64 bytes, bit 7 = leftmost dot), repeated through 7FFF | the same | GFX |

7803, 7805 and 7807 repeat 7802, 7804 and 7806 (A0 is decoded only for the 6845); 7802 takes no write. KEY-READY also
pulls a bus flag line low: the one JP3 KBD FLAG picks, -EF1, -EF2, -EF3 or -EF (2026-11-18). **It is set to -EF3**
(Ken, 2026-11-28: "EF3, as on the 2005"): CPU Rev D, its EF blocks straight across, takes -EF3 to EF3, so a program can
wait with `BN3` and then read 7802 (GBASIC does; it reads keys only that way). *Until 2026-11-28 it was set to -EF,
which CPU Rev A's JP1 row 3 makes EF3 but CPU Rev D takes to EF4.* The VIDEO-G HBIOS polls status bit 0, so it works
with any setting. The 6845 sits where the 6845 card
has it. Ports 1 and 4-7 are free: port 4 is the IO panel's, and the ELF/OS boot loader's `OUT 4` (it shows the sector
numbers, the ELF hex-display habit) goes there, as on an ELF.

The control register is the text/graphics switch Ken asked for. Bit 0 is TEXT-OFF, as on V2.0, so the register -RESET
clears shows text (Ken, 2026-11-01: text shows at reset); graphics and the mouse start off. The register itself is on
GFX (2026-11-01, to make room on TEXT): every bit but TEXT-OFF and XOR only matters with graphics. GFX sends TEXT-ON and
XOR back on the ribbon and gates its own dots with GFX-ON; with GFX absent TEXT's resistors hold text on and XOR off,
and a write to 7804 does nothing.

**Setting a pixel:** write y (0-199 / 0-255) to 7806; then OR the mask for x & 7 (an 8-byte table, bit 7 = x mod 8 = 0)
into byte 7C00 + x/8. No multiply: the card does the address arithmetic by wiring (section 5).

The card was first drawn with ports (2026-11-01 to 11-17: the key on INP 1, status and control on port 4, the 6845 on
ports 5/6, the Y register and the mouse on port 7, the window at 7800); the git history has that version.

## 4. TEXT board

**Bus side: the memory decode** (memory-mapped, 2026-11-17). The 74HCT373 latches A8-A15 on TPA; the 74LS85
compares A12-A15 with the BLOCK jumper (kept, set to 7), gated by -VMA -> BOARDSEL. A11 = 0: the text RAM (-TXTCE).
A11 = 1: **UPPER** (7800-7FFF); with A10 = 1, **WSEL** to GFX (the window); with A10 = 0, the registers, decoded from
A1-A2 by three 74HCT138 (G1 = UPPER, -G2A = A10):

- **IC5**, the address alone: Y0 = the 6845's -CS (7800/7801); RS = A0.
- **IC6**, the read enables, -G2B = -MRD: 7802 the key latch, 7804 the status buffer, 7806 the mouse
  latch (-RDMOUSE to GFX); its output for 7800 is open (the 6845 is write-only). They last the whole -MRD time, to the end of the cycle: the 1802 latches read data at 7.5 T
  and wants it held up to 200 ns after (`software/s5emu/s5emu/timing.py`, `din_hold`).
- **IC7**, the write strobes, -G2B = -MRW: low while -MRW is low (5 T to 7 T), so a
  register latches on the strobe's rise at 7 T, with the 1802's data valid; 7800 the 6845, 7804 the control register
  (-WRCTL to GFX), 7806 the Y register (-WRY to GFX). (Qualified by -MRW, a strobe never fires in a cycle that only
  puts an address on the bus.) To 2026-11-24 its C input was NOT TPB, which cut the strobes to 6.5 T - 7 T: the registers
  on GFX take the byte on the rise, which has not moved, so the longer low time changes nothing for them.
- **Side effects of a read** (clearing KEY-READY / MOUSE-READY) happen at TPB of the read: by then -MRD is final.

**The 6845 at 7800/7801: write-only** (Ken, 2026-11-24: "write-only for row 1"). -CS from IC5, **RS = A0**, **R/-W on
ground, E = NOT -WRCRTC** (IC21C): the whole of -MRW, 5 T to 7 T, and in no other cycle. So E is 2 T long, R/-W, -CS and RS
stand still from long before it to long after, and the 6845 never drives the bus. What its registers hold cannot be read
back: no program of ours reads them (the VIDEO-G HBIOS and GBASIC only write). **Why:** as first drawn E was TPB within -MRW
on a write, 6.5 T to 7 T, 284 ns at 1.76 MHz and 250 ns at 2 MHz on paper against the HD68B45's 220; but the two strobes are
two outputs of the 1802, each 200 to 300 ns after its own clock edge, and with one late and the other early E is **109 ns at
1.76 MHz and 75 at 2**, so a write could fail on a slow corner (found 2026-11-24). And the 6845 was read for the whole -MRD
time, which section 10's findings 1 and 2 are about. The margins, in ns, worst case, each strobe on its own
(`python3 -m s5emu.timing_videog`, from the netlist; tests `software/s5emu/tests/test_hw_videogbus.py`):

| A write to 7800/7801 | as first drawn, 1.76 / 2 MHz | now, 1.76 / 2 MHz |
|---|---|---|
| E high time (PWEH 220) | **-111 / -145** | +756 / +620 |
| R/-W, set up before E rises | +638 / +536 | +2971 / +2630 |
| CS, RS set up before E rises | +2008 / +1735 | +1155 / +985 |
| CS, RS held past E's fall | +468 / +400 | +468 / +400 |
| data set up, held | +2531 / +2190, +298 / +230 | the same |
| a 1 MHz part (an HD6845: PWEH 450) | fails | passes, least +298 / +230 |

So the HD68B45SP stays on the order list, but the 1 MHz part the 6845 card has is enough for the bus too. The 6845's figures are
the two data sheets' in `../private-resources/shared/datasheets/` (read 2026-11-25). **E can be held high:** Motorola's 1 MHz sheet
allows 25 us, Hitachi's (the HD68B45SP's) has no limit; a pause in a register write, stepping and the bus driver hold it longer
(`hardware/TIMING-REVIEW.md`, "E held high").

**The ways to keep reads that were weighed** (2026-11-24; `timing_videog.CANDIDATES`, each a changed netlist; the study is
`software/s5emu/tests/test_videog_candidates.py`). None of those that read at 7801 passed everything:

| | E on a write | Read half | |
|---|---|---|---|
| **write-only (chosen)** | passes | none: FF at 7800/7801 | 3 pins |
| as first drawn | E too short (-111 / -145) | RS moves under E, -CS set up -151 / -232 | - |
| G: TPB off IC7 alone | R/-W falls as E rises (-214) | as first drawn | 1 pin |
| F: E after R/-W (IC7.3 on R/-W) | R/-W -214 | as first drawn | 1 pin |
| L: R/-W clocked low by TPA's fall, set by -MRD | passes | as first drawn; -214 also after a non-memory cycle | 4 pins |
| Lv: R/-W cleared while TPA is high, set by -MRD | passes | R/-W -214 in every read | 3 pins |
| T: L, E on reads = TPB | passes | data -12 / -80 late for the 1802 | 5 pins |
| K: Lv, the reads wait for A3, -CS still | passes | RS set up -245 at 7801; 7901 only RS held -220 | 6 pins |
| KO: K, RS = A0 OR R/-W | passes | 7801 passes; short E runts in other reads, and the bus driver's reads race | 13 pins |
| A: R/-W = A9 (writes at A9 = 0), -CS still | passes | at 7B01 only RS held -220 | 8 pins |
| AT: A, a read's E ends at TPB's fall | passes | at 7B01 +10, fails if a strobe can be as fast as 150 ns | about 20 pins |
| AO: A, RS = A0 OR A9 | passes | **7A00/7A01/7B01 pass, every order of cycles**, but the read moves off 7801 | 16 pins |

The numbers are with IC17 a 74LS04, as they were weighed. Since 2026-11-28 IC17 is a 74HCT04 (the independent review's VG-S3: no LS load on the 1802's TPB), up to 9 ns slower: the chosen write-only card still passes (least data hold +215 ns at 2 MHz, +283 at 1.76), the failing rows fail by 15-24 ns more, and AT no longer passes at 7B01 at 2 MHz (RS held -12), so AO is the one readable candidate left that passes strictly.

**Text RAM: the IDT7134** (4K x 8 dual port, as on the 6845 card and V2.0; kept by Ken on 2026-11-01 after weighing
an ordinary 62256 shared in slots, which needed six more chips and a bigger card). The bus on the right port (A0-A10,
A11 low; CE from -TXTCE, -OE = -MRD, R/-W = -MRW), the 6845 on the left (MA0-MA11, always reading). No snow, no waiting.

**Display.** V2.0's text path at 8 dots: the 12 MHz oscillator (74LS04), IC15 74F163A (V2.0's IC28 74LS163) loading 8 on every carry
(counts 8-15; QC = the 6845's clock, RCO -> CHARCLOCK), the code latch (74LS374: **7 code bits**, 128 characters,
because HBIOS writes lower case - V2.0's font has 64), 28C64 (a 128-character 8 x 8 font), 74LS166 shifter, 74LS175
delays, 74LS86 cursor/reverse XORs (bit 7 = reverse, as now), combine gates, 7416 open-collector outputs.

**Outputs, front edge:** RCA composite (video + composite sync through R11/R12, as now); DE-9 TTL (1, 2 GND, 7 video,
8 HSYNC, 9 VSYNC through the **VSYNC +/-** jumper: + for TV-rate monitors, - for the 5151). **No 5151 on the DE-9
until an HBIOS with the 5151 table is burned** (section 2's warning).

**Keyboard.** An ATmega328P (16 MHz, Arduino Uno bootloader; firmware `embedded/video-g-ps2`, one sketch for both
boards, keyboard mode with PD7 open) loads a 74HCT374 (read at 7802) and sets **KEY-READY** (74HCT74 half). A read
of 7802 clears it at TPB. Codes as the old PAK-VI keyboard sent them: ASCII with Enter $0D, Backspace $08, Esc $1B, Ctrl-C $03, Delete
$7F; F1-F12 $80-$8B, the editing and arrow keys $90-$9A, Shift + those +$40 (single bytes: HBIOS echoes and stores
every byte, so VT100 sequences would show; `#define KEYS_VT100 1` gives V2.0's). Caps Lock and its LED in the firmware.
Ready about 1.5 s after a bus reset (bootloader, then the keyboard's self-test). KEY-READY drives a bus flag line low through a 7416 gate (IC23D, open collector): the jumper block **JP3 KBD FLAG** (2 x 4, one shunt)
picks -EF1, -EF2, -EF3 or -EF, and with no shunt the card leaves all four alone (e.g. with the IO card still in). It is set to -EF3 (Ken, 2026-11-28: "EF3, as on the 2005": with CPU Rev D's EF blocks
straight across, KEY-READY is EF3). The ATmega's reset comes from the bus -RESET (open collector, as on
V2.0); FTDI header for its bootloader. PS/2 jack (Mini-DIN-6, MD-60SM) on the front edge, +5 V through a 0.5 A PTC.

**Jumpers:** BLOCK (2 x 4, 7 = 7000), MONITOR (NTSC / MDA), VSYNC +/-, KBD FLAG (2 x 4 since 2026-11-18: -EF1, -EF2, -EF3 or -EF; it was KBD-EF, on or off). **Bus pull-ups:** 10k on -EF,
-VMA and -RESET (section 1, "The bus").

**Chips (24, `kicad/text-1.0/BOM.md`):** IDT7134, HD68B45, AT28C64B, ATmega328P, 74HCT373, 74LS85, 3 x 74HCT138,
74HCT244 (status), 74HCT374 (key), 74LS374 (code), 74LS166, 74LS175, 74F163A, 74LS04, 74HCT04, 74HCT08, 74LS08, 74HCT32,
74HCT10, 74LS86, 7416, 74HCT74 (half of it spare). CMOS-input (HCT) parts wherever a chip listens to the 1802's address lines
or strobes, and wherever RN3's 10k pull-downs must hold an input low (since 2026-11-28, the independent review's VG-S1 and
VG-S3: IC8, IC17, IC20, IC21 were LS, and an LS input held low through 10k reads 1).
**Board: 188 x 96 mm** (section 1); 188 x 106.6 mm since 2026-11-18, with the 36-pin connector (section 9).

## 5. GFX board

V2.0's graphics layer, with the plane register replaced by the **Y register** and direct mode removed.

**Graphics RAM:** one 62256 (55 ns), **two pages** of 16K (DPAGE shown, CPAGE written: draw on one, show the other).

**Address.** The display reads **{DPAGE, RA2..RA0, MA10..MA0}**: plane n (2K) holds scan line n of every character
row - the RA:MA layout, which needs no counter of its own. The CPU's address is the same layout made from y and x:
y = 8 x row + scan line, so **{CPAGE, Y2..Y0, Y7..Y3, A5..A0}** - pure wiring, linear in y, and 64 bytes a line.
Four 74HCT157 (IC2-IC5) choose between them:

| RAM address | GA14 | GA13-GA11 | GA10-GA6 | GA5-GA0 |
|---|---|---|---|---|
| display | DPAGE | RA2-RA0 | MA10-MA6 | MA5-MA0 |
| CPU | CPAGE | Y2-Y0 | Y7-Y3 | A5-A0 (bus) |

**Slots.** V2.0's: in each character time (8 dot clocks, 667 ns) the first half is the CPU's, the second the
display's (mux select = QC OR RCO, from TEXT). Reads: a 74HCT374 loads the CPU-half byte on every QC rise and drives
D0-D7 while the window is read (WSEL AND -MRD low). Writes: WRQ (IC13A, 74HCT74) samples WSEL AND -MRW low on CHARCLOCK's rise;
-WE pulses at counts 9-10 (167 ns) with a 74HCT244 driving the byte onto the RAM. Display: a 74LS374 latches the
display-half byte, a 74LS166 shifts it out at the dot clock -> GDOT to TEXT.

**Why slots always work here:** the 1802's -MRW is low 5 T-7 T (1.1 us at 1.76 MHz) and -MRD from 1.5 T to the end
(3.7 us), against a 667 ns slot, so every write gets one slot and every read is latched long before 7.5 T. The limit is
about a **2.1 MHz** 1802 clock: a write that just misses a slot start waits up to 667 ns for the next one and then
needs counts 8-10 (250 ns), 917 ns in all, inside -MRW's 2 T (1.14 us at 1.76 MHz).

**Y register:** a 74HCT374, clocked by -WRY (a write to 7806) from TEXT.

**Mouse.** A second ATmega328P (the same firmware in mouse mode: PD7 low through R6, 4.7k) loads a 74HCT374 (read at
7806) and sets **MOUSE-READY** (the WRQ 74HCT74's other half; cleared at TPB of that read), which goes to TEXT's
status register. MOUSE-ON (control bit 5) rising: the firmware resets the mouse and enables reporting; falling:
reporting off and the queue flushed. 3-byte packets, queued whole. **Driver rule:** before setting MOUSE-ON, read 7806
once if 7804 bit 1 is already set - a byte left in the latch when MOUSE-ON last fell stays there.
Mini-DIN-6 on the front edge, its own 0.5 A PTC, FTDI header.

**Control register:** a 74HCT273 loaded by a write to 7804 (-WRCTL from TEXT), cleared by -RESET: TEXT-ON (inverted bit 0) and
XOR go to TEXT, GFX-ON gates the dots here, DPAGE / CPAGE drive the multiplexers, MOUSE-ON the ATmega.

**Chips (19, `kicad/gfx-1.0/BOM.md`):** AS6C62256-55, 4 x 74HCT157 (CMOS inputs on the bus address), 74HCT374 x 3
(read latch, Y, mouse), 74LS374 (display latch), 74HCT244 (write buffer), 74HCT273 (control), 74LS166, ATmega328P,
74HCT74, 74HCT04, 74LS05, 74HCT08, 74HCT20, 74LS32 (IC14, IC16, IC17 HCT since 2026-11-28: the review's VG-S2 and VG-S3),
R8 10k pulling WSEL low and R9-R11 10k pulling -RDMOUSE, -WRCTL and -WRY high, so GFX with no live ribbon stays off the
bus. **Board: the standard 141 x 96 mm.**

## 6. The ribbon (40-pin, TEXT J6 to GFX J4, pin for pin)

The pin map is `kicad/common/ribbon.py`, which both netlists import. A 40-way flat cable with its IDC sockets on
opposite faces (section 1: the bend round the side edge turns the far socket over): conductor n is pin
n at both ends; odd pins on one row of each header, even on the other; every fast clock has a ground on both sides.

| Pins | Signals | Direction |
|---|---|---|
| 1, 16, 18, 20, 22, 25, 32, 34, 37-40 | GND | |
| 2-12 | MA0-MA10 | TEXT -> GFX |
| 13-15 | RA0-RA2 | TEXT -> GFX |
| 17 | DOTCLOCK (12 MHz, 33 ohm series on TEXT) | TEXT -> GFX |
| 19 | CHARCLOCK (33 ohm series) | TEXT -> GFX |
| 21 | QC (read-latch clock, 33 ohm series) | TEXT -> GFX |
| 23 | QCR = QC OR RCO (mux select) | TEXT -> GFX |
| 24 | WEPH = QA XOR QB (-WE phase) | TEXT -> GFX |
| 26 | -WRCTL (a write to 7804: the control register) | TEXT -> GFX |
| 27 | TEXT-ON (TEXT pulls it up) | GFX -> TEXT |
| 28 | XOR (TEXT pulls it down) | GFX -> TEXT |
| 29 | WSEL (7C00-7FFF: the window) | TEXT -> GFX |
| 30 | -WRY (a write to 7806: the Y register) | TEXT -> GFX |
| 31 | -RDMOUSE (a read of 7806: the mouse latch) | TEXT -> GFX |
| 33 | GDOT (graphics dots, gated by GFX-ON) | GFX -> TEXT |
| 35 | MOUSE-READY | GFX -> TEXT |
| 36 | GFX-PRESENT (tied high on GFX) | GFX -> TEXT |

With GFX absent, TEXT's RN2/RN3 hold TEXT-ON high and GDOT, XOR, MOUSE-READY, GFX-PRESENT low.

## 7. Timing to check before drawing

- The register cycles against the 1802's Figure 4 at 1.76 MHz and 2 MHz (section 4): the read enables and the
  other read enables hold the data to the end of -MRD (the 1802 wants 200 ns past 7.5 T); the write strobes rise at 7 T
  with the data valid; the 6845's write E is the whole of -MRW since 2026-11-24 (section 4: checked from the netlist by
  `s5emu.timing_videog`, and `tests/test_hw_videogbus.py`).
- The slot logic: V2.0's review findings (V2-4, V2-5, R3-1: a 74F163 / 74ALS163 for IC28) carry over; the ribbon adds
  about 5 ns to MA/RA and the clocks, which `tests/video/v20_timing.py` margins absorb - to recheck with the System-5
  numbers.
- The loads on D0-D7: the IDT7134's bus port and the 6845 (directly, as on the 6845 card), and the port, latch and
  buffer pins of both boards; the 62256 is behind its read latch and write buffer.

## 8. Software

- **HBIOS for VIDEO-G** (`firmware/hbios/video-g`, 2026-11-01, emulator-tested, not burned): the video driver - the
  6845 at 7800/7801, the 64 x 25 NTSC table, the bottom row at row 24, the control register (7804) = 00 at start, a
  24-row scroll (a line feed 47 ms instead of 168 ms at 1.76 MHz), and no echo for the special keys ($80 and up) - and
  (2026-11-17) the key read at 7802 with KEY-READY polled at 7804 (any CPU card), and v1.0.6's disk fix.
  Since 2026-12-01 the IBM 5151's table too, 64 x 31, loaded when MONITOR (status bit 4 at 7804) says MDA (section
  2; `firmware/hbios/video-g/README.md`); not burned, so no 5151 on J3 yet (section 2's warning). HBIOS does not wrap: a line longer than 64 columns
  stops in the one hidden cell just past the bottom row (7640, or 77C0 on the 5151's table), the whole cursor address
  compared with it (2026-12-01, `b625978`; `firmware/hbios/video-g/README.md`). Built with `tools/asm1802.py` (a Python 1802 assembler that
  rebuilds the original HBIOS byte for byte).
- **s5emu:** `python3 -m s5emu --video g` models VIDEO-G behaviourally (text, the registers at 7800-7807, the 7C00
  window and the Y register, two pages, VSYNC/DE, `--monitor mda`, `--no-gfx`; no port answers; shell commands `png`,
  `vg`); gate level from the netlists later, as the other cards.
- **GBASIC** (`software/gbasic`, 2026-11-01): a new integer BASIC for ELF/OS with VIDEO-G graphics - GRAPHICS, TEXT,
  MIX OR/XOR, PAGE, PEN (draw / erase / invert), PSET, LINE, BOX, CIRCLE, ELLIPSE (filled or not), ERASE, POINT;
  SAVE/LOAD as ASCII files; 12.5K; 35 tests (pixel-exact against Python models). Emulator only so far. Memory-mapped
  since 2026-11-17 (the key at 7802 when VIDEO-G is there, the IO card's INP 1 on the 6845 card's machine).
- **ATmega firmware** `embedded/video-g-ps2` (2026-11-01): written, compiles (6.3K flash), 42 checks pass in its
  host simulation (`sim/run.sh`); not yet run on a chip.
- **The ribbon, before anything depends on it:** with TEXT and GFX in neighbouring slots of the bus, plug the cable in
  at both ends and check by eye that pin 1 meets pin 1 (the shrouds' keys and the cable's red wire) and that it clears
  the card-support strips; then ring pins 1, 20 and 40 end to end. A same-face cable will not go in.
- **Bring-up from the bus driver:** register and window tests with its memory reads and writes, as for the memory
  card. The ATmega firmware loads the next byte 1 ms after the CPU's read (the bus driver holds TPB high for ~0.3 ms).
- **Found in the emulator: the ELF/OS boot loader writes port 4** (sector 0's loader shows each kernel sector number
  there, the ELF hex-display habit), which left the port version's control register at 0Eh. Settled 2026-11-17 by the
  memory-mapped card, which answers no port.

## 9. Decisions

Settled (Ken, 2026-11-01): the existing 30-pin bus; the name VIDEO-G 1.0; keyboard on TEXT, mouse on GFX; no
80-column mode; DE-9 kept for an IBM 5151; text shows at reset (TEXT-OFF bit); the BLOCK jumper kept; GFX in the slot
next to TEXT; the IDT7134 dual-port RAM kept for text (after weighing a 62256 shared in slots).

Made while drawing (2026-11-01, for Ken to confirm): **TEXT is 188 mm tall** (section 1); the **control register moved
to GFX** (section 3); standing resistors and two resistor networks on TEXT to save room; HCT parts on the 1802's
address and N lines (no extra load on the CPU's outputs).

Settled 2026-11-17 (Ken): **everything memory-mapped** (section 3), which also settles **port 4 and the ELF/OS boot
loader** (section 8): VIDEO-G no longer uses port 4, so the loader's `OUT 4` needs no patch, and port 4 is the IO
panel's. HBIOS backwards compatibility is not a concern.

Settled 2026-11-17 (Ken): **TEXT stays 188 mm tall** (it fits the card cage); the **right-angle DE-9 stays on the
board** for the IBM 5151; and the **2026-11-02 silkscreen rule applies** (every part's value beside its reference,
outside the part: the bypass capacitors' 100n too), although the boards were drawn just before it. And **GFX gets
its own power LED** (LED1 PWR through R7, 330 ohm, as TEXT's LED1), level with TEXT's at the front edge.

Settled 2026-11-18 (Ken):
- **The keyboard flag on any of the four bus flag lines** ("on video change keyboard to ef to be a select of 1 of 4
  efs"): JP3 is a 2 x 4 block now, KBD FLAG; one shunt puts KEY-READY (open collector, IC23D) on -EF1, -EF2, -EF3 or
  -EF. It was set to -EF, as before, which both CPU cards reach (since 2026-11-28 -EF3, Ken: "EF3, as on the 2005") (CPU Rev D's EF blocks then take any line to any 1802
  flag input). -EF1 to -EF3 are on the slot's positions beyond +5V, which a 30-pin card does not reach, so **TEXT has
  the 36-pin bus connector** (Ken's choice of four ways: the full connector, the board grown at that end only): its
  positions 1-30 are where the 30-pin connector's pins were, 31-36 run on past +5V, and the board is 10.4 mm taller
  at the +5V end, **188 x 106.6 mm**. No part moved; the ribbon header J6 keeps its place against GFX's J4. The block
  sits in the new strip by J1's -EF pins, each pair named. A card with this connector does not fit the 2009 backplane
  (`docs/manual/bus.md`, "The 36-pin extension"); GFX stays a 30-pin card.
- **SV1 with a label that says what it is** ("can sv1 have better label"): `SV1 ADDRESS BLOCK`, `SHUNT = 0`,
  `A15 ONLY = 7000`, and A15, A14, A13, A12 over its four pairs (it read `SV1 BLOCK 1-2=7000`).
- **The power LEDs by their function alone** ("remove label ld1 and center pwr"): `PWR`, level with the LED's middle,
  on both boards (`pcb-check.ini` exempts LED1 from the reference rule, as on the other new cards).
- **No note on GFX's silkscreen** ("remove all the text on gfx 512x200/ ..."): the four lines about the modes and
  registers are gone from the board; section 3 has them.

Found while doing that, 2026-11-18, and put right on both boards (silkscreen only, the copper untouched):
- **The bus connector's plastic body was not in its footprint.** J1 is a single-row right-angle pin header: its body
  lies on the board between the pads and the card edge, 1.5 to 4.0 mm from the pads (the photos of the built MEM3-E
  and BUSDRV-B show it). The C30 / C36 footprints had only pads and a courtyard round them, so the label placer and
  `pcb-check` both took that strip for free board: `J1 BUS` was printed there on both boards, part of it under the
  header, and so was half of TEXT's `JP1 MONITOR 1-2 NTSC 2-3 5151`. The footprints now carry the body (F.Fab), a
  courtyard round it and KiCad's 3D model of the header, so the renders show the connector and no label goes under it:
  `J1 BUS` stands past the header's +5V end on GFX and beside the pin names, between IC1 and IC2, on TEXT.
- **TEXT's JP1 by its name, its settings at its ends:** `JP1 MONITOR` under the jumper (card standing), `NTSC` at
  pin 1's end and `5151` at pin 3's, as JP2 has `+` and `-`. When the 36-pin connector went in, `J1 BUS` had taken the
  old label's place and the placer dropped JP1's label without a word; `common/make_board.py` now stops when a label
  finds no room.
- **GFX's bus pins by the backplane's names** (`+5V` and `-RESET`, as on TEXT and the other new cards; the C30
  footprint's own texts said `VCC` and `-RES`).
- **JP3's four names 0.5 mm further from the block** (2026-11-19): each began on the block's outline, so its minus
  sign ran into it and `-EF1` read as `EF1` with a tick. They start 0.3 mm off the outline now.

The character ROM image: `firmware/video-g-chargen/video-g-chargen.bin` (System-5's own 6845-card font, 128 characters
with lower case, centred in the 8-dot cells; a wider 8 x 8 font can replace it later).

Settled 2026-11-24 (Ken: "write-only for row 1", after the study of the ways to keep reads in section 4):
- **The 6845 is write-only**: R/-W to ground (IC4.22), the read enable off E (IC21.9 to +5V, so IC6's output for 7800 is
  open), TPB off the write strobes (IC7.3 to ground), and IC24A, the R/-W latch, spare (clear and preset to +5V, D and clock
  to ground, as the front panel's spare half). E is the whole -MRW time. Nothing else on either board changed; TEXT was
  routed again. What it costs: R14-R17 cannot be read back, so the 64 x 32 mode's cursor, which was to live in them, needs
  another place (`firmware/hbios/video-g/README.md`). Section 10's findings 1 and 2 about the 6845 go with it.

## 10. Found by the netlist model (2026-11-20)

`software/s5emu/s5emu/hwvideog.py` runs both boards from their netlists (`python3 -m s5emu --hw --video g`), each
memory cycle in the 1802's own order: -MRD falls at 1.5 T, while A0-A7 still carry the **high** address byte, and the
low byte comes at 2.5 T. The decode is right at every address (the map of section 3, every BLOCK setting, TEXT alone,
both READY flip-flops, -RESET; Elf/OS v5 boots on the all-netlist machine with no bus event), and the multiplexers and
the write slot do what section 5 says, to its own limit (a whole -WE from every counter phase with -MRW low for 11 dot
clocks, 917 ns, and not with 10). Three things showed that these notes did not say. `tests/test_hw_videog.py` records what is left
of them as found. (Since 2026-11-24, when the 6845 became write-only: finding 2 is gone, finding 1 is gone for the 6845 and
stays for the key latch, finding 3 stays.)

1. **The 6845 was enabled in the high-byte time of the other registers' reads** (gone for the 6845; the key latch still is,
   at 7Axx and 7Bxx). IC5 and IC6 take A1 and A2 from the
   bus lines, so from 1.5 T to 2.5 T a read at 78xx or 79xx decodes as 7800/7801 (A9 and A10 are 0 there): -RDCRTC is
   low, E was high and the 6845 was on the bus, whatever register the low byte then named. At 7Axx and 7Bxx (A9 = 1) it
   is the key latch. Nothing else drives then, the 1802 does not look, and KEY-READY is not cleared (that waits for
   TPB). So every read of 7802, 7804 or 7806 first gave the 6845 a whole read of its address register (E high for
   about a clock), and at 2.5 T the bus passed from the 6845 to the key latch or the status buffer in one step.
2. **A read of 7801 moved RS while E was high** (gone: nothing is read there). For the same reason E rose with A8 on RS, and A0 arrived a
   clock later: RS went from 0 to 1 under a high E, so the 6845's address set-up to E (tAS) was not met (7900 the other way;
   7800 and 7901 kept RS still). No System-5 program read 7801 (the VIDEO-G HBIOS and GBASIC only write the 6845).
3. **A window write can get a second, cut-short -WE.** A write that begins just before a character boundary has its
   whole -WE in the first slot and still has -MRW low when the next slot's count 9 comes: -WE falls again and -MRW's
   rise ends it (GWR is in the -WE gate). The same byte goes to the same cell, address and data still held, so
   nothing is lost.

Not in the model: the dot chain, the syncs and the 6845's own counters (played by `videog.py`), and anything that is a
matter of nanoseconds rather than of order.
