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
