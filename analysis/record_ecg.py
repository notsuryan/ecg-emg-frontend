"""Record ECG from the ecg_stream sketch for a few seconds and save it.

Waits a few seconds first, so the filters settle and you can sit still after
clicking Run, then keeps only the part after that.

Saves, in the project's data folder:
  - a CSV with time, raw reading and filtered reading (mV)
  - a PNG plot of both, with each detected heartbeat marked
Also prints the heart rate.

Close the Arduino Serial Monitor and live_ecg.py first: only one program can use the COM port.
"""
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import serial

PORT = "COM4"     # same port as in Arduino IDE
BAUD = 115200
FS = 500          # samples per second (must match the sketch)
SETTLE_S = 10     # seconds to wait first (not saved): filters settle, you sit still
DURATION_S = 10   # seconds to record and save
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class Biquad:
    """One standard second-order filter stage (same filters as live_ecg.py)."""

    def __init__(self, kind, freq_hz, q):
        w0 = 2 * np.pi * freq_hz / FS
        cos_w0 = np.cos(w0)
        alpha = np.sin(w0) / (2 * q)
        b = {
            "notch": [1, -2 * cos_w0, 1],
            "lowpass": [(1 - cos_w0) / 2, 1 - cos_w0, (1 - cos_w0) / 2],
            "highpass": [(1 + cos_w0) / 2, -(1 + cos_w0), (1 + cos_w0) / 2],
        }[kind]
        a0 = 1 + alpha
        self.b0, self.b1, self.b2 = (v / a0 for v in b)
        self.a1, self.a2 = -2 * cos_w0 / a0, (1 - alpha) / a0
        self.z1 = self.z2 = None

    def step(self, x):
        if self.z1 is None:  # start as if the signal had been steady at x
            y = x * (self.b0 + self.b1 + self.b2) / (1 + self.a1 + self.a2)
            self.z1 = y - self.b0 * x
            self.z2 = self.b2 * x - self.a2 * y
        y = self.b0 * x + self.z1
        self.z1 = self.b1 * x - self.a1 * y + self.z2
        self.z2 = self.b2 * x - self.a2 * y
        return y


def monitor_filter(raw):
    """60 Hz notch, 0.5 Hz high-pass, 40 Hz low-pass, like an ECG monitor."""
    chain = [Biquad("notch", 60.0, 20.0), Biquad("highpass", 0.5, 0.7071),
             Biquad("lowpass", 40.0, 0.7071)]
    out = []
    for x in raw:
        for f in chain:
            x = f.step(x)
        out.append(x)
    return np.array(out)


def find_beats(y):
    """Sample numbers of the heartbeats: the biggest swings, at least 0.3 s apart."""
    size = np.abs(y - np.median(y))
    threshold = 0.5 * np.percentile(size, 99.5)  # ignores a few odd spikes
    gap = int(0.3 * FS)
    beats, i = [], 0
    while i < len(size):
        if size[i] > threshold:
            peak = i + int(np.argmax(size[i:i + gap]))
            beats.append(peak)
            i = peak + gap
        else:
            i += 1
    return np.array(beats)


# Open the port without toggling DTR/RTS, so the ESP32 keeps running instead of resetting
ser = serial.Serial()
ser.port = PORT
ser.baudrate = BAUD
ser.timeout = 1
ser.dtr = False
ser.rts = False
ser.open()
ser.reset_input_buffer()
ser.readline()  # drop a possibly half-received first line

settle = FS * SETTLE_S
n = FS * DURATION_S
print(f"Sit still: settling for {SETTLE_S} s, then recording {DURATION_S} s on {PORT}...")
raw_all = []
while len(raw_all) < settle + n:
    line = ser.readline().strip()
    if not line:
        raise SystemExit("No data for 1 s: is the board plugged in and the sketch running?")
    if line.isdigit():
        raw_all.append(int(line))
        if len(raw_all) == settle:
            print("Recording now...")
ser.close()

# Filter everything (so the filters have settled), then keep only the part after settling
raw_all = np.array(raw_all, dtype=float)
filtered_all = monitor_filter(raw_all)
raw, filtered = raw_all[settle:], filtered_all[settle:]
t = np.arange(n) / FS

beats = find_beats(filtered)
bpm = 60 * FS / np.mean(np.diff(beats)) if len(beats) > 1 else float("nan")
print(f"Found {len(beats)} beats, heart rate about {bpm:.0f} beats per minute")

DATA_DIR.mkdir(exist_ok=True)
stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
csv_path = DATA_DIR / f"ecg_{stamp}.csv"
png_path = DATA_DIR / f"ecg_{stamp}.png"
np.savetxt(csv_path, np.column_stack([t, raw, filtered]), delimiter=",",
           header="time_s,raw_mV,filtered_mV", comments="", fmt=["%.4f", "%.0f", "%.2f"])

fig, (ax_raw, ax_f) = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
ax_raw.plot(t, raw, linewidth=0.6)
ax_raw.set_ylabel("Raw (mV)")
ax_raw.set_title(f"ECG recording {stamp}: about {bpm:.0f} beats per minute")
ax_f.plot(t, filtered, linewidth=0.8)
ax_f.plot(t[beats], filtered[beats], "rv", markersize=6, label="detected beat")
ax_f.set_ylabel("Filtered (mV)")
ax_f.set_xlabel("Time (s)")
ax_f.legend(loc="upper right")
for ax in (ax_raw, ax_f):
    ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(png_path, dpi=150)
print(f"Saved {csv_path.name} and {png_path.name} in {DATA_DIR}")
plt.show()
