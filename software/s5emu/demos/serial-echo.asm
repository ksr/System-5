; Author: Claude (Anthropic) for Ken Rother's System-5 project, 2026-12-06
; serial-echo.asm: the IO panel card's serial port (its 16C550 on the DE-9) at work, for the web page's serial
; terminal. It sets the port to 9600 baud, 8 bits, no parity, 1 stop bit (divisor 12 from the card's 1.8432 MHz
; can), sends a line, then sends back every character it receives (a CR with an LF after it) and shows each one on
; the IO panel's OUT 4 displays and LEDs (and the front panel's DATA).
;
; The port (docs/manual/io-panel.md, "Programming the card"): a byte with bit 7 set written to port 6 picks the
; UART's register 80h-87h (with JP4 as set, 6 and 7), port 7 then writes or reads it. LSR (85h): bit 0 a character
; waiting, bit 5 room to send.
;
; Run it from 1000h with P = 0 and X = 0: the web page's "Load echo demo" button does
;   load demos/serial-echo.hex, set P=0, set X=0, set R0=1000, c
; Registers: R0 the program counter, R2 -> the character (11F0h), R5 the send routine, R7 -> a scratch byte (11F1h),
; R8 the message. Build: python3 tools/asm1802.py software/s5emu/demos/serial-echo.asm --hex software/s5emu/demos/serial-echo.hex

		org	01000h
start:		ldi	011h		; R2 = 11F0h, R7 = 11F1h: RAM for the character and the line status
		phi	r2
		phi	r7
		ldi	0f0h
		plo	r2
		ldi	0f1h
		plo	r7
		ldi	high tx		; R5 = the send routine
		phi	r5
		ldi	low tx
		plo	r5
		sex	0		; X = P: each OUT sends the byte after it
		out	6
		db	083h		; LCR
		out	7
		db	080h		; DLAB on: registers 0 and 1 are the divisor
		out	6
		db	080h
		out	7
		db	12		; divisor 12: 1.8432 MHz / 16 / 12 = 9600 baud
		out	6
		db	081h
		out	7
		db	0
		out	6
		db	083h
		out	7
		db	003h		; 8 bits, no parity, 1 stop bit, DLAB off
		ldi	high msg	; the opening line
		phi	r8
		ldi	low msg
		plo	r8
banner:		lda	r8
		bz	loop
		sep	r5
		br	banner

loop:		sex	0		; wait for a character
		out	6
		db	085h		; LSR
		sex	7
		inp	7
		ani	001h		; data ready
		bz	loop
		sex	0
		out	6
		db	080h		; RBR
		sex	2
		inp	7		; D = M(R2) = the character
		out	4		; on the OUT 4 displays (R2 + 1)
		dec	r2
		ldn	r2
		sep	r5		; send it back
		ldn	r2
		xri	00dh		; after a CR, an LF
		bnz	loop
		ldi	00ah
		sep	r5
		br	loop

; send D. Called with SEP R5 from P = 0; returns with SEP R0, X = 0, R5 back at tx for the next call
txret:		sep	r0
tx:		sex	2
		str	r2		; the character to 11F0h
txwait:		sex	5
		out	6
		db	085h		; LSR
		sex	7
		inp	7
		ani	020h		; room to send
		bz	txwait
		sex	5
		out	6
		db	080h		; THR
		sex	2
		out	7		; M(R2) to the line (R2 + 1)
		dec	r2
		sex	0
		br	txret

msg:		db	'System-5 serial port, 9600 8N1: type, and it comes back',13,10,0
		end
