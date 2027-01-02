"""Live ECG plot for the ecg_stream sketch, with "monitor mode" filtering.

Reads the ESP32's millivolt readings (500 per second) and cleans them in software,
the way ECG monitors do:
  - a 60 Hz notch removes mains hum
  - a 0.5 Hz high-pass removes slow wandering from breathing and movement
  - a 40 Hz low-pass removes fast fuzz
Then it draws the last 5 seconds, updating about 20 times a second.

Close the Arduino Serial Monitor first: only one program can use the COM port.
Close the plot window to stop.
"""
from collections import deque

import matplotlib.pyplot as plt
import numpy as np
import serial
from matplotlib.animation import FuncAnimation

PORT = "COM4"   # same port as in Arduino IDE
BAUD = 115200
FS = 500        # samples per second (must match the sketch)
WINDOW_S = 5    # seconds of signal on screen


class Biquad:
    """One standard second-order filter stage, run one sample at a time."""

    def __init__(self, kind, freq_hz, q):
        w0 = 2 * np.pi * freq_hz / FS
        cos_w0 = np.cos(w0)
        alpha = np.sin(w0) / (2 * q)
        if kind == "notch":
            b = [1, -2 * cos_w0, 1]
        elif kind == "lowpass":
            b = [(1 - cos_w0) / 2, 1 - cos_w0, (1 - cos_w0) / 2]
        elif kind == "highpass":
            b = [(1 + cos_w0) / 2, -(1 + cos_w0), (1 + cos_w0) / 2]
        else:
            raise ValueError(kind)
        a0 = 1 + alpha
        self.b0, self.b1, self.b2 = (v / a0 for v in b)
        self.a1, self.a2 = -2 * cos_w0 / a0, (1 - alpha) / a0
        self.z1 = self.z2 = None  # filter memory, set from the first sample

    def step(self, x):
        if self.z1 is None:  # start as if the signal had been steady at x (no startup jolt)
            gain = (self.b0 + self.b1 + self.b2) / (1 + self.a1 + self.a2)
            y = gain * x
            self.z1 = y - self.b0 * x
            self.z2 = self.b2 * x - self.a2 * y
        y = self.b0 * x + self.z1
        self.z1 = self.b1 * x - self.a1 * y + self.z2
        self.z2 = self.b2 * x - self.a2 * y
        return y


filters = [
    Biquad("notch", 60.0, 20.0),      # mains hum (North America)
    Biquad("highpass", 0.5, 0.7071),  # slow wander
    Biquad("lowpass", 40.0, 0.7071),  # fast fuzz
]


def clean(x):
    for f in filters:
        x = f.step(x)
    return x


# Open the port without toggling DTR/RTS, so the ESP32 keeps running instead of resetting
ser = serial.Serial()
ser.port = PORT
ser.baudrate = BAUD
ser.timeout = 0  # don't wait: read whatever has arrived
ser.dtr = False
ser.rts = False
ser.open()
ser.reset_input_buffer()

n = int(FS * WINDOW_S)
samples = deque([np.nan] * n, maxlen=n)  # empty screen until data arrives
t = np.arange(n) / FS
leftover = b""  # half-received line carried over to the next update

fig, ax = plt.subplots(figsize=(11, 4))
(trace,) = ax.plot(t, np.full(n, np.nan), linewidth=1)
ax.set_xlim(0, WINDOW_S)
ax.set_xlabel("Time (s), newest on the right")
ax.set_ylabel("ECG (mV, filtered)")
ax.set_title("Live ECG (monitor mode: 0.5-40 Hz, 60 Hz notch)")
ax.grid(alpha=0.3)


def update(_frame):
    global leftover
    chunk = leftover + ser.read(ser.in_waiting)
    *lines, leftover = chunk.split(b"\n")
    for raw in lines:
        raw = raw.strip()
        if raw.isdigit():  # skip anything that isn't a reading
            samples.append(clean(int(raw)))

    y = np.array(samples, dtype=float)
    trace.set_ydata(y)
    if np.isfinite(y).any():
        lo, hi = np.nanmin(y), np.nanmax(y)
        pad = max(50, 0.1 * (hi - lo))  # at least 50 mV of margin
        ax.set_ylim(lo - pad, hi + pad)
    return (trace,)


anim = FuncAnimation(fig, update, interval=50, cache_frame_data=False)
plt.show()
ser.close()
