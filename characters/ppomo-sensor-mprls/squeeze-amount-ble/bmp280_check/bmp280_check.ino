/*
  Ppomo BMP280 CHECK (run this first, before the Bluetooth version)
  Seeed XIAO nRF52840 / nRF52840 Plus + BMP280, wired: VIN->3V3, GND->GND, SDI(SDA)->D4, SCK(SCL)->D5

  What it does, in the Serial Monitor (115200 baud):
    1. lists every I2C address it finds (a BMP280 is 0x77 or 0x76)
    2. reads the chip ID: 0x58 = BMP280 (good), 0x60 = BME280 (works too, but needs the BME280 library)
    3. prints the pressure in hPa and how much it is above the first reading, 10 times a second
  Test: put the sensor in a zip bag, close the opening with your hand, press the bag: "above" should go up.
  Needs "Adafruit BMP280 Library" (Library Manager, say yes to the extra libraries).
  Written with help from Claude.
*/
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;
uint8_t addr = 0;
float rest = 0;

uint8_t chipId(uint8_t a) {
  Wire.beginTransmission(a); Wire.write(0xD0);
  if (Wire.endTransmission() != 0) return 0;
  Wire.requestFrom(a, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0;
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 4000) {}       // wait for the Serial Monitor (max 4 s)
  Wire.begin();

  Serial.println("\n--- I2C scan ---");
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("found device at 0x"); Serial.println(a, HEX);
      if (a == 0x76 || a == 0x77) addr = a;
    }
  }
  if (!addr) { Serial.println("NO sensor at 0x76/0x77. Check the 4 wires (SDA->D4, SCL->D5, VIN->3V3, GND)."); while (true) delay(1000); }

  uint8_t id = chipId(addr);
  Serial.print("chip ID 0x"); Serial.print(id, HEX);
  if (id == 0x58) Serial.println("  = BMP280, good");
  else if (id == 0x60) { Serial.println("  = BME280 (not BMP280): tell Claude, the code needs the BME280 library"); while (true) delay(1000); }
  else { Serial.println("  = unknown chip"); while (true) delay(1000); }

  bmp.begin(addr);
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL, Adafruit_BMP280::SAMPLING_X1, Adafruit_BMP280::SAMPLING_X8,
                  Adafruit_BMP280::FILTER_X2, Adafruit_BMP280::STANDBY_MS_1);
  delay(200);
  rest = bmp.readPressure() / 100.0;
  Serial.println("--- reading (don't touch for 1 s, then press the bag) ---");
}

void loop() {
  float hPa = bmp.readPressure() / 100.0;
  Serial.print("pressure "); Serial.print(hPa, 2); Serial.print(" hPa   above "); Serial.println(hPa - rest, 2);
  delay(100);
}
