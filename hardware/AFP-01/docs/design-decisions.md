# Rev A · design log

## G1 review

Keep the purchased modules and a single external UFP. Front coordinates in mm from top left. KiCad F is the accessible **rear** electronics side, x = 180 − front x. B is the human side. Height 64 leaves 7 above and below the knob. Carrier supports and panel register to the same holes. Datum sketch, see mechanical-stack.md for detail.

    face   x15       x68                      x148
    y32    SW1       76.78 × 19.18 active      Ø50
    y49    SW2*      89.2 × 44 module          EM14
    rear   USB-C -> D1 -> Pico 2  |  socket  |  keys
           F signals / GND / GND / B signals

GP13 reserves a second B3F-4055 for select/back with its own pull-up. Normally unpopulated, alternate face only. A short selection and long cancel can surround encoder navigation in a future negotiated host mode. Require a visible selected channel, preview, confirmation, cancel on timeout and return to master without applying pending motion. Mute remains independent. Leave v1 commands unchanged. Touch adds a new display, glass, mounting, standby draw and accidental touch risk. Retain tactile eyes-free use.

U1 pin 40 alone takes VBUS, no carrier VSYS strap. Ground shell directly, no split. No extra D series parts. USBLC6 pair at data and second pair on CC with VBUS clamps. Fixed Rd per CC, no PD. No local current limiter, host overcurrent protection required, use protected bench fixture. Never connect native USB. Gated branch U4 removes the converter bulk at attach, U5 forced PWM (PFM feedback upper limit +6% is unacceptable), U3 controls only boost. Use external 2.2k low controls for RP2350 A2 E9 (120 uA typical × 2.2k = 0.264 V, verify 0.4 V low limit). SCK and TX source damping. Two continuous inner return planes replace power islands, use routed power. Four-layer JLC7628 1.6 nominal, 35/15.2/15.2/35 um, 0.2104/1.065/0.2104 dielectric, effective outer separation 7.1 mil per archived JLC table. Dk 4.6. First-order coupled microstrip Zdiff = 2 × 87/sqrt(Er+1.41) × ln(5.98h/(0.8w+t)) × (1−0.48 exp(−0.96s/h)), 90.24 ohm at w=.25, s=.20, h=.18034, t=.035 mm. Mask, etch, terminal fan-outs, ESD and the native socket stub require fab confirmation and physical verification.

Use [Kilo OESL-90-3-5](https://www.digikey.com/en/products/detail/kilo-international/OESL-90-3-5/710773) as an optional smaller knob. DigiKey 226-3115-ND. The cached US listing showed six units at $18.16 each. The index was about a month old. Live stock could not be confirmed and no order was placed. Matte aluminum with a line, 23.50 grip and 31.75 skirt, 6.35 bore, 6-32 set screw. Check actual mass and fit first. Retain 50 envelope and no assumed purchase of this alternative.

## G6 archive replay

Exported the front-panel subtree from commit a4096256cd67f841e1dc85efce5a16b5b05e260c using git archive and extracted it outside the source tree. All 70 listed artifact SHA-256 values and all 44 source digests matched. KiCad 10.0.6 ERC, DRC with refill and schematic parity, tools/review.py and tools/build.py exited 0 from the clean copy. Three CTest targets passed again. UF2 digest matched the committed binary. The same external SDK and compiler installations were used. This replay checks checkout portability on the development machine only.
