# Instruments

| Role | Instrument | Connection | Notes (bench-verified unless marked) |
|---|---|---|---|
| `scope` | Rigol MHO5104 | USB-TMC (VISA) | rejected query → empty line; waveform settings only while stopped; firmware 00.01.01 refuses some FFT commands |
| `sa` | HP 8563E | GPIB, `ID?`/`SER?` | no `*IDN?`; `FREF EXT/INT`, preset → internal |
| `osa` | Yokogawa AQ6370C | GPIB | analysis via `:CALCulate:CATegory`, `:CALCulate`, `:CALCulate:DATA?` (manual; confirm on the bench) |
| `laser_hp` | HP 8168D/E | GPIB | 8168D 100 pm grid; no GPIB coherence control; attenuator needs option 003 |
| `laser_sws` | JDSU SWS17101 | GPIB, status-byte read | commands from the tested notebook only |
| `powermeter` | Thorlabs PM100USB | USB-TMC (VISA) | `MEAS:POW?`, `SENS:CORR:WAV`, ranges via `SENS:POW:RANG:UPP? MIN/MAX` |
| `rfgen` | BG7TBL WB-SG2-20G | FTDI serial, `$A*` | power 0–31 steps; contrast ≤ 63 |
| `fgen` | Koolertron GH-CJDS66 | CH340 serial, register read | DC level set with the offset |
| `superk` | NKT SuperK COMPACT | CP210x serial, Interbus | read-only probe |
| `splicer` | Signal Fire splicer | Bluetooth LE FFE0/FFE1 | CRC-16/MODBUS frames; allowlisted commands only |
