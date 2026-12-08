# 6845 video card Rev B-Clean-Keyboard: theory of operation

This card is the 2005 6845 video card (Rev B, [video-6845-card.md](video-6845-card.md)) with a PS/2 keyboard added, so that one card is the whole console: the text display as Rev B makes it, and the keyboard section of VIDEO-G TEXT ([video-g-text-card.md](video-g-text-card.md)), read the same way. It takes the place of the 2005 IO card's keyboard path (PAK-VI, PIC16F84, CDP1852).

- Board status: **ordered at JLCPCB on 2026-12-02** (Y61-2000765A, 5 pcs), **not built yet** (`hardware/FABRICATED.md`). Four layers since 2026-11-28 (GND and VCC planes inside), 190.5 × 106.565 mm. `pcb-check --layers 4 --tests` at `d188b00` (2026-11-29): no failures, 0 warnings; `pcb-check --archive` on the files sent, at `b625978`: the same (`order-2026-12-02-revB-Clean-Keyboard/`). Its own base, Rev B-Clean, is not ordered (Ken, 2026-11-20: "no version with keyboard only").
- KiCad: `hardware/video-6845/kicad/rev-b-clean-keyboard/`, made by `gen/build.sh` from Rev B-Clean's files each run (`MASTER`). The full record, with every decision and check, is that folder's `README.md`. The redrawn schematic is `schematic/` there, and in the book `pdf/system5-schematics.pdf`.
- **Never fitted together with VIDEO-G** (Ken, 2026-11-20): both answer in block 7 and both have the key at 7802.

## What changed from Rev B

| | Rev B (2005, in the machine) | Rev B-Clean-Keyboard |
|---|---|---|
| Bus connector | 30 pins | **36 pins** (J1): the 30 where they were, then -EF1, -EF2, -EF3, -DMAIN, SC0, -PAUSE. Needs the bus Rev D |
| The 6845 | answers all of 7800–7FFF; read and write | **7800 / 7801**, repeated every 8 addresses to 7BFF only; **write-only** |
| Keyboard | none (the IO card's) | **PS/2**: the key at **7802**, the status at **7804**, KEY-READY also on a bus flag line chosen by **JP1** |
| Video | RCA on a side edge | **RCA at the front edge**, under the PS/2 jack |
| Power LED | in Rev B's own corner | in the front corner, as on the other new cards |
| Supply | 0.25 mm tracks | **GND and VCC planes** (four layers, 2026-11-28) |
| Copper | | **routed afresh on four layers** (2026-11-28), every part where it stood; the card-support strips clear |

The video circuit itself is Rev B's, gate for gate: the 9 MHz dot clock divided by 6 (IC8, a 74LS163), the dual-port IDT7134 text RAM, the 2732 character generator, the 74LS166 shifter, the reverse-video XORs and the 7416 output drivers. [video-6845-card.md](video-6845-card.md) explains them. The one circuit change from Rev B in that part is that the light-pen input (IC3 pin 3, open on Rev B) is on ground.

## The memory map (block 7)

SV1 ADDRESS BLOCK is Rev B's: one shunt on the A15 pair (pins 1–2) puts the card at 7000.

| Address | Read | Write |
|---|---|---|
| 7000–77FF | the text RAM | the text RAM |
| 7800 / 7801 | nothing (FF on the bus Rev D, whose pull-ups hold D0–D7 high) | the 6845's address register / data register |
| 7802 | **the key**; the read clears KEY-READY at TPB | nothing |
| 7804 | **status**: bit 0 KEY-READY, bit 2 VSYNC, bit 3 DE, bit 7 = 1, the rest 0 | nothing |
| 7806, 7C00–7FFF | nothing (VIDEO-G has its mouse, Y register and graphics window there) | nothing |

7800–7807 repeat every 8 addresses through 7BFF. The key and the status are where VIDEO-G TEXT has them, with the same bits, so **the VIDEO-G HBIOS (`firmware/hbios/video-g`) runs on this card as it is**: it polls 7804 bit 0 and reads 7802. Its 6845 table (64 × 25, eight scan lines a row, a 1.5 MHz character clock) fits Rev B's hardware too: 9 MHz divided by 6 is 1.5 MHz, and Rev B's character ROM has eight lines a character. **The machine's own HBIOS v1.0.x shows the video but waits for keys on port 1, where nothing answers**: with this card, the CPU card's EPROM must hold the VIDEO-G HBIOS ([system.md](system.md), "The 2026 machine").

## The decode

IC2 (74LS373) latches A8–A15 on TPA and IC4 (74LS85) compares A12–A15 with SV1 while -VMA is low, as on Rev B. Rev B's IC5 then picked the upper half of the block (A11 = 1) as the 6845's chip select. On this card that net is **-UPPER** and goes to one new decoder:

- **IC15** (74HCT138), enabled by -UPPER and A10 low, picks by A1–A2 one of: the 6845 (7800/7801), the key (7802/7803), the status (7804/7805). Its 6845 output goes on to IC3's -CS along the rest of Rev B's old track.
- **IC16** (74HCT32) makes the two read enables from those outputs and -MRD, and the key read strobe at TPB.
- **IC17** (74HCT00) inverts TPB and -RESET and makes KEY-READY's clear.
- **IC20** (74HCT244) puts the status byte on D0–D7 at 7804.

IC15 sees A1–A2 while they still carry the high address byte, early in each cycle. For the addresses the software uses (7800–7807) that early choice is the 6845, whose E is still low, and KEY-READY is cleared only at TPB, so nothing happens early. A read in 7A00–7BFF can briefly enable the key latch inside the card's own block: no other card answers there, so nothing fights.

## The 6845 is write-only

Rev B wires the 6845's R/W to -MRW and its E to TPB. That has two faults (`hardware/TIMING-REVIEW.md`, T2): -MRW rises before TPB falls, so every register write ends as a read, with the 6845 and the 1802 both driving the data bus; and the 6845 drives the bus at TPB of a cycle with no memory access when that address is in R(X). Ken, 2026-11-24: "Write-only". On this card:

- **R/W (IC3 pin 22) is on ground.** The 6845 is never read, so it never drives the bus.
- **E (pin 23) is CRTE = NOT -MRW**, made by IC18A, the spare half of the KEY-READY 74HCT74 used as an inverter (-CLR on ground, -MRW on -PRE, Q is E). E is high for the whole write strobe, two clocks, and at no other time.

So **any grade of 6845 does, also with CPU Rev D at 2 MHz**: from the netlist at 2 MHz, worst case, E's width has 406 ns to spare on a 1 MHz part (`python3 -m s5emu.timing --crtc B-Clean-Keyboard 2`). (The independent review of 2026-11-28 notes that the Motorola MC6845's clock-high minimum of 200 ns is close to the 222 ns the 74LS163 gives; the HD6845 on the parts list has room.) The registers that can no longer be read (R14–R17, cursor and light pen) are read by nothing in System-5's software: not HBIOS, GBASIC or Elf/OS.

## The keyboard

The section is VIDEO-G TEXT's, part for part and pin for pin (`gen/keyboard.py`), so the ATmega runs the same sketch, `embedded/video-g-ps2`, in keyboard mode (PD7 open).

1. **IC21**, an ATmega328P with the Arduino Uno bootloader (Y1, 16 MHz), reads the keyboard on J3 (clock and data pulled up by R8, R9, 4.7k; the keyboard's +5 V through F1, a 0.5 A PTC fuse).
2. It puts each key's code on MD0–MD7 and pulses **LDDATA**, which clocks the code into **IC19** (74HCT374, the key latch) and sets **KEY-READY** (IC18B, half a 74HCT74).
3. KEY-READY is status bit 0. Through **IC22** (a second 7416, open collector) it also pulls one bus flag line low, chosen by **JP1 KBD FLAG**.
4. A read of 7802 puts the latched key on the bus and clears KEY-READY at TPB. -RESET clears it too, and IC22's other gate holds the ATmega in reset while the bus -RESET is low. The firmware loads the next key no sooner than 1 ms after a clear.

Codes are as the 2005 PAK-VI keyboard sent them: ASCII, with Enter 0D, Backspace 08, Esc 1B. `embedded/video-g-ps2/README.md` has the table.

## Jumpers and connectors

| Item | Where | What |
|---|---|---|
| J1 BUS | bus edge | 36 positions, counted from GND ([bus.md](bus.md)); pads 1–30 are Rev B's 30-pin card's |
| SV1 ADDRESS BLOCK | as on Rev B | one shunt on A15 (pins 1–2): the card at 7000 |
| JP1 KBD FLAG | top edge as drawn, by J1's new pins | 2 × 4: one shunt puts KEY-READY on **-EF1, -EF2, -EF3 or -EF**, or none; **set to -EF3** (Ken, 2026-11-28: "EF3, as on the 2005"), which CPU Rev D, straight across, takes to EF3. The VIDEO-G HBIOS does not use it (it polls 7804); a program that tests a flag does |
| J2 | front edge | composite video (an RCA jack; the silkscreen reads `COMPOSITE VIDEO`) |
| J3 | front edge, above J2 | PS/2 keyboard (Mini-DIN-6, Same Sky MD-60SM) |
| J4 FTDI | bottom edge as drawn, under IC9 (moved 29.5 mm toward the bus on 2026-11-29, clear of IC22) | the ATmega's bootloader: pin 1 GND at the bus end, marked `BLK`, `TX`, `RX` and `DTR` at pins 1, 4, 5 and 6 |
| LED1 PWR | front corner | power |

The 36-pin connector is for the bus Rev D, whose slots have the six extra positions and pull-ups on -EF1 to -EF3. With a 30-pin header fitted on pads 1–30 instead, the card would be a 30-pin card with its flag on -EF only (R11 pulls -EF up on the card); that has not been tried.

## Building it

As Rev B-Clean (`hardware/video-6845/kicad/rev-b-clean/README.md`: IC8 a 74LS163, the character EPROM, every bypass capacitor fitted), and:

- Burn the ATmega328P with the Uno bootloader and load `embedded/video-g-ps2` through J4 with an FTDI cable.
- Burn the VIDEO-G HBIOS (`firmware/hbios/video-g`, 4096 bytes) into the CPU card's 2732.
- IC3: any grade of 6845 (the HD6845 on the parts list, or an HD68B45).
- Parts list: `video-6845-rev-b-clean-keyboard-bom.csv`; the board at full size: `-1to1.pdf`.

## Layout

The keyboard section fills the 49.5 mm added at the front edge, in two columns of gates and latches beside the ATmega. IC15, the decoder, lies in the strip along the top edge, 20 mm from the two Rev B pins it serves. The two jacks are together at the front edge (Ken: "it is messy to have keyboard and video connector on different edges"), and the power LED is in the front corner, where the other new cards have theirs. Since 2026-11-28 the card has four layers (Ken: "reroute on 4 layers", "Full re-route"): F.Cu and B.Cu signals, a GND plane and a VCC plane inside, and every track routed afresh from the netlist with every part where it stood. Until then Rev B's 2005 copper was kept and locked and the keyboard section routed round it, which put new copper in the card-support strips along the top and bottom edges; on four layers both strips are clear on every layer. The bus lines run shorter than they did (TPB 155 mm with 1 via, -MRD 160 mm with none, E 80 mm), with 64 vias on the whole board where there were 245 (66 since J4's three nets were routed again on 2026-11-29).

## Testing

- `software/s5emu/tests/test_hw_videokbd.py`: the card alone from its netlist, cycle by cycle (what answers at each address, the key and KEY-READY, each setting of JP1), and the whole machine on both emulators with the VIDEO-G HBIOS: the monitor on 25 rows, keys typed on this card, the IO panel, and Elf/OS 5.1.1. On the hardware emulator (CPU Rev D, memory, IDE, the IO panel and this card, each from its netlist) the bus log stays empty.
- `software/s5emu/tests/test_hw_crtcbus.py`: the 6845 inside a machine cycle; the two faults of Rev B are caught on the card as first drawn and pass here.
- `python3 -m s5emu --video kbd --hw --cpu-rev D --panel A` runs it.
- Nothing of it has run on hardware yet: the card, the ATmega firmware and the VIDEO-G HBIOS are untried outside the emulator. The composite video's track now runs 138.4 mm to the front edge (one via, over the GND plane); at a 9 MHz dot rate that should not show, but it is the first thing to look at on a built card.
