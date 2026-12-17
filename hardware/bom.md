# Bill of Materials

Order 2 placed with DigiKey on Thu Dec 17, 2026.
Parts subtotal about $71.70, plus $13.99 UPS 2nd Day Air (arrives Mon Dec 21).
Full cart export: `order2_digikey.xlsx` in this folder.

## Integrated circuits

| Part | DigiKey # | Qty | Used for |
|---|---|---|---|
| TI INA826AIDR (SOIC-8) | 296-30238-1-ND | 3 | In-amp (breadboard, PCB, spare). Replaces out-of-stock AD8226; same pinout, same gain formula G = 1 + 49.4k/RG |
| Microchip MCP6002-I/SN (SOIC-8) | MCP6002-I/SN-ND | 6 | Dual op-amp, PCB (2 per board) |
| Microchip MCP6002-I/P (DIP-8) | MCP6002-I/P-ND | 3 | Dual op-amp, breadboard (2 + spare) |
| Microchip MCP1700-3302E/TO (TO-92) | MCP1700-3302E/TO-ND | 2 | 3.3 V LDO, breadboard |
| Microchip MCP1700T-3302E/MB (SOT-89) | MCP1700T3302EMBCT-ND | 2 | 3.3 V LDO, PCB |

## Resistors, PCB (0805, 1%, 1/8 W)

| Value | Part | DigiKey # | Qty | Used for |
|---|---|---|---|---|
| 100k | Panasonic ERJ-6ENF1003V | P100KCCT-ND | 10 | Virtual-ground divider, input protection, RLD input |
| 8.2k | Yageo RC0805FR-078K2L | 311-8.20KCRCT-ND | 10 | In-amp RG (2 per board) |
| 3.3M | Yageo RC0805FR-073M3L | 311-3.30MCRCT-ND | 10 | High-pass R |
| 120k | Yageo RC0805FR-07120KL | 311-120KCRCT-ND | 10 | Gain-stage Rf, Sallen-Key R (ECG) |
| 11k | Yageo RC0805FR-0711KL | 311-11.0KCRCT-ND | 10 | Sallen-Key R (EMG) |
| 1k | Yageo RC0805FR-071KL | 311-1.00KCRCT-ND | 10 | Gain-stage Rg (ECG) |
| 3.3k | Yageo RC0805FR-073K3L | 311-3.30KCRCT-ND | 10 | Gain-stage Rg (EMG) |
| 390k | Yageo RC0805FR-07390KL | 311-390KCRCT-ND | 10 | RLD output protection |
| 3.9M | Yageo RC0805FR-073M9L | 13-RC0805FR-073M9LCT-ND | 10 | RLD feedback |

## Resistors, breadboard (through-hole, 1/4 W)

| Value | Part | DigiKey # | Qty | Used for |
|---|---|---|---|---|
| 8.2k | Yageo MFR-25FBF52-8K2 (1%) | MFR-25FBF52-8K2-ND | 10 | In-amp RG |
| 11k | Yageo MFR-25FBF52-11K (1%) | 11.0KXBK-ND | 10 | Sallen-Key R (EMG) |
| 120k | Yageo MFR-25FBF52-120K (1%) | 13-MFR-25FBF52-120K-ND | 10 | Gain-stage Rf, Sallen-Key R (ECG) |
| 390k | Yageo MFR-25FBF52-390K (1%) | 13-MFR-25FBF52-390K-ND | 10 | RLD output protection |
| 3.9M | Stackpole CF14JT3M90 (5%) | CF14JT3M90CT-ND | 10 | RLD feedback (5% is fine here) |
| 100k, 1k, 3.3k, 1M | From SparkFun resistor kit | 1568-10969-ND | kit | Divider, protection, Rg values; 4 x 1M in series is a backup for 3.9M |

## Capacitors, breadboard

| Value | Part | DigiKey # | Qty | Used for |
|---|---|---|---|---|
| 330 nF | TDK B32529C0334J000 (film, 5%, 63 V, 5 mm) | 495-1108-ND | 5 | High-pass C (ECG) |
| 15 nF | TDK B32529C0153J000 (film) | 495-1098-ND | 5 | High-pass C (EMG) |
| 47 nF | TDK B32529C0473J000 (film) | 495-1101-ND | 5 | Sallen-Key C1 |
| 22 nF | TDK B32529C0223J000 (film) | 495-1099-ND | 5 | Sallen-Key C2 |
| 100 nF, 1 uF | From SparkFun capacitor kit | 1568-13698-ND | kit | Decoupling, virtual-ground filter, LDO caps (kit 1 uF may be electrolytic: minus leg to GND) |

## Connectors and mechanical

| Part | DigiKey # | Qty | Used for |
|---|---|---|---|
| Adafruit TRRS jack breakout (5764) | 1528-5764-ND | 2 | Electrode cable, breadboard |
| CUI SJ-3523-SMT-TR (3.5 mm jack) | CP-3523SJCT-ND | 2 | Electrode cable, PCB |
| Sullins SPC02SYAN shunts | S9001-ND | 10 | ECG/EMG jumpers |
| SparkFun SOIC-8 to DIP adapter (4 per pack) | 1568-13655-ND | 1 | INA826 on breadboard, soldering practice |
| Sullins PREC040SAAN-RC (40-pin 0.1" header strip) | S1012EC-40-ND | 2 | Adapter pins, plus 1x3 pieces for the PCB jumpers |

## Kits

| Part | DigiKey # | Qty |
|---|---|---|
| SparkFun resistor kit, 1/4 W, 500 pcs (20 values) | 1568-10969-ND | 1 |
| SparkFun capacitor kit (10 values) | 1568-13698-ND | 1 |

## Substitutions made in Order 2

- **AD8226ARZ to INA826AIDR:** AD8226 out of stock at DigiKey (ETA Mar 2027). INA826 has the same pinout and gain formula and runs on 3.3 V single supply.
- **Yageo RC0805FR-07100KL to Panasonic ERJ-6ENF1003V:** Yageo 100k out of stock; DigiKey lists the Panasonic part as a direct substitute.
- **MFR-25FBF52-3M9 to Stackpole CF14JT3M90:** Yageo part sold only in 10,000-piece bags.

## Still to order (with the PCB, Dec 23)

| Part | Qty | Used for |
|---|---|---|
| 100 nF C0G 0805 | TBD | High-pass C (ECG) |
| 4.7 nF C0G 0805 | TBD | High-pass C (EMG) |
| 47 nF C0G 0805 | TBD | Sallen-Key C1 |
| 22 nF C0G 0805 | TBD | Sallen-Key C2 |
| 1 uF X7R 0805 | TBD | Virtual-ground filter, LDO caps |
| 100 nF X7R 0805 | TBD | Decoupling |
| Keystone 5000 test point (red) | 5 | Test points |
| Keystone 5001 test point (black) | 2 | Ground test points |