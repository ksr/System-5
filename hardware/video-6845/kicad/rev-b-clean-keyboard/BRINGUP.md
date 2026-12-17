# Bringing up the 6845 video Rev B-Clean-Keyboard, in four stages (2026-12-17)

Ken, 2026-12-17: "I would bring up plans for new sys5 video/keyboard card. The new 36 pin bus tester is built.
1) Dual port ram access 2) 6845 access 3) Live Video 4)keyboard. So develop a list of chips and jumpers to be added at
each stage". The Product Manager drafted the list from `reports/netlist.net`, and Ken said "Yes, send to ELF" to having
it written in here, with the missing bus-tester steps added to `software/busdrv/bringup.py`. Every chip, pin and net
below was checked against `reports/netlist.net` (the netlist of the board ordered on 2026-12-02); what changed from
the draft is listed at the end.

**The card's chips are all in sockets** (the parts list, `video-6845-rev-b-clean-keyboard-bom.csv`, gives every IC a
socket footprint). So the card is soldered complete, without its chips, and the chips go in stage by stage. Each stage
adds only chips, and the bus driver's test for that stage runs only what those chips can pass:

```bash
python3 bringup.py video --video-rev B-Clean-Keyboard --video-stage N
```

(from `software/busdrv`; add `--interactive` for the steps that need someone at the monitor or the keyboard, and
`--report stageN.md` to keep a record).

## The bench

- **The bus Rev D** (`hardware/bus/kicad/rev-d`), with **BUSDRV-C** and this card in it (both on the bench since
  2026-12-16: `hardware/bus-driver/kicad/rev-c/bringup/README.md`), **and no CPU card**: the bus driver runs every bus cycle itself and refuses the bus while a CPU runs. A 36-pin card
  does not fit the 2009 backplane (its +5V would meet D2), so both cards need the bus Rev D. Its pull-ups also matter
  here: an undriven read of D0-D7 is FF, and -EF1 to -EF3 rest high.
- **Take the built 6845 Rev B out:** both cards answer at 7000.
- **The bus driver's firmware.** The sketch on the card since 2026-12-16 (of 2026-10-31) runs every step here but
  `shorts` in stage 0, which needs `walk-1` in the banner. It does not know U3, so it sees -EF only, not -EF1 to -EF3:
  in stage 4, either load the current sketch, or set JP1 on 7-8 (-EF) and run with `--kbd-flag -EF` to see the flag,
  then put the shunt back on 5-6.
- Stage 3 on: a composite monitor on J2. Stage 4: a PS/2 keyboard on J3; an FTDI cable (5 V) on J4 if wanted.
- **No power-on reset on this bench:** the CPU card makes it, and the CPU card is out. The steps that need a reset
  (V7, K1, K3) pull -RESET low from the bus driver themselves.

## Stage 0: the bare card (no chips)

| | |
|---|---|
| **Fit** | every part that is not a chip: the bypass capacitors (C1-C7, C9-C23, C27 0.1 uF; C8 10 uF, + as marked), C24 0.1 uF (DTR's, for the ATmega's reset), C25 / C26 22 pF, the resistors, RN1, Q1 9 MHz, Y1 16 MHz, F1, LED1, J1-J4, JP1, SV1 headers |
| **Jumpers** | none yet |
| **Test** | Power on: **LED1 lights**. Then `python3 bringup.py shorts` (needs the current sketch): no two bus lines move together, none is stuck |
| **A failure points at** | LED1 dark: +5V on J1 pin 1 / GND pin 30, R1 (470), the LED turned round. A short: the plan names the two lines and where they are neighbours (J1's pads, the 36 pins 2.54 mm apart, are the likeliest place) |

## Stage 1: dual-port RAM access

| | |
|---|---|
| **Chips** | **IC1** IDT7134 (the dual-port RAM), **IC2** 74LS373 (latches A8-A15 off the bus's A0-A7 on TPA, J1 pin 11), **IC4** 74LS85 (A12-A15 against SV1; its A=B input is NOT -VMA), **IC5** 74LS00 (gate A: -UPPER = NAND(match, A11), the select of the upper half; gate B: the RAM's -CER = NAND(match, NOT A11)), **IC6** 74LS04 (F: NOT -VMA into IC4 pin 3; E: NOT A11 into IC5 pin 5; A-C: the 9 MHz oscillator with Q1, R2, R3, and DOTCLOCK) |
| **Jumpers** | **SV1: one shunt on pins 1-2** (A15 compared with 0, A12-A14 with 1 by RN1: block 7, 7000-77FF) |
| **Test** | `--video-stage 1`: V1 (the card answers at 7000 and in no other block), V2 data lines, V3 address lines A0-A10, V4 all 2K |
| **A failure points at** | V1: SV1, IC4 against the latched A12-A15 (IC2, on TPA), -VMA through IC6F. V2: the RAM's right port I/O0R-I/O7R (pins 25-32) straight to J1's D0-D7. V3: A0-A7 straight from J1, A8-A10 from IC2 (A11R is on ground: the CPU sees 2K) |

IC6 starts the 9 MHz oscillator here. With IC8 and IC11 still out its DOTCLOCK goes nowhere; that does no harm. The
RAM's left port (the 6845's side) is always reading, its addresses floating until the 6845 is in: harmless, as it only
reads.

## Stage 2: 6845 access, and the status register

| | |
|---|---|
| **Chips** | **IC3** 6845 (any grade: its E is the whole -MRW strobe), **IC8** 74LS163 (the ÷6: CRTCCLOCK, 1.5 MHz, on its pin 12; IC5 gate C, pin 8, clears it at six), **IC15** 74HCT138 (with -UPPER low and A10 low it picks by A1-A2: 7800 the 6845's CS, 7802 the key, 7804 the status), **IC18** 74HCT74 (A: CRTE, the 6845's E = NOT -MRW; B: KEY-READY), **IC16** 74HCT32 (-RDKEY and -RDSTAT, the read enables; KRDT, the key read at TPB), **IC17** 74HCT00 (NOT TPB; RESETH = NOT -RESET; KCLR, KEY-READY's clear), **IC20** 74HCT244 (the status at 7804) |
| **Jumpers** | no new one |
| **Test** | `--video-stage 2`: V5 (nothing drives a read of 7800 / 7801: the 6845 is write-only) and **V7**: -RESET pulsed, 7802 read once, the 6845 loaded with HBIOS v1.0.4's table, then 7804 read 200 times |
| **V7 must see** | bit 7 always 1; bits 1, 4, 5, 6 always 0; **bit 2 (VSYNC) and bit 3 (DE) both changing**; bit 0 (KEY-READY) 0 |
| **A failure points at** | All FF: IC20 does not answer: its enables are -RDSTAT from IC16 pin 6; IC15 needs -UPPER (IC5 pin 3) and A10 low. A fixed bit wrong: that data line. VSYNC or DE standing still: the 6845 is not counting or did not take the table: its CLK (pin 21) from IC8 pin 12; its E (pin 23) from IC18 pin 5; CS (pin 25) from IC15 pin 15; R/W (pin 22) on ground; RESET (pin 2) high. A scope on its pins 39 (HSYNC) and 40 (VSYNC) tells which. KEY-READY set: IC18B's clear (pin 13) from IC17 pin 11 |

**Why IC16, IC17 and IC20 come in now.** The status register is the only way the bus driver can see the 6845 work,
since the 6845 is write-only. IC20's two enables come only from IC16: without IC16 they would float, and a '244 with
floating CMOS enables can drive the data bus at any time. IC18 is needed for the 6845's E, and its other half's
inputs need driving too: its clear (KCLR) comes only from IC17, and IC17's KRDT input only from IC16. Its clock,
LDDATA, needs nothing: R10 holds it high until the ATmega is in. Without IC16, IC17 and IC20, check the 6845 with a
scope on its pins 39 and 40 instead.

## Stage 3: live video

| | |
|---|---|
| **Chips** | **IC10** and **IC7** 74LS174 (the character code, VDATA0-6, latched on CHARCLOCK into the EPROM's A3-A9), **IC12** 2732 (the character EPROM: `firmware/char-rom-fonts/goodfont`, 1K, burned at 000; A10 and A11 are on ground, so only the first 1K is used), **IC11** 74LS166 (the dot shift register, on DOTCLOCK), **IC9** 74LS175 (the pipeline delay for DE, the cursor and reverse video), **IC13** 74LS86 (the cursor XOR VDATA7: reverse video; the dots XOR that), **IC14** 7416 (video and the two syncs onto J2, through R5 and R6) |
| **Jumpers** | no new one |
| **Test** | `--video-stage 3 --interactive`: V6 writes HBIOS v1.0.4's table and a test screen (border, title, the character set with lower case, reverse video, digits, the cursor on the bottom row); you say what the monitor shows |
| **A failure points at** | No picture or no sync: IC14 (pins 3-6 the syncs, 1-2 the dots), J2, R5 / R6. Rolling: the crystal (the table assumes 9 MHz ÷ 6). Layout right, characters wrong: IC12 (`goodfont`, the right way round in its socket), IC10 / IC7. No reverse video or no cursor: IC13, IC9 |

The composite video runs 138 mm to the front edge on this board (README, "Decided, and what is left to look at"): the
first thing to look at if the picture is soft or rings.

## Stage 4: the keyboard

| | |
|---|---|
| **Chips** | **IC21** ATmega328P with `embedded/video-g-ps2` (keyboard mode) and the Uno's Optiboot, **IC19** 74HCT374 (the key latch, read at 7802), **IC22** 7416 (pin 9 -> 8: KEY-READY pulls the line JP1 picks; pin 13 -> 12: the bus -RESET holds the ATmega's reset, MRST) |
| **Programming IC21** | The card has **no ISP header**: program the chip before fitting it, on the T48 (`embedded/video-g-ps2/README.md`: the sketch with Optiboot, `video-g-ps2.ino.with_bootloader.hex`, and the Uno's fuses: lfuse FF, hfuse DE, efuse FD, for the 16 MHz crystal). Those T48 commands have not yet been run on a chip. With Optiboot in, later uploads go through the FTDI cable on J4 |
| **Jumpers** | **JP1 KBD FLAG**: one shunt. **5-6 (-EF3)** is Ken's setting (2026-11-28: "EF3, as on the 2005"), the one CPU Rev D, its EF blocks straight across, reads as EF3. With CPU Rev A use **7-8 (-EF)**: its JP1 row 3 takes the bus -EF to EF3. BUSDRV-C sees all four lines, so any setting can be tested; say which with `--kbd-flag` (default -EF3) |
| **Connect** | the PS/2 keyboard on J3. FTDI on J4 is optional: **J4 pin 3 (VCC) is not connected**, so the card is powered from the bus only, and opening the port resets the ATmega through DTR |
| **Test** | `--video-stage 4 --interactive`. **K1**: after -RESET and 2 s, KEY-READY 0 and all four flag lines high. **K2**: press a key: 7804 bit 0 rises, the JP1 line goes low and only that one; 7802 gives the code (`a` 61, `A` 41, Enter 0D) and the read clears KEY-READY and the flag. **K3**: -RESET held low for 3 s while a key is pressed: that key must be lost (the ATmega was held in reset); let go, and a new key must arrive (the ATmega started again) |
| **Also** | the FTDI console at 38400 8N1 shows `video-g-ps2 2026-11-01: keyboard mode (TEXT), ...` at every start; most keyboards flash their three LEDs when the ATmega resets them |
| **A failure points at** | No key: IC21 (programmed? its fuses? Y1), its reset MRST (R7, IC22 pin 12 not low), the keyboard's clock and data (IC21 pins 4 and 6, R8 / R9), its +5V through F1. The key reads FF: IC19's -OE, -RDKEY from IC16 pin 3. KEY-READY stays set after the read: KRDT (IC16 pin 8) and KCLR (IC17 pins 9-13). The flag on another line, or none: JP1. The flag never low: IC22 pin 8. The key pressed in reset arrives later: IC22 pins 13 -> 12 (MRST) |

After stage 4 the card is complete. With CPU Rev D in place of the bus driver it needs the VIDEO-G HBIOS in the CPU
card's EPROM (`firmware/hbios/video-g`), which polls 7804 and reads 7802 (README, "The map").

## The simulator

Every stage runs on the simulated backplane too (`--sim`, BUSDRV-C with `--busdrv C`): the card from this netlist with
only that stage's chips in their sockets, the keyboard section played on the nets its gates make
(`software/busdrv/backplane.py`, `KbdBusCard`), VSYNC and DE counted from the 6845's registers, the ATmega held in
reset by -RESET and started again in 1.5 s. Faults for the tests: `vempty:IC20` (a chip of this card left out),
`kbdflag:-EF2` (JP1 not as `--kbd-flag` says). `software/busdrv/test_videokbd_stages.py` runs each stage and eight
faults. The simulator shows the plan is consistent with the netlist; it does not show the card works.

```bash
python3 bringup.py --sim --busdrv C video --video-rev B-Clean-Keyboard --video-stage 4
```

## What changed from the Product Manager's draft (2026-12-17)

Every chip and jumper of the draft is as the netlist has it. Added or made more exact here:

1. **Stage 2, why IC16 and IC20 come in:** the main reason is that IC20's enables are made by IC16 (-RDSTAT, pin 6):
   without IC16 a fitted IC20 has floating enables. The draft gave the IC18B / KRDT reason only, which is also right.
2. **Stage 2, the status byte:** bits 1, 4, 5 and 6 read 0 as well (IC20's inputs on ground), so V7 checks them.
3. **Stage 2, bit 0 after reset:** with the CPU card out nothing resets the card at power-on, so KEY-READY can come up
   set: V7 pulls -RESET low first (and reads 7802, which clears it too, even without IC19).
4. **Stage 1:** IC6 also runs the 9 MHz oscillator (the draft said so) and makes DOTCLOCK; nothing takes it until
   stages 2 and 3.
5. **Stage 3:** IC12 uses only its first 1K (A10, A11 on ground): `goodfont` burned at 000.
6. **Stage 4, JP1:** BUSDRV-C reads all four flag lines, so the tester needs no particular setting; 5-6 is
   recommended because it is the card's setting for CPU Rev D, so it need not move afterwards.
7. **Stage 0:** the PM's LED1 and `shorts`; listed here with the passive parts that go on first.
