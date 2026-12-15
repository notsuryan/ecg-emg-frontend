# ECG/EMG front end: specification

Draft, Dec 15, 2026. Values marked **TBD** get settled in the LTspice simulation (Dec 16–17).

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
- **Virtual ground:** 1.65 V from a resistor divider, buffered by an MCP6002. It drives the AD8226 REF pin and the right-leg drive.

## Signal chain

| Stage | Part | Values | Gain | Notes |
|---|---|---|---|---|
| In-amp | AD8226ARZ | RG = 2 × 8.2 kΩ (16.4 kΩ), REF = 1.65 V | 4.01 | G = 1 + 49.4 kΩ / RG |
| High-pass | RC | 1 MΩ, 330 nF | 1 | f_c = 0.48 Hz; removes the electrode offset |
| Gain stage | MCP6002, non-inverting | resistors **TBD** | ≈120 ECG / ≈60 EMG | ECG/EMG jumper |
| Low-pass | MCP6002, unity-gain Sallen-Key (2-pole) | values **TBD** | 1 | 40 Hz ECG / 450 Hz EMG, ECG/EMG jumper |
| ADC | ESP32 ADC1 pin, 12-bit, highest attenuation | — | — | accurate from 0.15 to 2.45 V |

Total gain: about 480 for ECG (a 1 mV R wave becomes 0.48 V) and about 240 for EMG.

## Headroom checks

- **In-amp output:** a ±0.3 V offset × 4 = ±1.2 V, so the output spans 0.45–2.85 V. The AD8226 swings from 0.1 V to 3.2 V on a 3.3 V supply.
- **In-amp input common-mode:** about 0.25–2.0 V is allowed (data sheet Equations 1–3 at 25 °C, G = 4, ±0.3 V offset). The right-leg drive holds the body near 1.0 V.
- **ADC window:** the output sits at 1.65 V, which leaves +0.80 V / −1.50 V of accurate range. Either keep peaks under about 0.7 V or re-center to 1.30 V (open decision).

## Right-leg drive

Adapted from the INA128 data sheet, Figure 8-16, with every ground moved to 1.65 V:

1. The RG midpoint feeds an MCP6002 buffer (optional, **TBD**).
2. An inverting amp with 10 kΩ in and 390 kΩ feedback gives a gain of −39, referenced to 1.65 V.
3. 390 kΩ in series feeds the RL electrode.

The AD8226's PNP inputs put the RG midpoint about 0.65 V above the true common-mode voltage, so the loop settles the body near 1.0 V.

## Sampling and data

- ECG at 500 Hz; EMG at 1000 or 2000 Hz (**TBD**).
- Hardware-timer sampling, streamed over USB serial to Python. Bluetooth LE is a stretch goal.

## Safety

- Battery power only while electrodes are attached; the laptop runs on battery when it's connected by USB.
- Series resistors on each electrode line (**TBD**) and 390 kΩ on the right-leg drive output.

## Open decisions

| Decision | Decide by |
|---|---|
| ADC centering: 1.65 V or a buffered 1.30 V reference | Dec 16 (simulation) |
| EMG high-pass jumper, corner near 10 Hz | Dec 16 (simulation) |
| Op-amp count per board: two or three MCP6002s, or MCP6004 + MCP6002 | Dec 17 (before Order 2) |
| EMG sample rate: 1000 or 2000 Hz | Dec 26 (firmware) |

## Block diagram

```mermaid
flowchart LR
    E["Electrodes<br/>LA → +IN, RA → −IN"] --> IA["In-amp AD8226<br/>G = 4, RG = 2 × 8.2 kΩ<br/>REF = 1.65 V"]
    IA --> HP["High-pass<br/>0.48 Hz<br/>1 MΩ, 330 nF"]
    HP --> G2["Gain stage MCP6002<br/>×120 ECG / ×60 EMG"]
    G2 --> LP["Sallen-Key low-pass<br/>40 Hz ECG / 450 Hz EMG"]
    LP --> ADC["ESP32 ADC1<br/>0.15–2.45 V<br/>500 / 1000 Hz"]
    ADC --> PC["USB serial<br/>Python"]
    IA -.->|"RG midpoint ≈ Vcm + 0.65 V"| RLD["Right-leg drive MCP6002<br/>gain −39 (10 kΩ / 390 kΩ)"]
    RLD -->|"390 kΩ"| RL["RL electrode"]

    subgraph power["Power"]
        BAT["LiPo<br/>3.0–4.2 V"] --> REG["MCP1700<br/>3.3 V analog rail"]
        REG --> VG["Virtual ground 1.65 V<br/>divider + MCP6002 buffer"]
    end
```

## Results (fill in as you measure)

| Quantity | Spec | Simulated | Breadboard | PCB |
|---|---|---|---|---|
| Total gain, ECG | ≈480 | | | |
| Pass band, ECG | 0.48–40 Hz | | | |
| Input-referred noise (µV RMS) | | | | |
| CMRR at 60 Hz (dB) | | | | |
