# Bring-up report: all

2026-12-17 20:50

## B1 bus driver, bus power, bus master: PASS

    bus driver: Note: bus power on, MONITOR mode / s5-bus-driver blocks-1 io-2 clk-1 2026-10-31
    bus=on mode=MONITOR
    bus driver is bus master

## B2 control lines idle: PASS

    D=FF A=00 TPA=0 TPB=0 -MRD=1 -MRW=1 -VMA=1 Q=0 N=0 -RESET=1 -INT=1 -EF=1 SP=0

## A1 combined address map: WARN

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

## A3 CRTC not double-mapped: PASS

    cursor registers R14 (6 bits) and R15 written through 7800/7801 and read back, switching registers each time
    R14/R15 hold their values: the CRTC's E (TPB), CS, R/W and RS paths all work
    and it repeats through 7800-7FFF, as drawn (RS = A0)

## A4 CF drive status: FAIL

    register select OUT 2, data port 3 (IDE card SV1 / SV2)
    status register: FF (BSY DRDY DF DSC DRQ CORR IDX ERR)
    status reads FF: nothing drives the data lines
    ERR is set (from power-up or the last command)

- Nothing answers: is the CF card in the adapter, the adapter powered (its power lead), the 40-way ribbon pin 1 to pin 1? Then the IDE card: SV1 on port 2, SV2 on port 3, the 74LS138 (IC4) on N0-N2.

## A5 CF card ignores memory traffic: FAIL

    CF register 3 = 5A, then 48 memory and video writes, then INP 3 without reselecting: FF
    memory cycles disturbed the CF card's register latch or the register

- The IDE card must ignore memory cycles (N = 0): check the 74LS138 (IC4) enables and the latch strobe.

## A6 IDENTIFY DEVICE: WARN

    model    ÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿ
    serial   ÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿÿ
    firmware ÿÿÿÿÿÿÿÿ
    LBA sectors 4294967295 (2199023.3 MB); CHS 65535/65535/65535
    DRQ still set after 512 bytes: the card had more data than expected


## Notes (written after the run)

- No IDE card was in the bus. The `all` plan includes it, so A4-A6 read FF from nothing: not a fault of these cards.
- A1's D000 and E000 read blank because the install ROM image is blank there (README, "The EPROM in MEM3-E's IC5").
- The memory card's own steps are in `2026-12-17-3-memory.md`.
