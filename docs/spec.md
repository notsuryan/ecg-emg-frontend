# ECG/EMG front end: specification

Updated Dec 16, 2026, after the LTspice simulation of the signal chain. The right-leg drive is simulated on Dec 17; values marked **TBD** are still open.

A battery-powered, single-lead ECG and surface-EMG amplifier that feeds an ESP32 ADC. This is a learning project, not a medical device.

## Input signals

| | ECG | EMG |
|---|---|---|
| Amplitude | about 1 mV (R wave up to about 1.5 mV) | 0.1–5 mV |
| Useful band | 0.5–40 Hz | 20–450 Hz |
| Electrode DC offset | up to ±300 mV | up to ±300 mV |
| Interference | 60 Hz common-mode, up to about 1 V | same |
| Electrodes | Lead I: LA → +IN, RA → −IN, RL → right-leg drive | two over the muscle, reference on a bony spot |

## Power (Option B, everything at 3.3 V)

- **Battery:** 2000 mAh LiPo (3.0–4.2 V) on the SparkFun Thing Plus ESP32, which charges it over USB-C.
- **Analog rail:** MCP1700 3.3 V LDO fed from the battery, separate from the ESP32's own 3.3 V rail.
- **Virtual ground:** 1.65 V from a 100 kΩ / 100 kΩ divider with 1 µF on the midpoint, buffered by an MCP6002 follower. It drives the AD8226 REF pin and every stage's reference.

## Signal chain

| Stage | Part | Values | Gain | Notes |
|---|---|---|---|---|
| In-amp | AD8226ARZ | RG = 2 × 8.2 kΩ (16.4 kΩ), REF = 1.65 V | 4.01 | G = 1 + 49.4 kΩ / RG |
| High-pass | RC | 1 MΩ with 330 nF (ECG) or 15 nF (EMG) | 1 | 0.48 Hz ECG / 10.6 Hz EMG; removes the electrode offset |
| Gain stage | MCP6002, non-inverting | Rf = 120 kΩ; Rg = 1.0 kΩ (ECG) or 3.3 kΩ (EMG) | 121 ECG / 37.4 EMG | G = 1 + Rf / Rg |
| Low-pass | MCP6002, unity-gain Sallen-Key (2-pole) | R1 = R2 = 120 kΩ (ECG) or 11 kΩ (EMG); C1 = 47 nF (feedback), C2 = 22 nF (to 1.65 V) | 1 | −3 dB at 42.5 Hz ECG / 461 Hz EMG; Q ≈ 0.73 |
| ADC | ESP32 ADC1 pin, 12-bit, highest attenuation | — | — | accurate from 0.15 to 2.45 V |

Total gain: about 485 for ECG (a 1 mV R wave becomes 0.49 V) and about 150 for EMG (a 5 mV clench becomes 0.75 V).

**ECG/EMG switch:** four parts change between modes (the high-pass capacitor, the gain stage Rg and both Sallen-Key resistors), so it needs a 4-position DIP switch or four jumpers.

**PCB version of the high-pass:** 330 nF isn't practical as an 0805 C0G capacitor, so the PCB uses 3.3 MΩ with 100 nF (0.48 Hz, ECG) or 4.7 nF (10.3 Hz, EMG).

## Headroom checks

- **In-amp output:** a ±0.3 V offset × 4 gives 0.446 V to 2.854 V (simulated). The AD8226 swings from 0.1 V to 3.2 V on a 3.3 V supply.
- **In-amp input common-mode:** about 0.25–2.0 V is allowed (data sheet Equations 1–3 at 25 °C, G = 4, ±0.3 V offset). The simulated RG midpoint sits 0.61 V above the inputs' common-mode voltage, so the right-leg drive should hold the body near 1.0 V.
- **ADC window:** the output is centered at 1.65 V, leaving 0.80 V above and 1.50 V below. A 1 mV ECG signal swings 1.16–2.14 V (simulated), and a 1.5 mV R wave reaches about 2.38 V. A 5 mV EMG clench at 150× swings about 0.90–2.40 V. The 1.65 V center stays, so no extra reference op-amp is needed.

## Right-leg drive

Adapted from the INA128 data sheet, Figure 8-16, with every ground moved to 1.65 V:

1. The RG midpoint feeds an MCP6002 buffer (optional, **TBD** after the Dec 17 simulation).
2. An inverting amp with 10 kΩ in and 390 kΩ feedback gives a gain of −39, referenced to 1.65 V.
3. 390 kΩ in series feeds the RL electrode.

The AD8226's PNP inputs put the RG midpoint about 0.6 V above the true common-mode voltage, so the loop settles the body near 1.0 V.

## Sampling and data

- ECG at 500 Hz; EMG at 1000 or 2000 Hz (**TBD**).
- Hardware-timer sampling, streamed over USB serial to Python. Bluetooth LE is a stretch goal.

## Safety

- Battery power only while electrodes are attached; the laptop runs on battery when it's connected by USB.
- Series resistors on each electrode line (**TBD**) and 390 kΩ on the right-leg drive output.

## Open decisions

| Decision | Decide by |
|---|---|
| Op-amp count per board: two MCP6002s, or three with a buffer on the RG midpoint | Dec 17 (before Order 2) |
| EMG sample rate: 1000 or 2000 Hz | Dec 26 (firmware) |

## Block diagram

```mermaid
flowchart LR
    E["Electrodes<br/>LA → +IN, RA → −IN"] --> IA["In-amp AD8226<br/>G = 4, RG = 2 × 8.2 kΩ<br/>REF = 1.65 V"]
    IA --> HP["High-pass<br/>0.48 Hz ECG / 10.6 Hz EMG<br/>1 MΩ with 330 nF / 15 nF"]
    HP --> G2["Gain stage MCP6002<br/>×121 ECG / ×37 EMG"]
    G2 --> LP["Sallen-Key low-pass<br/>42 Hz ECG / 460 Hz EMG"]
    LP --> ADC["ESP32 ADC1<br/>0.15–2.45 V<br/>500 / 1000 Hz"]
    ADC --> PC["USB serial<br/>Python"]
    IA -.->|"RG midpoint ≈ Vcm + 0.6 V"| RLD["Right-leg drive MCP6002<br/>gain −39 (10 kΩ / 390 kΩ)"]
    RLD -->|"390 kΩ"| RL["RL electrode"]

    subgraph power["Power"]
        BAT["LiPo<br/>3.0–4.2 V"] --> REG["MCP1700<br/>3.3 V analog rail"]
        REG --> VG["Virtual ground 1.65 V<br/>divider + MCP6002 buffer"]
    end
```

## Results

| Quantity | Spec | Simulated | Breadboard | PCB |
|---|---|---|---|---|
| Total gain, ECG | ≈480 | 485 (53.7 dB) | | |
| Pass band, ECG | 0.48–40 Hz | 0.48–42.5 Hz | | |
| Total gain, EMG | ≈150 | 245 with the earlier 2 kΩ; 3.3 kΩ not yet simulated | | |
| Pass band, EMG (10 Hz high-pass) | 10–450 Hz | 10.5–461 Hz | | |
| In-amp output with ±0.3 V offset | 0.45–2.85 V | 0.446–2.854 V | | |
| RG midpoint above common-mode | ≈0.65 V | 0.61 V | | |
| Input-referred noise (µV RMS) | | | | |
| CMRR at 60 Hz (dB) | | | | |

## Simulation notes

- Schematic: `hardware/ltspice/frontend.asc`. Plots: `ecg_ac_sweep.png`, `ecg_transient.png`, `emg_ac_sweep.png`, `emg_ac_sweep_jumper.png`, `emg_transient.png`.
- The op-amps are LTspice's generic UniversalOpAmp2 with GBW = 1 MHz. Microchip's MCP6001/2 model didn't converge in LTspice ("iteration limit reached"), and the generic model behaves the same at these frequencies.
- The transient test used 0.5 V of 60 Hz common-mode, not 1 V. Without the right-leg drive, 1 V would push the inputs outside the AD8226's range; the full 1 V test comes with the right-leg drive on Dec 17.
