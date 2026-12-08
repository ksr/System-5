# IO panel card: an introduction, with pictures

The IO panel is the new IO card of 2026, for the 36-pin bus. It puts the machine's hand controls and lights on one
card: eight toggle switches and eight LEDs on a port, six hex displays (four showing the address on the bus, two the
last byte written to the port), and the switches of a COSMAC ELF for toggling a program into memory by hand. It also
has a real-time clock with a battery, an RS-232 serial port, a RESET button, and a 50-pin header for a front panel. It
was ordered on 2026-12-02 and **is not built yet**: everything on this page is the design, checked in the emulator,
not yet on a real board.

This page explains the card with pictures, for two readers: an electronics builder who reads schematics and knows
74-series logic, and a hobbyist who knows what a port, a latch, a gate and a flip-flop are. Neither needs to have
seen System-5 before. The full theory of operation is [IO panel card: theory of operation](io-panel.md). The design
files are `hardware/io-panel/kicad/rev-a/`, and its design notes, including every port, flag and register, are in
`DESIGN.md` there.

![The IO panel Rev A, a 3D render of the board with its parts, the bus connector at the left](../../hardware/io-panel/kicad/rev-a/io-panel-rev-a-populated-render-top.png)

*The IO panel as KiCad draws it with its parts fitted (the card is not built, so there is no photo). The bus
connector is at the left here; in the machine the card stands on it, so turn the picture a quarter turn to the left:
the six red hex displays, the ten toggles (the eight data toggles each with an LED), and the two push-buttons are then along the top edge,
facing you, and the serial socket (DE-9) is on the left side.*

## 1. Where the card sits in the machine

![The IO panel among the machine's cards above the bus, with an arrow for each group of bus lines it reads or pulls](images/io-panel-in-the-machine.svg)

**The machine.** System-5 is Ken Rother's RCA 1802 computer, designed in 2004-05. It is a card system: a backplane
(a board of sockets, wired pin to pin) lies flat, and each card stands in one of its sockets. In 2026 six new boards
were drawn and ordered (2026-12-02, none received or built yet); with the memory and IDE cards already built, they
make what this page calls "the 2026 machine" (`hardware/FABRICATED.md`):

| Card | What it does |
|---|---|
| Bus board Rev D | the backplane: eight 36-pin slots, the power supply, the pull-up resistors |
| CPU Rev D | the 1802, its clock, the 4K boot ROM at F000-FFFF, and the run controls |
| Memory card (MEM3-E, built) | RAM at 0000-6FFF, EPROM at 8000-EFFF |
| 6845 video Rev B-Clean-Keyboard | the text screen at 7000, and the keyboard |
| **IO panel** (this page) | switches, lights and hex displays; a clock and a serial port |
| Front panel | the IO panel's switches and lights on a panel for a case, by ribbon cable |
| IDE/CF card (built) | the disk, through ports 2 and 3 (so this card must not use them) |
| Bus driver Rev C | a test card: reaches every bus line from a computer over USB |

The IO panel replaces the 2005 IO card ([IO card: an introduction](io-card-intro.md)), whose job was the keyboard. In
the 2026 machine the keyboard is on the video card.

**The bus** has 36 positions: the 30 lines of the 2005 bus and six more. On this page a bus position is numbered as
[The System-5 bus](bus.md) numbers the 36-pin slots: **position 1 is ground**, 30 is +5 V, 31-36 the six new lines.
As set, the IO panel uses four of the new ones: `-EF1` (its INPUT button's flag; JP3 can move it to `-EF2`, `-EF3` or
the old `-EF`), `-DMAIN` (to load a byte), SC0 (to know when to stop asking) and `-PAUSE` (its LOAD switch). So it needs the bus board Rev D and CPU Rev D.

**Words used on this page.**

- **Ports.** The 1802 reaches I/O devices by **port number**, 1 to 7. `OUT n` sends a byte from memory to port n;
  `INP n` takes a byte from port n into memory (and the D register). In either, the 1802 puts n on its three **N
  lines** (N0-N2) for that one bus cycle.
- **`-MRD`** is the memory read signal. In an `OUT` it is low (memory is read, and the port takes the byte off the
  data lines on the way). In an `INP` it is high (the port drives the data lines, and memory writes the byte). So a
  port card tells the two apart by `-MRD`.
- **Active low**: a signal whose name starts with a minus sign (`-RESET`) does its job when its wire is low, near
  0 V. "Asserted" means "doing its job". A name ending in `_L` is an active-low signal on the card itself; one ending
  in `_H` is active high.
- **`-VMA`** ("valid memory address"): low when a card on the bus may answer a memory address; the CPU card holds it
  high while its own boot ROM is answering, so that no other card answers at the same time.
- **Open collector** (or open drain): a line that cards may only pull low or let go; a resistor somewhere pulls it
  high. `-RESET`, `-PAUSE`, `-DMAIN`, `-INT` and the flag lines are open collector, so any card may pull them.
- **Bus cycle**: one memory or port access, 8 clock periods. **TPA** is a pulse early in the cycle ("the high byte of
  the address is on the address lines now"); **TPB** is a pulse late in the cycle ("the data is valid now").
- **The 1802's modes**, set by two bus lines: RUN (`-RESET` and `-PAUSE` high), RESET (`-RESET` low), PAUSE
  (`-PAUSE` low) and LOAD (both low). [CPU card Rev D: an introduction](cpu-card-rev-d-intro.md), section 4.

## 2. The card at a glance

![The IO panel standing as in the machine, each part outlined in its area's colour, with a colour legend underneath](images/io-panel-areas.png)

| Area | Parts | What it does |
|---|---|---|
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffedd5;border:3px solid #c2410c;border-radius:3px"></span> **Port select** (orange) | U1 (74HCT138), JP1 IN PORT, JP2 OUT PORT, RN1 | turns N0-N2 into one line per port; the jumpers pick the card's ports |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fef08a;border:3px solid #a16207;border-radius:3px"></span> **Output port** (yellow) | U2 (74HCT374), LED1-LED8 with RN2, U7 and U8 (TIL311) | holds the last byte written; shows it as eight bits and two hex digits |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ecfccb;border:3px solid #4d7c0f;border-radius:3px"></span> **Input port** (lime) | SW1-SW8 (toggles), U3 (74HCT244), RN3 | puts the toggles on the data lines |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ede9fe;border:3px solid #6d28d9;border-radius:3px"></span> **Address display** (violet) | U18, U19 (74HCT573 latches), U14-U17 (TIL311) | shows the address of the last bus cycle as four hex digits |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#fce7f3;border:3px solid #be185d;border-radius:3px"></span> **ELF controls and loading** (pink) | SW9 INPUT, SW10 RUN/RESET, SW11 LOAD; U10, U11A (74HCT74), U9 (74HC03), D1, JP3, R1, C1, R5, R6 | toggle a program into memory byte by byte |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#eedfd0;border:3px solid #78350f;border-radius:3px"></span> **RESET button** (brown) | SW12, U23A and U23B (74HCT03), R4 | a boot reset: start in the ROM |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ccfbf1;border:3px solid #0f766e;border-radius:3px"></span> **Clock** (teal) | U13 (DS12885+), Y1 (32.768 kHz), BT1 (CR2032), JP5 | time, date and 114 bytes kept on a battery |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#e0f2fe;border:3px solid #0369a1;border-radius:3px"></span> **Serial port** (sky) | U20 (16C550), X1 (1.8432 MHz), U22 (74HCT573), U21 (MAX232) with C22-C25, J2 (DE-9), JP6, JP7; U23C (the interrupt), U11B (the read strobe) | RS-232; the speed is set by software (9600 baud with a divisor of 12) |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#ffffff;border:3px solid #6b7280;border-radius:3px"></span> **Shared glue, and two LEDs** (white) | U4 (74HCT14), U5 (74HCT10), U6 (74HCT00), U12 (74HCT02), JP4; LED9 Q with R2, LED10 PWR with R3 | the strobes for the clock and the serial port; the mode decode; the 1802's Q output and power |
| <span style="display:inline-block;width:1.2em;height:1.2em;background:#e5e7eb;border:3px solid #4b5563;border-radius:3px"></span> **Connectors** (grey) | J1 (the bus connector), J3 (the front panel header, keyed 2×25); U23D (the ROM LED drive) | the bus; and everything the front panel shows or switches |

Two chips serve two areas each and are tinted for their first: U11's second half is the serial port's read strobe
(section 10), and U23's third and fourth gates pass the serial interrupt and drive the front panel's ROM LED.

**U9 is a 74HC03, the other logic HCT.** Every input of U9 comes from a CMOS output that swings rail to rail (this card's
HCT gates and flip-flops, and the 1802's SC0), so the HC part's higher input threshold does no harm. U23 is an HCT03
because one of its inputs is the 16C550's interrupt output, which is promised only at 2.4 V when high.

94 parts, 8.00 × 4.00 inches, four copper layers (one a ground plane, one a +5 V plane).

## 3. Which ports the card answers

![U1 turning N0-N2 into seven port lines, and the jumper blocks JP1, JP2 and JP4 as rows of pin pairs with their shunts as set](images/io-panel-ports.svg)

**U1**, a 74HCT138, is a 3-to-8 decoder: of its eight outputs, the one numbered by N0-N2 goes low. It is always
enabled, so during the cycle of an `OUT 4` or `INP 4` its output Y4_L is low; outside I/O cycles N is 0, and Y0 is not
used, so then all the port lines are high.

**JP1 IN PORT** and **JP2 OUT PORT** are 2×7 jumper blocks, one row per port 1-7. A shunt on a row joins that port's
Y line to PORTIN_L (or PORTOUT_L). With no shunt, RN1 holds the line high and the card has no such port. **As set,
both are on port 4.** **JP4** does the same for the clock and the serial port, which share an address port and a data port (section 9):
its rows 1-3 pick the address port (2, 4 or 6), rows 4-6 the data port (3, 5 or 7), one shunt in each group; as set, 6
and 7. **Never 2 or 3 in a machine with the IDE/CF card**, which answers on ports 2 and 3.

| Port | `OUT n` | `INP n` | Jumper |
|---|---|---|---|
| 4 | the byte goes to the eight LEDs and the two OUT displays | the toggles, up = 1 | JP2 and JP1, any of 1-7 |
| 6 | selects a register: `00`-`7F` one of the clock's, `80`-`87` one of the serial port's | (nothing) | JP4: 2, 4 or 6 |
| 7 | writes the selected register | reads it | JP4: 3, 5 or 7 |

## 4. The output port: eight LEDs and two hex digits

In an `OUT 4` the byte comes from memory, so `-MRD` is low. One three-input NAND gate (U5A) makes the latch's clock:

```
OUTCLK = NAND(POUT_H, MRD_H, TPB)        POUT_H: port 4 selected; MRD_H: -MRD low
```

OUTCLK goes low while TPB is high in that cycle and rises again as TPB ends; **U2**, a 74HCT374, copies the data lines
on that rising edge. That is the same moment the 1802's own output port chip, the CDP1852, would take the byte.

U2's outputs, OUT0-OUT7, drive two things at once:

- **LED1-LED8**, labelled BIT 0-7, each through a 1k resistor of RN2. A 1 lights the LED.
- **U7 and U8**, two TIL311 hex displays: OUT D7-D4 and OUT D3-D0. A TIL311 is an LED display with its own latch
  and hex decoder inside: give it four bits and it shows 0-9 or A-F. Here its latch strobe and blanking input are tied
  low, so it shows its inputs at all times.

So `OUT 4` with 3C in memory shows **3C** on the two digits and lights BIT 5, 4, 3 and 2.

## 5. The input port: eight toggles

![One data toggle: up to +5 V, down to ground, RN3 pulling its line down, and one buffer of U3 putting it on D0 when OE244_L is low](images/io-panel-toggle.svg)

Each data toggle, SW1-SW8 (BIT 0-7), is a changeover switch: **up joins its line to +5 V, a 1; down to ground, a 0.**
**U3**, a 74HCT244, is eight buffers with a shared enable: when enabled it drives the toggles' levels onto D0-D7,
otherwise its outputs float and it is invisible to the bus. Its enable is:

```
ANY_H   = NAND(PORTIN_L, DRVL_L)      U6A: high in an INP 4, or while loading (section 7)
OE244_L = NAND(-MRD, ANY_H)           U6B: low (enabled) when one of those, AND -MRD is high
```

The "and `-MRD` high" is a guard. `-MRD` is low in every memory read; the 244 can never be enabled then, so the
toggles never fight a memory chip that is driving the data lines.

One moment slips past the guard. With the IN and OUT ports both 4, an `OUT 4` has port 4 on N0-N2 from the start of
its cycle, while `-MRD` falls only 1.5 clocks later (the same wrinkle as in section 10): for that time it looks like an
`INP 4`, and the 244 puts the toggles on the data lines. Nothing else drives them then, as with the ELF's CDP1852 port
pair. When `-MRD` falls the 244 lets go within a few tens of nanoseconds (U6B, then the 244's turn-off).

RN3 pulls the eight toggle lines down. That is for the front panel, whose own toggles switch these same lines to
+5 V through 1k resistors (section 11). With this card's toggles fitted, they win; a card meant for a front panel
leaves SW1-SW8 out.

## 6. The address display

![One bus cycle at address 9234: A0-A7 carrying 92 during TPA then 34, U18 holding 92 as TPA falls, U19 holding 34 as TPB falls, and four hex digits reading 9234](images/io-panel-address.svg)

The 1802 puts the high byte of an address on its eight address pins during TPA, and the low byte afterwards. Two
74HCT573 latches catch each half: **U18** follows A0-A7 while TPA is high and holds them as TPA falls (the high byte,
ADR15-ADR8); **U19** follows them while TPB is high and holds them as TPB falls (the low byte, ADR7-ADR0, which by then
is the low half of the same address). **U14-U17**, four more TIL311s, show the 16 bits as four hex digits:
A15-A12, A11-A8, A7-A4, A3-A0.

So the display always shows **the address of the last bus cycle**. While the machine runs it is a blur; with the clock
stopped or stepped, it is exactly where the processor is.

**In LOAD mode** it does something useful. While loading, the 1802's idle cycles read back the byte just loaded, at
its address (R0 - 1), and leave TPA out (CDP1802 data sheet, Table 2, "S1 LOAD IDLE"). So U19 (the low byte) follows
every idle cycle, but U18 (the high byte) changes only in the DMA cycle that writes a byte, which does have a TPA.
After each byte the display shows **the address of the byte just loaded**: 0000 after the first, 0001 after the
second. This is from the data sheet and the Popular Electronics ELF article, to be confirmed on the card when it is
built. Before the first byte after a reset, R0 is 0000, so the idle cycles are at R0 - 1 = FFFF: the right two digits
read FF, and the left two keep whatever they last showed, as no TPA has come since. (The OUT digits and bit LEDs do not show loaded bytes: only an `OUT`
changes them.)

## 7. Toggling a program in: RUN, LOAD and INPUT

![Four steps of loading bytes with RUN/RESET, LOAD and INPUT, and the address display after each](images/io-panel-load.svg)

This is how a COSMAC ELF owner loaded programs in 1976, and the IO panel does it the same way:

1. **RUN/RESET** to RESET, **LOAD** on. The 1802 is in LOAD mode, waiting, with R0 = 0000.
2. Set the eight data toggles to the byte, and press **INPUT**. The byte is written at the next address.
3. Repeat for each byte.
4. **LOAD** off, **RUN/RESET** to RUN. The program runs from 0000.

(It runs from RAM, and not from the boot ROM, because LOAD mode set CPU Rev D's LOADED flag: [CPU card Rev D: an
introduction](cpu-card-rev-d-intro.md), section 7.)

**The two switches** simply ground bus lines: **SW10** at RESET grounds `-RESET`, **SW11** at LOAD grounds `-PAUSE`
(lever up is RUN and up is LOAD). The card watches the two lines too: LOAD_L = NAND(RESET_H, PAUSE_H) (U6C), and LOAD_H
(an inverter of U4) is high in LOAD mode, whichever card made it.

**The INPUT button, SW9,** grounds INPUT_RC; R1 (10k) and C1 (470 nF), about 5 ms, smooth its bounce, and a Schmitt
inverter of U4 turns it into a clean INPUT_H, high while pressed. INPUT_H does two jobs:

- **Outside LOAD mode, it is a flag.** U9A, an open-drain gate, pulls EFOUT low while it is pressed, and **JP3 INPUT
  EF** puts EFOUT on `-EF1`, `-EF2`, `-EF3` or `-EF`: as set, `-EF1`. A program tests the button with `B1`
  ("branch if EF1", taken while it is pressed) and waits for it with a `BN1` that branches to itself until it is.
  That is how the ELF's INPUT button worked too.
- **In LOAD mode, it loads one byte.** That needs a small circuit, because the 1802 is fast and a finger is slow.

**Loading one byte, step by step.** Three flip-flops do it: **REQ** (U10A, "a byte is waiting"), **ACK** (U10B, "the
byte was written") and **DRIVE** (U11A, "keep the toggles on the bus").

| Step | What happens | Why |
|---|---|---|
| 1 | INPUT pressed: INPUT_H rises and clocks REQ. Its D input is LOAD_H, so REQ = 1 only in LOAD mode. | a press outside LOAD mode loads nothing |
| 2 | REQ presets DRIVE: DRVL_L goes low (U9D, only in LOAD mode), so the 244 may drive, whenever `-MRD` is high. | the toggles must be on the bus for the write |
| 3 | `-DMAIN` = NAND(REQ, SC0) (U9B, open drain) goes low: the DMA request. | |
| 4 | The 1802 takes it. Its next cycle is a DMA cycle, and **SC0 goes low as it starts**: `-DMAIN` lets go. | the 1802 samples its DMA input at clock 7 of every cycle, this one too; still asking then would load the byte twice |
| 5 | In the DMA cycle `-MRD` is high, so the 244 drives the toggles; the 1802 puts R0 on the address lines; `-MRW` pulses and memory writes the byte. R0 counts up. | |
| 6 | `-MRW` rising clocks ACK (its D input is REQ, so ACK = 1). Through D1, ACK holds REQ's clear low: REQ = 0. | one byte per request |
| 7 | The next idle cycle's `-MRD` falls and clears DRIVE: the toggles leave the bus. | the idle cycles read memory, which must have the data lines |
| 8 | ACK stays set while the button is held (its clear is INPUT_H), so REQ stays clear. Release the button: ACK clears, and the next press loads the next byte. | holding the button loads one byte, not hundreds |

**Two details.** First, a flip-flop can come up in either state at power-on; REQ at 1 would put the toggles on the bus
in every memory write. So REQ's clear, REQCLR_L, is held low whenever the machine is not in LOAD mode (U9C), and
DRIVE reaches the 244 only through U9D, again only in LOAD mode (2026-11-25). Second, the card as first drawn cleared
its request at the end of the write, after clock 7, and would have loaded every byte twice; this was found reading the
1802 data sheet (2026-11-22), and the request now ends on SC0.

## 8. The two RESET controls

The card has two controls named RESET, and they do different things (Ken kept both names, 2026-11-23):

| Control | Pulls | What starts afterwards |
|---|---|---|
| **RUN/RESET toggle** (SW10) at RESET | `-RESET` | what ran before: a loaded program, or HBIOS |
| **RESET button** (SW12) | `-RESET` and `-DMAIN` together | HBIOS (but the button does nothing in LOAD or PAUSE) |

The button puts +5 V on BTN_H (R4 holds it low otherwise). Two open-drain gates, U23A and U23B, then pull `-RESET`
and `-DMAIN` low together, **but only while `-PAUSE` is high**. That pair, with `-PAUSE` high, is a **boot reset**:
the CPU card clears its LOADED flag and starts in the ROM. While LOAD is on (or the machine is in PAUSE), the button does
nothing, because there a low `-DMAIN` would be a DMA request. It has no debounce of its own: the CPU card holds `-RESET` low for 150 ms after
the last release anyway.

## 9. The clock

![The DS12885 with its crystal and battery, and the two steps of reading the hour: OUT 6 with 04, then INP 7](images/io-panel-clock.svg)

**U13**, a DS12885+, is a real-time clock: seconds to years, plus 114 bytes of RAM, kept running on a CR2032 coin cell
(BT1) when the machine is off. **Y1**, a 32.768 kHz watch crystal, is its timebase. Its 128 registers are reached
through two ports: write the register number to the **address port** (6, as set), then read or write the **data
port** (7).

The strobes come from three NOR gates of U12 and one NAND of U6:

```
OSTB_L  = NAND(MRD_H, TPB)          U6D: low during TPB of every memory read, an OUT's included
RTC_AS  = NOR(RTCA_L, OSTB_L)       U12A: an OUT to the address port: latch the register number
RTC_WR  = NOR(RTCD_L, OSTB_L)       U12B: an OUT to the data port: write
RTC_RD  = NOR(RTCD_L, MRD_H)        U12D: the data port with -MRD high: an INP 7, read
```

(OSTB_L pulses in every instruction fetch too; only an `OUT` also selects a port, so only then does RTC_AS or
RTC_WR go high. RTCA_L and RTCD_L are the address and data ports' lines, from JP4. The chip is used in its "Intel" timing, with
separate read and write strobes; RTC_WR and RTC_RD reach it inverted, through U12C and U5C.)

**JP4**'s last row (row 7, marked INT on the board) puts the clock's interrupt output on `-INT`; as set it is open. **JP5 RTC RAM CLR**, a two-pin
header, clears the 114 bytes of RAM if shorted while the chip is on its battery (Ken chose a jumper, 2026-11-18, so
that nothing clears it by accident).

HBIOS v1.0.8 has a driver for it (`f_gettod` at F815, `f_settod` at F818); it has run only in the emulator, and is
not burned yet. The 2026 machine's ROM will be the VIDEO-G HBIOS, which is built on v1.0.8 and has the same clock
driver. Elf/OS 5's `date` command reads and sets the clock through it there.

## 10. The serial port

![The byte 83 written to port 6 as eight bits: bit 7 picks the serial port, bits 2-0 its register; U22 latches them and selects the 16C550 or the DS12885](images/io-panel-select.svg)

**U20**, a 16C550 UART (the serial chip of the PC's COM ports), sends and receives bytes as RS-232 serial data. **X1**
is its own 1.8432 MHz oscillator. The 16C550 divides it by 16 and then by a divisor that software writes: 1,843,200 /
16 / 12 = 9600 baud with a divisor of 12. **U21**, a MAX232, turns its 5 V logic
levels into RS-232's plus and minus voltages, for **J2**, a DE-9 socket on the card's left side.

**It shares the clock's two ports.** The 16C550 has 8 registers; the clock uses register numbers 00-7F. So bit 7 of the
byte written to port 6 picks the chip: **U22**, a 74HCT573, latches D7 (and D0-D2) on the same strobe as the clock's
address (RTC_AS). Its output SEL_UART is **high for the serial port and low for the clock**: it drives the UART's
chip-select (active high) and the clock's (active low). So `OUT 6` with `80`-`87` selects UART register 0-7, and port 7
then reads or writes it. HBIOS's clock driver writes register numbers below 80 and is unchanged by this. The select
cannot be read back, so a program should write it before each use of port 7.

**The UART's read strobe is not the clock's**, and the reason is a fine point of the 1802's timing. In an `OUT`, the
1802 puts the port number on N0-N2 at the start of the cycle but brings `-MRD` low only 1.5 clocks later. For that
moment, "port 7 and `-MRD` high" looks like an `INP 7`. The clock chip does not mind a brief false read; a 16C550 does,
because reading its receive register takes the received character away. So the UART's read strobe comes from
flip-flop U11B instead: held off by RTC_RD while there is no read, and set by `-MRW` falling. `-MRW` falls only when
memory is written, which in an I/O cycle means an `INP`. The UART is read only in a real `INP 7`.

**JP6** chooses which DE-9 pin sends: shunts on 1-3 and 2-4 send on pin 2 (for a straight cable to a PC), on 3-5 and
4-6 on pin 3. The silkscreen draws both settings. **JP7**, fitted, puts the UART's interrupt on `-INT` through U23C, an open-drain gate (open as set).
The modem control inputs are tied off. HBIOS has no driver for the serial port yet.

## 11. Q, PWR, and the front panel header

**LED9 Q** lights while the 1802's Q output is high (it sinks into U5B, a NAND used as an inverter). **LED10 PWR** is
power.

**J3 FRONT PANEL**, a keyed 50-pin header right at the top edge (as the card stands), beside the hex displays, carries what a front
panel needs: the address display's sixteen lines, the output port's eight, the toggle lines (so the front panel's
toggles reach the input port), the Q and ROM LED drives, the INPUT signal, and the bus lines `-RESET`, `-PAUSE` and
`-DMAIN` (for its RUN, LOAD and RESET switches). ROM_LED_L, for the front panel's ROM LED, is `-VMA` inverted (U23D,
open drain). The CPU card holds `-VMA` **high** while its ROM is answering, so ROM_LED_L is then low and sinks the
front panel's ROM LED: the LED is lit while the ROM answers. The pin by pin map is on the front panel's page.

## 12. Programming it, on one page

| To | Do |
|---|---|
| show a byte on the LEDs and OUT digits | `OUT 4` |
| read the toggles | `INP 4` |
| wait for the INPUT button | a `BN1` that branches to itself; `B1` is taken while it is pressed |
| read a clock register r (00-7F) | `OUT 6` with r, then `INP 7` |
| write a clock register | `OUT 6` with r, then `OUT 7` with the value |
| read or write UART register n | `OUT 6` with 80 + n, then `INP 7` or `OUT 7` |
| boot HBIOS (not in LOAD or PAUSE) | press RESET |

## 13. The bus positions the card uses

Checked against the netlist. The card drives the data lines through U3 (the toggles), and through the clock and the
UART in an `INP` from their data port; otherwise it only pulls open-collector lines.

| Positions | Lines | This card |
|---|---|---|
| 1, 30 | ground, +5 V | power |
| 2, 3, 7 | N0, N1, N2 | read: the port number |
| 4 | `-RESET` | pulled by SW10 and the RESET button; read (LOAD_H; the UART's reset) |
| 5 | `-VMA` | read: the ROM LED |
| 6, 31, 32, 33 | `-EF`, `-EF1`, `-EF2`, `-EF3` | one pulled by the INPUT button, by JP3 (as set, `-EF1`) |
| 8 | `-INT` | pulled by the clock and the UART, if JP4's last row and JP7 are fitted (open as set) |
| 9-16 | A7-A0 | read: the address display |
| 17, 18 | `-MRW`, `-MRD` | read |
| 19, 20 | TPB, TPA | read |
| 21 | Q | read: the Q LED |
| 22-29 | D7-D0 | read by the output latch, the clock and the UART; driven by the toggles, the clock and the UART |
| 34 | `-DMAIN` | pulled: the load request, the RESET button |
| 35 | SC0 | read: the end of the load request |
| 36 | `-PAUSE` | pulled by SW11 LOAD; read |

## 14. What is known, and what is not

- **Ordered at JLCPCB on 2026-12-02, not built** (`hardware/FABRICATED.md`; four layers). It needs the bus board Rev
  D and CPU Rev D.
- **Tested in the emulator**, from the card's own netlist: `python3 -m s5emu --hw --cpu-rev D --panel A`. The tests
  (`software/s5emu/tests/test_hw.py`, class `IOPanel`) cover the ports and jumpers, one byte per press (and the two
  bytes of the circuit as first drawn), both resets, the address display, the clock with HBIOS v1.0.8, and a program
  that echoes the serial line. The flip-flops are started at 0, 1 and unknown (`tests/test_power_up.py`).
- **From the data sheet, not yet seen:** the address display in LOAD mode showing the byte just loaded.
- **Not proven on hardware:** all of it.
- **Software not written yet:** a serial-port driver in HBIOS. The VIDEO-G HBIOS (on v1.0.8, with the clock driver)
  is not burned.

## Where to read more

- [IO panel card: theory of operation](io-panel.md): every part, every gate, and the tests.
- `hardware/io-panel/kicad/rev-a/DESIGN.md`: the design notes, including "Programming the card: ports, flags and
  registers" and "The strobes against a 16550's limits".
- [CPU card Rev D: an introduction](cpu-card-rev-d-intro.md): the modes, the boot reset and the LOADED flag.
- [The System-5 bus](bus.md): the 36 positions, and "Loading".
