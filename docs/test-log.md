# Test log

## 2026-12-28: Breadboard whole-chain generator test

**Setup:** Tektronix CFG280, 20 Hz sine, 80 mVpp into 100k → test chain
(100k / 3.3k / 47k from 3.3 V to GND), +IN on X, -IN on Y.
GW Instek GOS-6103C, Pomona 5803A x10 probe. Battery powered, no electrodes.
Expected gain, signal-in to ECG_OUT: about 8
(divider ~1/61 x INA826 4 x gain stage 121 x Sallen-Key ~0.98).

**DC levels (Fluke 28 II, battery in):**
- INAOUT (inputs equal): 1.639 V
- High-pass node: 1.504 V (meter loads the 1M; real value ~1.64 V)
- G2OUT: 1.806 V (op-amp offset ~1.4 mV x 121)
- ECG_OUT: 1.808 V

**AC results:**
- Input: 80 mVpp at 20 Hz
- Output at 20 Hz: ~0.72 Vpp, clean sine → gain ~9 (matches ~8 within tolerances)
- Output at 100 Hz: ~1/6 of the 20 Hz size → low-pass (~42 Hz) working

![Input 20 Hz](images/bench_test/2026-12-28_input_20Hz.jpg)
![Output 20 Hz](images/bench_test/2026-12-28_output_20Hz.jpg)
![Output 100 Hz](images/bench_test/2026-12-28_output_100Hz.jpg)

## 2027-01-01: First heartbeat (breadboard)

**Setup:** battery only (LiPo via Thing Plus VB → MCP1700), laptop on battery,
scope and generator unplugged. ESP32 sketch `ecg_stream`: A0 at 500 samples/s,
`analogReadMilliVolts`, 115200 baud. Live view: `analysis/live_ecg.py`.
Recording: `analysis/record_ecg.py` (10 s settle, then 10 s saved).

**Electrode jack:** Adafruit TRRS breakout, rows 29-34. The cable's 3-contact plug
lines up shifted in this jack: red → Left pin (tip also touches Right),
blue → Ring pin, black → Sleeve pin. Red and blue each go through 100k to +IN / -IN.

**Placement:** chest. Blue below right collarbone, red on lower left ribs,
black (right-leg drive) on lower right ribs. Wrists + ankle also tried
(heartbeat buried in hum there).

**DC levels with electrodes on:** +IN 0.978 V, -IN 0.996 V, right-leg drive 0.973 V.

**Problems found and fixed:**
- Right-leg drive stuck at 0 V: the Sleeve → right-leg row jumper was missing.
- Plus input floating: plug crept out of the jack, and foil didn't reach the metal
  inside the snaps during the shorted-snaps test.

**Result:** clear QRS complexes, ~73 bpm (10 s recording, 12 beats).
Filtered QRS ~110 mV peak to peak, baseline noise ~±10 mV.
Software "monitor mode" filtering: 60 Hz notch, 0.5 Hz high-pass, 40 Hz low-pass.

**Known issue:** large 60 Hz hum (~1.8 Vpp raw at ECG_OUT, about 7+ mV at the
electrodes). It clips the gain stage and hides the heartbeat without filtering.
Chest placement helped a lot versus the wrists.
Ideas to try: small capacitor across the 3.9M in the right-leg drive, shorter or
shielded electrode leads, lower the gain stage (1k → 3.3k) if clipping persists,
and check the PCB version.

![First heartbeat, unfiltered](images/first_heartbeat_unfiltered.png)
![First heartbeat, filtered](images/first_heartbeat_filtered.png)
![10 s recording](../data/ecg_2027-01-01_202015.png)