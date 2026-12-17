# System-5: the system and how it works

System-5 is an RCA 1802 computer, designed in 2004–05 to run Mike Riley's ELF/OS.
It is a card system: a passive backplane carries a 30-pin bus, and each function is a card plugged into it.
The bus is the one defined for the wire-wrapped System-4 (1979–82), so old wire-wrap cards and new PCB cards could share the backplane while the system was rebuilt a card at a time.

This document is the overview: the cards, how a bus cycle flows through them, the memory and I/O maps, and how the machine starts.
The bus itself is in [bus.md](bus.md); each card has its own chapter; programming is in [programmers-guide.md](programmers-guide.md).

## The cards

| Card | Revision in the machine | What it does | Chapter |
|---|---|---|---|
| Backplane | the 2009 PCB: six 36-pin slots, no regulator (System-4's was Vero board) | the 30-pin bus (plus -EF1-3, -DMAIN, SC0 and -PAUSE on the 36-pin slots: [bus.md](bus.md), "The 36-pin extension"), power | [bus.md](bus.md) |
| CPU | Rev A, reworked | CDP1802, clock, reset and run control, the high-address latch, the 4K boot EPROM and its remap, -VMA | [cpu-card.md](cpu-card.md) |
| Memory | Rev E (MEM3-E), built 2026-10-31 | 32K RAM + 32K EPROM sockets; each 4K block can be RAM, EPROM or empty | [memory-card.md](memory-card.md) |
| 6845 video | Rev B | 64 × 16 text display from BYTE (May 1979): dual-port video RAM at 7000, CRTC at 7800, composite out | [video-6845-card.md](video-6845-card.md) |
| IO (1861 + keyboard) | Rev A | PS/2 keyboard through a PAK-VI decoder and a PIC16F84 into a CDP1852 port; a CDP1861 graphics chip (not used) | [io-card.md](io-card.md) |
| IDE/CF | Rev A | Mike Riley's 8-bit IDE interface: a CompactFlash card in an IDE adapter holds ELF/OS | [ide-cf-card.md](ide-cf-card.md) |
| Bus driver | Rev B (BUSDRV-B), working since 2026-10-30; plugged in for tests | test card: an Arduino Nano runs bus cycles in place of the CPU, to bring up the other cards, or steps the CPU's clock and traces it | [bus-driver-card.md](bus-driver-card.md) |
| Breadboard prototype, front panel | Rev A design only (2005) / Rev A drawn 2026-11-22, ordered 2026-12-02, not built | | [other-cards.md](other-cards.md), [front-panel.md](front-panel.md) |

Which revisions were ordered, built or only drawn is recorded in `hardware/FABRICATED.md`.

## The 2026 machine: settings for the next order

The tables above and below describe the machine as it runs today (2005 cards on the 2009 backplane). The next order builds a different machine on the bus Rev D. This section is the one place that gives its settings. (2026-12-02: the bus Rev D, CPU Rev D, the IO panel, the front panel, the 6845 Rev B-Clean-Keyboard and BUSDRV-C were ordered that day (the bus Rev D and BUSDRV-C are built and first ran on 2026-12-16); VIDEO-G TEXT and GFX are held, not ordered, so the 6845 Rev B-Clean-Keyboard is the video card this machine will first be built with.) Each card's own chapter explains its jumpers; where a chapter gives a different "as set" position, this table is the one to build to. (Written 2026-11-28 after the independent design review, which found no single list and five files that disagreed on CPU Rev D's flags.)

**The cards:** backplane Rev D; CPU Rev D; memory Rev E (MEM3-E, the built card); IDE/CF Rev A (the built card); the IO panel Rev A, with or without the front panel Rev A on its ribbon; and **one** video card: either VIDEO-G (TEXT and GFX) or the 6845 card Rev B-Clean-Keyboard, **never both** (both sit in block 7 and both have the key at 7802).

**The EPROM: the VIDEO-G HBIOS** (`firmware/hbios/video-g`, 4096 bytes, a 2732 in the CPU card at F000). Both video cards read the keyboard at 7802 and its ready flag at 7804, bit 0. The machine's own HBIOS (v1.0.6 today, v1.0.8 with the IO panel's clock driver) reads the keyboard on port 1 and waits on EF3, where nothing in the 2026 machine answers: it would show the screen but take no key. The VIDEO-G HBIOS has v1.0.8's clock driver and disk fix; it has run only in the emulator and is not burned yet.

| Card | Jumper | Setting | Why |
|---|---|---|---|
| Backplane Rev D | JP1 5V SOURCE | REG (1-2) with an adapter on J9; EXT (2-3) with a 5 V supply on J10 | one shunt, so the two can never be joined |
| CPU Rev D | JP1 CLK | INT | 2 MHz from the card's oscillator; EXT only with the bus driver's clock on J2 |
| CPU Rev D | JP2-JP5 (EF1-EF4) | **straight across**: EF1 = -EF1, EF2 = -EF2, EF3 = -EF3, EF4 = -EF | Ken, 2026-10-30. The 2005 IO card, whose keyboard flag reaches only -EF, would need EF3 = -EF instead; it is not in this machine |
| Memory Rev E | block jumpers | `RRRRRRR-EEEEEEE-`, as built | RAM 0000-6FFF, EPROM 8000-EFFF; block 7 left to the video card, block F to the CPU card's EPROM |
| IDE/CF Rev A | SV1, SV2 | port 2 (register select), port 3 (data), as built | what every HBIOS and Elf/OS expects |
| IO panel | JP1 IN PORT, JP2 OUT PORT | port 4 | the toggles and the data displays |
| IO panel | JP3 INPUT EF | -EF1 | INPUT on EF1 (`B1` while pressed) |
| IO panel | JP4 RTC + UART | ports 6 / 7; the IRQ row open | not 2/3, which are the IDE card's; the HBIOS clock driver uses 6 / 7 |
| IO panel | JP5 RTC RAM CLR | open | a shunt clears the clock's 114 bytes while the power is off |
| IO panel | JP6 TX/RX | 1-3 and 2-4 (the card sends on pin 2) | a straight cable to a PC |
| IO panel | JP7 UART INT | open | no interrupt-driven serial code yet |
| VIDEO-G TEXT | SV1 ADDRESS BLOCK | one shunt on the A15 pair: 7000 | where HBIOS expects the screen |
| VIDEO-G TEXT | JP1 MONITOR | 1-2 or open: NTSC 64 × 25 (open: RN3's 10k holds MONITOR low into IC8, a 74HCT244); 2-3 for the IBM 5151, 64 × 31 (the VIDEO-G HBIOS since 2026-12-01; not until it is burned: the TEXT chapter's warning) | |
| VIDEO-G TEXT | JP2 VSYNC | + for a TV-rate monitor; - for the 5151 | the DE-9's pin 9 |
| VIDEO-G TEXT | JP3 KBD FLAG | **-EF3** | with the CPU straight across, KEY-READY is then EF3, as on the 2005 machine, for a program that tests a flag: GBASIC reads keys only through EF3, so with any other setting it takes no key. The HBIOS polls 7804 and needs no flag line. Ken, 2026-11-28: "EF3, as on the 2005" |
| 6845 Rev B-Clean-Keyboard | SV1 ADDRESS BLOCK | one shunt on A15 (pins 1-2): 7000 | as Rev B |
| 6845 Rev B-Clean-Keyboard | JP1 KBD FLAG | **-EF3** | as VIDEO-G's JP3 |

**The flags, then:** EF1 the IO panel's INPUT, EF2 free, EF3 the keyboard's KEY-READY, EF4 (-EF) free. **Ports:** 2 and 3 the IDE card, 4 the IO panel, 6 and 7 the clock and the serial port; 1 and 5 free. **Memory:** 0000-6FFF RAM, 7000-7FFF the video card, 8000-EFFF EPROM on the memory card, F000-FFFF the HBIOS.

**Slots.** The order of cards along the bus is free but for these:

- **VIDEO-G's TEXT and GFX in neighbouring slots**, joined by the 40-way ribbon round their side edge.
- **The tallest card in slot 8**, the only slot with 27.6 mm above the board where the others have 21.3 mm. The IO panel's toggles, socketed TIL311s and front-panel header are the likely tallest; their heights are not yet measured against the slot spacing.
- The IDE card's cable and the video card's front-edge jacks need their own room in a case.

**Power.** The bus Rev D's regulator (TRACO TSR 3-2450N) gives 3 A. Estimated from the chips on each board (the independent review, 2026-11-28; TIL311 from TI's sheet, the HD6845 from Hitachi's, the rest from typical figures):

| Card | Typical | Worst case |
|---|---|---|
| CPU Rev D | 0.08 A | 0.24 A |
| Memory Rev E | 0.09 A | 0.24 A |
| IDE/CF Rev A, with its CF card | 0.11 A | 0.23 A |
| IO panel, with its six TIL311s | 0.70 A | 1.19 A |
| Front panel, without displays | 0.05 A | 0.06 A |
| VIDEO-G TEXT | 0.52 A | 1.14 A |
| VIDEO-G GFX | 0.12 A | 0.27 A |
| **The machine, with VIDEO-G** | **about 1.7 A** | **about 3.4 A** |
| *or, in place of VIDEO-G:* 6845 Rev B-Clean-Keyboard | 0.6 A | 0.95 A |
| **The machine, with the 6845 keyboard card** | **about 1.7 A** | **about 2.9 A** |

The two video cards are the two choices for the one video slot; each machine total is for the card it names. Each adds a PS/2 keyboard on its own +5 V (through a 0.5 A fuse): a typical keyboard takes 0.05-0.1 A more, which the totals leave out. The worst case is every chip at its data-sheet maximum at once, which a real machine does not reach; the typical figure is about half the regulator. Two rules follow:

- **Fit one set of displays, never both.** The front panel's six TIL311s take about 0.6 A more typical and about 1.1 A more worst case (the table's totals with one set and with both), through the IO panel's +5V tracks and its ribbon header: about 2.3 A typical and 4.4 A worst case in all, and the IO panel's own displays would see less than their 4.5 V minimum. An IO panel used with a front panel leaves its own displays (and SW1-SW8) out.
- **Measure the current at bring-up**, card by card as each goes in, before the machine is left running. Above about 2.5 A, power the bus from a 5 V supply rather than the regulator, and see [bus-board-rev-d.md](bus-board-rev-d.md) for what then carries the current (the JP1 shunt and the power switch).

## Block diagram

```
                       +----------------------------------------------------------------+
   crystal ─┐          |                     the 30-pin System-5 bus                    |
            v          |  +5V GND  D0-D7  A0-A7  TPA TPB  -MRD -MRW  -VMA  N0-N2  Q     |
   +-------------+     |  -EF  -INT  -RESET                                             |
   |  CPU card   |<===>+----+-----------+---------------+---------------+-------------+-+
   | 1802, boot  |          |           |               |               |             |
   | EPROM, -VMA |     +---------+ +-----------+   +-----------+   +-----------+  +-----------+
   +------+------+     | memory  | | 6845      |   | IO card   |   | IDE/CF    |  | bus       |
          |            | 32K RAM | | video RAM |   | keyboard  |   | 8-bit IDE |  | driver    |
          | SV3 ribbon | 32K ROM | | 7000-7FFF |   | port, 1861|   | ports 2/3 |  | (test)    |
          +----------->+---------+ +-----+-----+   +-----+-----+   +-----+-----+  +-----------+
           (1861 clock, DMA, SC0/1,      |               |               |
            EF lines: CPU <-> IO card)   composite       PS/2           CF card in an
                                         video           keyboard        IDE adapter
```

The CPU card and the IO card are also joined by a ribbon (CPU SV3 to IO SV3) that carries the 1861's clock, DMA request, state code and flags. Those signals are not on the bus.

## A bus cycle

The 1802 multiplexes its address: it puts the high byte on A0–A7 first, then the low byte. Every card that needs the high byte latches it itself.

1. **High address.** The 1802 drives A8–A15 on its A0–A7 pins and raises **TPA**. The CPU card latches it (IC1, the high-address latch) for its own decode; the memory card (CD4042s) and the 6845 card (74LS373) latch it too.
2. **Low address.** TPA falls; the 1802 drives A0–A7.
3. **-VMA.** The CPU card drives **-VMA** low when the address belongs to the bus, and high while its own boot EPROM is answering. Memory cards and the 6845 card decode only while -VMA is low.
4. **Read or write.** For a read, **-MRD** goes low early in the cycle and the selected chip drives D0–D7. For a write, the 1802 drives D0–D7 and pulses **-MRW** late in the cycle.
5. **TPB** marks the end of the cycle. The 6845 uses it as its E clock; the I/O cards use it to time their strobes.

I/O instructions add the **N0–N2** lines: `OUT n` and `INP n` put n on N0–N2 for the execute cycle. An I/O card decodes N with a 74LS138, takes the direction from -MRD (an `OUT` is a memory read: the byte goes from memory to the port; an `INP` writes the port's byte into memory), and times its strobe with TPA and TPB.

Timing figures are in [bus.md](bus.md) and `hardware/TIMING-REVIEW.md`.

## Memory map

As the machine is set up (CPU card SV2 = H, SV4 = bank 7, SV5 = Boot/REMAP; memory card Rev E jumpers `RRRRRRR-EEEEEEE-`; 6845 SV1 = block 7):

| Address | What answers | Notes |
|---|---|---|
| 0000–6FFF | memory card RAM (IC1) | 28K. ELF/OS and its programs live here; the stack starts at 00FF in the monitor |
| 7000–77FF | 6845 card: video RAM (IDT7134, bus port) | 64 × 16 = 1024 characters at 7000–73FF; HBIOS keeps its cursor position in 77FE–77FF |
| 7800–7FFF | 6845 card: the CRTC | 7800 = address register, 7801 = data register; repeats every 2 bytes through 7FFF |
| 8000–EFFF | memory card EPROM (IC5) | 28K. Since 2026-11-15 Mike Riley's Elf/OS v5 installer, which formats the CF card at once when run (`@8000`); before that the ELF/OS 0.2.6 install ROM (`../private-resources/elf/firmware/elfos-install-rom`) |
| F000–FFFF | CPU card boot EPROM (2732) | HBIOS: the System-5 video and keyboard code (F000–F2FF) and Mike Riley's BIOS (F300–FFFF, entry table at FF00) |

After a reset, until the first access with A15 high, the CPU card's EPROM answers at **every** address (that is how the 1802, which starts at 0000, reaches the boot code); see "Starting up" below.

**The memory card in the machine is Rev E (MEM3-E)**, built and brought up on 2026-10-31. It decodes by jumper and leaves block 7000 to the 6845 card and block F000 to the CPU card's boot EPROM, so every address has one driver. The bus driver's tests found its RAM good over all of 0000–6FFF and its EPROM reading back correctly over all of 8000–EFFF (`hardware/memory/kicad/rev-e/bringup/README.md`). The reworked Rev B card it replaced is described in [memory-card.md](memory-card.md).

## I/O map

| Port (N) | `OUT n` | `INP n` | Card |
|---|---|---|---|
| 1 | — | keyboard: the last character | IO card (SV2 = port 1); the character-ready flag is EF3 |
| 2 | IDE register select | — | IDE card (SV1 = port 2) |
| 3 | IDE register write | IDE register read | IDE card (SV2 = port 3) |
| 4 | (1861 DISPLAY OFF, if SV6 is fitted) | (1861 DISPLAY ON, if SV6 is fitted) | IO card: SV6 is empty on the built card |
| 5–7 | free | free | |

| Flag | Source |
|---|---|
| Q | the 1802's Q output: on the bus, and the CPU card's Q LED |
| EF3 | the bus -EF line (CPU card JP1, row 3): the keyboard's character-ready flag (IO card SV1 2-3) |
| EF1, EF2, EF4 | not connected on the built card (JP2–JP4 empty); they can carry the front panel, the 1861 and the keyboard flag over the ribbons |
| -INT | the bus -INT line: only the 1861 can drive it |

## Starting up

1. **Power on.** The CPU card's CM1232 (U1) holds -RESET low, then releases it; a 74LS123 one-shot then pulses -RUN, so the 1802 leaves reset and runs (the 1802's CLEAR and WAIT lines are driven by two 74LS20 set/reset latches; see [cpu-card.md](cpu-card.md)).
2. **The boot map.** -RESET has cleared the CPU card's boot flip-flop. While it is clear, the 4K boot EPROM answers every memory read (A0–A11 select the byte) and -VMA is held high, so no bus card answers. The 1802 starts at 0000 and so runs the EPROM's first bytes.
3. **The jump.** HBIOS's first instructions (`boot:` at F000) load R0.1 with F0 (`LDI high boot` / `PHI R0`). R0 is the program counter, so the next fetch is from F0xx: the first access with A15 high. On the reworked card that rising A15 clocks the flip-flop set. From then on the EPROM answers only in its 4K window (F000–FFFF) and -VMA is low everywhere else: the bus cards appear.
4. **The video.** HBIOS loads the 6845's 16 registers from `vtable` (BYTE's 16 × 64 timing), clears the screen to spaces, stores the cursor position, and jumps to Mike Riley's monitor.
5. **The monitor.** It sets up the stack (R2 = 00FF) and the standard call and return routines (SCRT), and prompts. `@FF00` boots ELF/OS from the CF card.

## Where the details are

- The bus: [bus.md](bus.md).
- Each card: its chapter here, its KiCad project under `hardware/<card>/kicad/<rev>/` and its README.
- Timing: `hardware/TIMING-REVIEW.md` (the 1802's bus timing against every card).
- Software: [programmers-guide.md](programmers-guide.md); HBIOS source in `firmware/hbios/v1.0.4/`.
- The emulator, which runs the cards from their netlists: `software/s5emu/` (`python3 -m s5emu --hw`).
- Bringing up a card without the CPU: `software/busdrv/BRINGUP.md`.
