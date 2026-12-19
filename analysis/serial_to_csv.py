"""Record numbers from the ESP32 over serial, save them to a CSV, then plot them.

Close the Arduino Serial Monitor first: only one program can use COM3 at a time.
"""
import csv
import time
from pathlib import Path

import matplotlib.pyplot as plt
import serial

PORT = "COM3"
BAUD = 115200
SECONDS = 10  # how long to record
CSV_PATH = Path(__file__).parent / "first_capture.csv"  # saved next to this script

# Open the port without toggling DTR/RTS, so the ESP32 keeps running instead of resetting
ser = serial.Serial()
ser.port = PORT
ser.baudrate = BAUD
ser.timeout = 1
ser.dtr = False
ser.rts = False
ser.open()

times, values = [], []
ser.reset_input_buffer()  # drop any half-finished line from before
start = time.time()
while time.time() - start < SECONDS:
    line = ser.readline().decode(errors="ignore").strip()
    if line.isdigit():  # skip anything that isn't a reading
        times.append(time.time() - start)
        values.append(int(line))
ser.close()

with open(CSV_PATH, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["time_s", "adc"])
    writer.writerows(zip(times, values))
print(f"Saved {len(values)} readings to {CSV_PATH}")

plt.plot(times, values, marker="o")
plt.xlabel("Time (s)")
plt.ylabel("ADC reading (0 to 4095)")
plt.title("ESP32 A0, first capture")
plt.show()
