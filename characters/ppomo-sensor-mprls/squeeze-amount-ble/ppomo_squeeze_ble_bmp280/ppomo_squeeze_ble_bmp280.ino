/*
  Ppomo squeeze amount, WIRELESS, BMP280 version (Seeed XIAO nRF52840 / nRF52840 Plus + Adafruit BMP280)

  Same as ppomo_squeeze_ble, but the pressure sensor is a BMP280 instead of the MPRLS. The BMP280 has no air
  port: the whole board sits in Ppomo's air (just behind the face module's cap, on short wires).
  It reads up to 1100 hPa, so about +90 hPa above normal air: a very hard squeeze stops there (no damage).

  Same numbers as the wired version: one line = how hard Ppomo is squeezed, in hPa above resting air
  ("12.4"), 50 times a second. They go out two ways at once:
    * Bluetooth: the board shows up as "Ppomo" (Nordic UART service). The playtest page connects with the
      "Bluetooth" button (Chrome).
    * USB: the same lines on the USB serial port, so the page's "USB" button and the Serial Monitor work too.

  Wiring (4 wires; leave the BMP280's other pins empty):
    BMP280 VIN -> 3V3   GND -> GND   SDI (SDA) -> D4   SCK (SCL) -> D5
    (with a STEMMA QT cable: red -> 3V3, black -> GND, blue -> D4, yellow -> D5)
  Battery: red -> BAT+, black -> BAT- (pads under the XIAO). It charges whenever USB-C is plugged in.

  Arduino IDE setup (once):
    1. File > Preferences > Additional boards manager URLs:
         https://files.seeedstudio.com/arduino/package_seeeduino_boards_index.json
    2. Boards Manager: install "Seeed nRF52 Boards" (NOT the "mbed-enabled" one: that one has no Bluefruit).
    3. Tools > Board: "Seeed XIAO nRF52840 Plus" if it is listed, otherwise "Seeed XIAO nRF52840".
    4. Library Manager: install "Adafruit BMP280 Library" (say yes to its extra libraries).
  Uploading: if the port disappears, double-tap the tiny reset button; the board shows up as a USB drive and
  the upload goes through.

  Don't squeeze Ppomo for the first second after power on: it learns the resting pressure.
  LED: blue blinks while waiting for Bluetooth, steady blue when connected; red = squeezed;
       fast red blinking = sensor not found (check the 4 wires).
  Written with help from Claude.
*/
#include <bluefruit.h>
#include <Wire.h>
#include <Adafruit_BMP280.h>

Adafruit_BMP280 bmp;              // I2C

// one reading in hPa (the library gives pascals)
float readHPa() { return bmp.readPressure() / 100.0; }
BLEUart bleuart;

const unsigned long PERIOD = 20;  // ms between readings (50 per second)
const float RESTING = 1.0;        // hPa: below this Ppomo counts as untouched
const float DRIFT = 0.01;         // how fast the resting value follows slow changes (warm hands, weather)

float rest = 0;
unsigned long nextRead = 0;

// the XIAO's LEDs are lit when the pin is LOW
void led(int pin, bool on) { digitalWrite(pin, on ? LOW : HIGH); }

void setup() {
  Serial.begin(115200);
  pinMode(LED_RED, OUTPUT); pinMode(LED_BLUE, OUTPUT); pinMode(LED_GREEN, OUTPUT);
  led(LED_RED, false); led(LED_BLUE, false); led(LED_GREEN, false);

  // Adafruit boards answer at 0x77, many cheap boards at 0x76: try both
  if (!bmp.begin(0x77) && !bmp.begin(0x76)) {
    while (true) {
      Serial.println("BMP280 not found. Check VIN->3V3, GND->GND, SDI->D4, SCK->D5");
      led(LED_RED, true); delay(100); led(LED_RED, false); delay(100);
    }
  }
  // fast and smooth enough for 50 readings a second: x8 pressure oversampling, light filter, no pause
  bmp.setSampling(Adafruit_BMP280::MODE_NORMAL, Adafruit_BMP280::SAMPLING_X1, Adafruit_BMP280::SAMPLING_X8,
                  Adafruit_BMP280::FILTER_X2, Adafruit_BMP280::STANDBY_MS_1);
  delay(100);
  float sum = 0;                  // learn the resting pressure (about 1 second)
  for (int i = 0; i < 20; i++) { sum += readHPa(); delay(50); }
  rest = sum / 20;

  Bluefruit.begin();
  Bluefruit.setTxPower(4);
  Bluefruit.setName("Ppomo");
  Bluefruit.autoConnLed(true);    // blue LED: blinking = waiting, on = connected
  bleuart.begin();
  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);  // advertise forever
}

void loop() {
  if (millis() < nextRead) return;
  nextRead = millis() + PERIOD;

  float hPa = readHPa();
  if (isnan(hPa)) return;
  float delta = hPa - rest;
  if (delta < RESTING) rest += (hPa - rest) * DRIFT;   // only follow drift while nobody squeezes
  led(LED_RED, delta > RESTING);

  String line = String(delta, 1) + "\n";
  Serial.print(line);
  if (Bluefruit.connected()) bleuart.print(line);
}
