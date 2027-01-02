// ecg_stream: read ECG_OUT on A0 at 500 samples per second, print in millivolts
const int ECG_PIN = A0;
const unsigned long SAMPLE_US = 2000;  // 2 ms between samples = 500 per second
unsigned long nextSample;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  nextSample = micros();
}

void loop() {
  if ((long)(micros() - nextSample) >= 0) {
    nextSample += SAMPLE_US;
    Serial.println(analogReadMilliVolts(ECG_PIN));
  }
}