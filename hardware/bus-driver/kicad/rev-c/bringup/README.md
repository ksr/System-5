# BUSDRV-C and the bus Rev D: first bring-up (2026-12-16)

The first run of the 36-pin bus driver and of the bus Rev D, at Ken's bench, from the Mac Mini. In the bus: BUSDRV-C,
the memory card MEM3-E and the built 6845 card Rev B. No CPU card. The Nano ran the firmware of 2026-10-31
(`s5-bus-driver blocks-1 io-2 clk-1 2026-10-31`), the one BUSDRV-B has used since October; the current sketch is not
loaded yet.

**All three cards work in the bus Rev D.**

| What | Result | Report |
|---|---|---|
| First run | every step failed: U1 was an MCP23**S**17 | `2026-12-16-1-video-with-a-wrong-u1.md` |
| Bus driver, U1 an MCP23017 | 00, 55, AA and FF driven on A0-A7 and on D0-D7 read back right | |
| 6845 Rev B alone in the bus | V1-V5 pass; Ken saw the test screen on the monitor | `2026-12-16-2-video.md` |
| Memory and 6845 together | map, RAM quick test, EPROM, the two not disturbing each other: pass | `2026-12-16-3-memory-and-video.md` |

## The wrong chip

U1 was fitted with an MCP23S17, the SPI version: the same package and supply pins, but it does not speak I2C. The
firmware reads FF from a chip that does not answer, so the sign is exact:

- **D0-D6 and A0-A6, U1's fourteen lines, read 1 whatever is driven; D7 and A7, which are U2's, follow.**
- Every step of every plan then fails, and the plan's hints point at the card under test, which is not at fault.

An MCP23017 in its place put it right. The MCP23S17s belong to the P32W shorts tester.

Before this, the wiring was compared from the two board files: U1 and U2 of BUSDRV-B and BUSDRV-C are on the same bus
lines, pin for pin.

## What the bus Rev D showed

With nothing driven and the expanders' own pull-ups off: D0-D7, `-MRD`, `-MRW`, `-VMA`, `-RESET`, `-INT` and `-EF`
rest high, TPA, TPB and N0-N2 low. That is what RN1-RN4 are there for. On the 2009 backplane the same card reads D = 00
and `-RESET`, `-INT` and `-EF` low.

## The EPROM in MEM3-E's IC5

It is the Elf/OS v5 install ROM (`eosinst1-system5.bin`, in private-resources), not the image recorded in October: the
first 256 bytes of each 4K block, 8000 to EFFF, are that file's. D000 and E000 read blank because the image is blank
there, so the plan's warning about them is no fault.

## Again on 2026-12-17

The same three cards in the bus Rev D, BUSDRV-C on the Nano's same firmware (`2026-10-31`), from the Mac Mini, with Ken
at the bench ("only merm-e and old vid pcb in systen", "the new tester card is in"). **Both cards behave as on
2026-12-16.**

| What | Result | Report |
|---|---|---|
| 6845 Rev B (MEM3-E in too) | V2-V5 pass; V1 names MEM3-E's blocks, as it must with it in; Ken: "Screen looks right" | `2026-12-17-1-video.md` |
| Memory and 6845 together | map as on 2026-12-16 (D000, E000 blank in the image), RAMs independent, the 6845 at 7800 alone: pass; A4-A6 fail with no IDE card in | `2026-12-17-2-memory-and-video.md` |
| MEM3-E (6845 in too) | data and address lines, RAM quick test, EPROM read (the same sums as 2026-12-16): pass; M1 names the 6845's 7000; LEDs not watched | `2026-12-17-3-memory.md` |

## Not tested yet

- U3 and its lines: `-EF1` to `-EF3`, `-PAUSE`, `-DMAIN`, SC0, the DEBUG header, SPARE5-11, CLK OUT. They need the
  current sketch (`clk-2 ext-1 mode-2 load-1 probe-1 walk-1`).
- Shorts between bus lines (`bringup.py shorts`, the same sketch), and the slots the cards were not in.
- Every byte of the RAM, and the whole EPROM: the quick test checks 192 bytes in each 4K block.
- MEM3-E's chip LEDs: the test lit LED2 and then LED5 for three seconds each; whether they glowed was not noted.
