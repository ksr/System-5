# Bring-up report: video

2026-12-16 21:54

## B1 bus driver, bus power, bus master: PASS

    bus driver: Note: bus power on, MONITOR mode / s5-bus-driver blocks-1 io-2 clk-1 2026-10-31
    bus=on mode=MONITOR
    bus driver is bus master

## B2 control lines idle: PASS

    D=FF A=7F TPA=0 TPB=0 -MRD=1 -MRW=1 -VMA=1 Q=0 N=0 -RESET=1 -INT=1 -EF=1 SP=0

## V1 address decode (block 7 only): FAIL

    0000: unstable answers (only the 6845 card should be in the backplane)
    1000: unstable answers (only the 6845 card should be in the backplane)
    2000: unstable answers (only the 6845 card should be in the backplane)
    3000: unstable answers (only the 6845 card should be in the backplane)
    4000: unstable answers (only the 6845 card should be in the backplane)
    5000: unstable answers (only the 6845 card should be in the backplane)
    6000: unstable answers (only the 6845 card should be in the backplane)
    8000: ROM answers (only the 6845 card should be in the backplane)
    9000: ROM answers (only the 6845 card should be in the backplane)
    A000: ROM answers (only the 6845 card should be in the backplane)
    B000: ROM answers (only the 6845 card should be in the backplane)
    C000: ROM answers (only the 6845 card should be in the backplane)
    D000: ROM answers (only the 6845 card should be in the backplane)
    E000: ROM answers (only the 6845 card should be in the backplane)
    F000: ROM answers (only the 6845 card should be in the backplane)
    7000 (video RAM): unstable
    no video RAM at 7000

- Another card is in the backplane, or the 6845 card decodes a second block: check SV1 (one jumper).

- The card does not answer in its block: SV1 jumper (1-2 = block 7), the 74LS85 compare (IC4) against the latched A12-A15 (74LS373 IC2, latched on TPA), and -VMA: the compare only matches while -VMA is low.

## V2 video RAM data lines: FAIL

    tested at 7010 with walking ones, walking zeros, 00 FF 55 AA
    bits that will not go low: D0 D1 D2 D3 D4 D5 D6

- A data line fault on the 6845 card (IDT7134 right port): the bus connector pin and its solder joint, the chip's I/O pin, and a short to the next line (bits that fail together are often neighbours). If every card shows the same bit, suspect the backplane or the bus driver's own data line.

## V3 video RAM address lines: SKIP

    skipped: too few working data lines to tell 12 addresses apart (fix the data lines first)

## V4 video RAM, all 2K: FAIL

    address pattern: 2032 bad bytes, first 7000 wrote 70 read 7F
    55: 2048 bad bytes, first 7000 wrote 55 read 7F
    AA: 2048 bad bytes, first 7000 wrote AA read FF
    all 2K of video RAM (7000-77FF): address pattern, 55, AA

## V5 CRTC register path: FAIL

    cursor registers R14 (6 bits) and R15 written through 7800/7801 and read back, switching registers each time
    wrote R14=15 R15=2A, read 3F 7F (6 of 6 patterns wrong)

- Reads of R14 coming back as the R15 value (or ANDed with it) mean RAM also answers at 7800: another card decodes this block (the memory card's block-7 jumper must be open). Otherwise a CRTC data line (D0-D7 on the 6845 pins 26-33) or RS (= A0, pin 24).

## V6 HBIOS set-up and test screen: LOOK

    CRTC R0-R15 = HBIOS v1.0.4's table: 94 64 77 8 28 2 16 22 0 8 64 8 0 0 3 192
    the test screen did not read back from video RAM
    On the monitor (composite out, 64 x 16):
      a border of + - | around the whole screen, all four corners visible
      'SYSTEM-5 6845 VIDEO BRING-UP' centred on row 2
      the printable characters on rows 5-7 (space to ?, @ to _, then ` to ~ in lower case: Rev B's goodfont),
      and @ to _ in reverse video on row 9 (a Rev A card's 64-character font shows row 7 as upper case)
      digits 0-9 repeated on row 13, and the cursor blinking at the start of the bottom row
    If the picture rolls or tears: R0-R7 assume BYTE's 9 MHz crystal and /6 character clock; check the crystal.
    If the characters are wrong but the layout is right: the character EPROM (2732, Rev B 'goodfont').
    check by eye: does the monitor show the test screen as described? (run with --interactive to answer here)

