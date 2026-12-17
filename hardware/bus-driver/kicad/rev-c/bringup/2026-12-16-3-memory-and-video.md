# Bring-up report: all

2026-12-16 22:07

## B1 bus driver, bus power, bus master: PASS

    bus driver: Note: bus power on, MONITOR mode / s5-bus-driver blocks-1 io-2 clk-1 2026-10-31
    bus=on mode=MONITOR
    bus driver is bus master

## B2 control lines idle: PASS

    D=FF A=00 TPA=0 TPB=0 -MRD=1 -MRW=1 -VMA=1 Q=0 N=0 -RESET=1 -INT=1 -EF=1 SP=0

## A1 combined address map, both cards: WARN

    EPROM blocks reading FF (blank or not fitted): D000 E000
    block  expected found (block 7 = the 6845 card)
    0000  RAM      RAM
    1000  RAM      RAM
    2000  RAM      RAM
    3000  RAM      RAM
    4000  RAM      RAM
    5000  RAM      RAM
    6000  RAM      RAM
    7000  RAM      RAM
    8000  ROM      ROM
    9000  ROM      ROM
    A000  ROM      ROM
    B000  ROM      ROM
    C000  ROM      ROM
    D000  ROM      nothing
    E000  ROM      nothing
    F000  nothing  nothing

## A2 memory and video RAM independent: PASS

    alternating writes to 0123 (memory) and 7123 (video): read 33 and 63

## A3 6845 still answers alone at 7800: PASS

    cursor registers R14 (6 bits) and R15 written through 7800/7801 and read back, switching registers each time
    R14/R15 hold their values: the CRTC's E (TPB), CS, R/W and RS paths all work
    and it repeats through 7800-7FFF, as drawn (RS = A0)

## M2 data lines (RAM): PASS

    tested at 0010 with walking ones, walking zeros, 00 FF 55 AA
    all 8 data lines go both ways

## M3 address lines (RAM): PASS

    base 0000; address bits tested: A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 A10 A11 A12 A13 A14
    every tested address bit selects a different byte

## M4 RAM test (quick): PASS

    quick test: 3 x 64 bytes in each RAM block, address pattern, 55, AA (--full tests every byte)

## M5 EPROM read: PASS

    8000-80FF  sum 75B3  first bytes 30 05 C0 80 60 F8 FF A2
    9000-90FF  sum 7FFE  first bytes 01 A9 F8 05 B9 D9 E3 04
    A000-A0FF  sum 80B1  first bytes 87 76 A7 2E 8E CA 16 C2
    B000-B0FF  sum 4A48  first bytes 8F 73 9F 73 88 73 98 73
    C000-C0FF  sum 87BD  first bytes 73 9C 73 8A 73 9A 73 8D
    D000-D0FF  sum FF00  blank (all FF)
    E000-E0FF  sum FF00  blank (all FF)
    (the first 256 bytes of each block; --full, --rom or --save-rom read all 4K)

## M6 chip-select LEDs: LOOK

    LED1 = +5 V, always on.
    LED2 (IC1 62256 RAM): reading 0000 for 3 s now - LED2 should glow, the other chip LEDs stay dark
    LED5 (IC5 27256 EPROM): reading 8000 for 3 s now - LED5 should glow, the other chip LEDs stay dark
    check by eye: did each chip's LED glow while it was read, and only then? (run with --interactive to answer here)

