---
hide:
  - toc
---

<!-- Author: Claude (Anthropic) for Ken Rother, 2026. The visitor home page of the System-5 website (stage.py copies
     it to index.md). Every fact here comes from the elf repository: README.md, docs/manual/, hardware/FABRICATED.md. -->

# System-5 — an RCA 1802 card computer

**System-5 is the RCA 1802 computer I built in 2004–05 to run Mike Riley's ELF/OS.** It is a card system: a
passive backplane carries a 30-pin bus, and each function is a card plugged into it. The bus is the one I defined
for my wire-wrapped System-4 (1979–82), so old wire-wrap cards and new PCB cards could share the backplane while the
machine was rebuilt one card at a time. All the 2005 boards were designed in Eagle 4.x.

In 2026 the designs came back to life: the surviving boards converted to KiCad and proven against their schematics, a manual
written from the netlists, an emulator that runs the real ROM, and two new boards made, both live and running: the
memory card now in the machine (Rev E), and a bus driver card (Rev B) that brought the old cards up on the bench. Since
November 2026 System-5 runs Mike's later operating system, Elf/OS 5.1.1, in place of the ELF/OS 0.2.6 it was built
for. The next machine is being designed too: a 36-pin bus
with a new CPU card, a front-panel IO card and a new video card ([below](#next-the-36-pin-machine)).

I'm Ken Rother. I designed and built System-5. Claude, Anthropic's AI, has been directly involved in converting the
boards, the manual, the emulator and this site.

[:material-github: Source on GitHub](https://github.com/ksr/System-5){ .md-button .md-button--primary }

## At a glance

| | |
|---|---|
| **CPU** | CDP1802, about 1.76 MHz, 4.5 µs per machine cycle |
| **Bus** | 30 pins, kept from System-4: D0–D7, multiplexed A0–A7, TPA/TPB, -MRD/-MRW, N0–N2, Q, -EF, -INT, -VMA |
| **Memory** | 28K of RAM (0000–6FFF), EPROM 8000–EFFF on the memory card, a 4K boot ROM (HBIOS) at F000 on the CPU card |
| **Display** | a 64 × 16 text screen from the 6845 card (BYTE, May 1979), composite video |
| **Keyboard** | PS/2, through a PAK-VI decoder and a PIC16F84 into a CDP1852 port |
| **Disk** | a CompactFlash card in an 8-bit IDE interface (Mike Riley's design) |
| **Software** | HBIOS: my video and keyboard code on Mike Riley's BIOS, and his monitor with commands I added (help, boot, a disassembler, Q on and off). Mike's later operating system, Elf/OS 5.1.1 (build 229), booted from the CF card |

## The cards

<div class="grid cards" markdown>

-   ![CPU card Rev A](hardware/cpu/eagle/rev-a/photos/2026-10-07-front-1.jpg)

    **[CPU](docs/manual/cpu-card.md)** — the 1802, its clock, reset and run control, and the 4K boot EPROM
    (Rev A, reworked, in the machine).

-   ![Memory card Rev E (MEM3-E)](hardware/memory/kicad/rev-e/photos/2026-11-15-front-1.jpg)

    **[Memory](docs/manual/memory-card.md)** — 32K RAM and 32K EPROM sockets, every 4K block set by a jumper
    (Rev E, in the machine since 2026-10-31).

-   ![6845 video card Rev B](hardware/video-6845/eagle/rev-b/photos/2026-10-07-front-1.jpg)

    **[6845 video](docs/manual/video-6845-card.md)** — the 64 × 16 text display from BYTE, May 1979 (Rev B, the
    working card).

-   ![IO card Rev A](hardware/io-1861-keyboard/eagle/rev-a/photos/2026-10-07-front-1.jpg)

    **[IO](docs/manual/io-card.md)** — the PS/2 keyboard port, and a CDP1861 graphics chip that was never used
    (Rev A).

-   ![The 2009 backplane, bare](hardware/bus/eagle/rev-2009/photos/2026-10-26-silkscreen-side.jpg)

    **[Backplane and bus](docs/manual/bus.md)** — the 30-pin bus on the 2009 backplane: six 36-pin slots.

-   ![Bus driver card Rev B (BUSDRV-B)](hardware/bus-driver/kicad/rev-b/photos/2026-11-15-front-1.jpg)

    **[Bus driver](docs/manual/bus-driver-card.md)** — runs bus cycles from an Arduino Nano in place of the CPU, to
    bring up the other cards (Rev B, new in 2026, in use).

-   ![IDE / CF card Rev A with a CompactFlash adapter, March 2005](hardware/ide-cf/eagle/rev-a/photos/2005-03-front-1.jpg)

    **[IDE / CF](docs/manual/ide-cf-card.md)** — holds the disk: a CompactFlash card in an adapter (Rev A, photo of
    March 2005).

</div>

Which revisions were made, ordered or only drawn: [Boards fabricated](hardware/FABRICATED.md).

## Next: the 36-pin machine

The six spare pins of the 36-pin slots are being given jobs: the three extra 1802 flags (-EF1 to -EF3), -PAUSE and
-DMAIN for front-panel control, and SC0 to show instruction fetches ([the 36-pin extension](docs/manual/bus.md)).
New cards for it, all drawn in KiCad. Six were ordered on 2026-12-02 (the backplane Rev D, CPU Rev D, the IO panel, the
front panel, the 6845 Rev B-Clean-Keyboard and the bus driver Rev C); the backplane and the bus driver first ran on
2026-12-16. VIDEO-G is held, not ordered. The pictures are still KiCad renders:

<div class="grid cards" markdown>

-   ![Backplane Rev D, KiCad render](hardware/bus/kicad/rev-d/s5bus-d-populated-render-top.png)

    **[Backplane Rev D](hardware/bus/kicad/rev-d/notes.md)** — eight 36-pin slots, a barrel jack for a 7-15 V
    adapter, reverse-polarity protection and a 5 V switching regulator, or screw terminals for an external 5 V supply,
    a jumper to pick the source and a power switch.

-   ![CPU Rev D, KiCad render](hardware/cpu/kicad/rev-d/cpu-rev-d-populated-render-top.png)

    **[CPU Rev D](docs/manual/cpu-card-rev-d.md)** — just the 1802 and its 4K boot EPROM, at 2 MHz or from an
    external clock; a load-then-run flag, with an LED to show it, so a program toggled in runs from RAM.

-   ![IO panel, KiCad render](hardware/io-panel/kicad/rev-a/io-panel-rev-a-populated-render-top.png)

    **[IO panel](docs/manual/io-panel.md)** — the ELF-style front panel: eight toggles, eight LEDs, six
    TIL311 hex displays (the data byte and the bus address), Q, INPUT, RUN and LOAD, a battery-backed real-time
    clock and a serial port (a 16C550 with a DE-9 socket). The emulator already runs a program toggled in through it.

-   ![Front panel, KiCad render](hardware/front-panel/kicad/rev-a/front-panel-rev-a-populated-render-top.png)
    ![Front panel, the back with its ribbon connector, KiCad render](hardware/front-panel/kicad/rev-a/front-panel-rev-a-populated-render-bottom.png)

    **[Front panel](docs/manual/front-panel.md)** — the same controls and displays on a board that
    mounts as the front of a case, joined to the IO panel by one ribbon cable: six hex displays, bit and status LEDs,
    toggles, and a RESET button that boots the EPROM.

-   ![VIDEO-G TEXT board, KiCad render](hardware/video-g/kicad/text-1.0/video-g-text-populated-render-top.png){ width="48%" } ![VIDEO-G GFX board, KiCad render](hardware/video-g/kicad/gfx-1.0/video-g-gfx-populated-render-top.png){ width="48%" }

    **[VIDEO-G](docs/manual/video-g-text-card.md)** — the next video card, two boards joined by a ribbon cable: TEXT, a 6845
    text display of 64 × 25 (or 64 × 31 on an IBM 5151) with a PS/2 keyboard, and GFX, graphics of 512 × 200 or 512 × 256 with a PS/2
    mouse. Everything is memory-mapped; it takes the place of the 6845 card and of the IO card's keyboard.

-   ![6845 video Rev B-Clean-Keyboard, KiCad render](hardware/video-6845/kicad/rev-b-clean-keyboard/video-6845-rev-b-clean-keyboard-populated-render-top.png)

    **[6845 video Rev B-Clean-Keyboard](docs/manual/video-6845-kbd-card.md)** — the 2005 6845 card's text display,
    cleaned up, with a PS/2 keyboard read the way VIDEO-G's is, on the 36-pin bus: the console on one card. The other
    choice of video card for the new machine; never fitted together with VIDEO-G.

-   ![Bus driver Rev C, KiCad render](hardware/bus-driver/kicad/rev-c/busdrv-c-populated-render-top.png)

    **[Bus driver Rev C](hardware/bus-driver/kicad/rev-c/DESIGN.md)** — the bench driver for all 36 lines, to pause,
    step and load the machine with the CPU card in place; its firmware is written and tried in the simulator, not yet
    run on a card (`embedded/bus-driver/README.md`).

</div>

## Where to start

- **[The system and how it works](docs/manual/system.md)** — the cards, a bus cycle, the memory and I/O maps, how
  the machine starts.
- **[Programmer's guide](docs/manual/programmers-guide.md)** — the devices, the monitor, BIOS calls, ELF/OS.
- **[The manual as PDFs](docs/manual/README.md)** — the system, the bus and every card, also as one book.
- **[Build rules](hardware/BUILD-RULES.md)** — what every System-5 board follows, and the exceptions.
