# Debugging Interface Triage

1. Locate the silkscreen labels: TX, RX, GND, VCC, TDI, TDO, TCK, TMS.
2. Match voltages before connecting.
3. Read serial port logs only at this stage.
4. Record U-Boot interrupt keys and environment variables (do not run `saveenv` arbitrarily).
5. After extracting the image, compute its SHA256 hash.
