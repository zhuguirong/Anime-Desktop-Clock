/*
 * AnimeDesktopClock (Net Photo Clock)
 * Board: Wio Terminal (320x240)
 *
 * - Full-screen sketch background
 * - Light-gray pencil-style stacked HH/MM at top-right
 * - Middle press: resync NTP
 */

#include "TFT_eSPI.h"
#include "rpcWiFi.h"
#include "WiFiUdp.h"
#include "clock_bg.h"

// Fill in your Wi-Fi name and password.
const char* WIFI_SSID = "Your WiFi Name";
const char* WIFI_PASS = "Your WiFi Password";

TFT_eSPI tft;
WiFiUDP udp;

#define C_PENCIL  tft.color565(214, 216, 210)
#define C_SOFT    tft.color565(166, 170, 164)

const int TIME_CENTER_X = 276;
const int TIME_GROUP_CENTER_Y = 64;
const int TIME_ROW_GAP = 52;
const int TIME_FONT = 6;   // FreeSansBold 48px, smoother than hand-drawn segments
const int DIGIT_W = 28;    // fixed cell width keeps columns aligned
const int DIGIT_GAP = 8;

const char* NTP_SERVER = "ntp.aliyun.com";
const int NTP_PORT = 123;
const uint32_t NTP_TO_UNIX = 2208988800UL;
const int32_t TZ_OFFSET = 8L * 3600L;
const unsigned long RESYNC_MS = 6UL * 60UL * 60UL * 1000UL;

uint8_t packetBuffer[48];
unsigned long localEpoch = 0;
unsigned long epochMillis = 0;
unsigned long lastSyncTry = 0;
int lastDrawMinute = -1;

struct DateTime {
  int year, month, day, hour, minute, second, weekday;
};

int monthIndex(const char* m) {
  const char* names = "JanFebMarAprMayJunJulAugSepOctNovDec";
  for (int i = 0; i < 12; i++) {
    if (strncmp(m, names + i * 3, 3) == 0) return i + 1;
  }
  return 1;
}

long daysFromCivil(int y, int m, int d) {
  y -= m <= 2;
  const long era = (y >= 0 ? y : y - 399) / 400;
  const unsigned yoe = (unsigned)(y - era * 400);
  const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return era * 146097 + (long)doe - 719468;
}

void civilFromDays(long z, int& y, int& m, int& d) {
  z += 719468;
  const long era = (z >= 0 ? z : z - 146096) / 146097;
  const unsigned doe = (unsigned)(z - era * 146097);
  const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  y = (int)yoe + era * 400;
  const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
  const unsigned mp = (5 * doy + 2) / 153;
  d = doy - (153 * mp + 2) / 5 + 1;
  m = mp + (mp < 10 ? 3 : -9);
  y += (m <= 2);
}

unsigned long compileEpoch() {
  char mon[4];
  int day, year, hh, mm, ss;
  sscanf(__DATE__, "%3s %d %d", mon, &day, &year);
  sscanf(__TIME__, "%d:%d:%d", &hh, &mm, &ss);
  long days = daysFromCivil(year, monthIndex(mon), day);
  return days * 86400UL + hh * 3600UL + mm * 60UL + ss;
}

DateTime nowDateTime() {
  unsigned long nowEpoch = localEpoch + (millis() - epochMillis) / 1000UL;
  DateTime dt;
  unsigned long days = nowEpoch / 86400UL;
  unsigned long rem = nowEpoch % 86400UL;
  civilFromDays((long)days, dt.year, dt.month, dt.day);
  dt.hour = rem / 3600UL;
  rem %= 3600UL;
  dt.minute = rem / 60UL;
  dt.second = rem % 60UL;
  dt.weekday = (days + 4) % 7;
  return dt;
}

void sendNtpPacket(IPAddress& address) {
  memset(packetBuffer, 0, 48);
  packetBuffer[0] = 0b11100011;
  packetBuffer[1] = 0;
  packetBuffer[2] = 6;
  packetBuffer[3] = 0xEC;
  packetBuffer[12] = 49;
  packetBuffer[13] = 0x4E;
  packetBuffer[14] = 49;
  packetBuffer[15] = 52;

  udp.beginPacket(address, NTP_PORT);
  udp.write(packetBuffer, 48);
  udp.endPacket();
}

bool connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return true;

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 12000) {
    delay(250);
  }
  return WiFi.status() == WL_CONNECTED;
}

bool syncNtp() {
  lastSyncTry = millis();
  if (!connectWiFi()) return false;

  udp.begin(2390);
  IPAddress ntpIP;
  WiFi.hostByName(NTP_SERVER, ntpIP);
  sendNtpPacket(ntpIP);

  unsigned long start = millis();
  while (millis() - start < 1800) {
    int size = udp.parsePacket();
    if (size >= 48) {
      udp.read(packetBuffer, 48);
      uint32_t highWord = word(packetBuffer[40], packetBuffer[41]);
      uint32_t lowWord = word(packetBuffer[42], packetBuffer[43]);
      uint32_t secsSince1900 = (highWord << 16) | lowWord;
      localEpoch = secsSince1900 - NTP_TO_UNIX + TZ_OFFSET;
      epochMillis = millis();
      return true;
    }
    delay(20);
  }
  return false;
}

void drawBackground() {
  tft.pushImage(0, 0, CLOCK_BG_W, CLOCK_BG_H, clockBg);
}

void drawDigitInCell(char c, int cellLeft, int centerY) {
  char s[2] = {c, '\0'};
  const int cx = cellLeft + DIGIT_W / 2;

  tft.setTextFont(TIME_FONT);
  tft.setTextDatum(MC_DATUM);
  // Soft pencil shadow, then main stroke. Transparent background keeps the wallpaper.
  tft.setTextColor(C_SOFT);
  tft.drawString(s, cx + 2, centerY + 2);
  tft.setTextColor(C_PENCIL);
  tft.drawString(s, cx, centerY);
}

void drawTwoDigitsCentered(const char* s, int centerX, int centerY) {
  const int totalW = DIGIT_W * 2 + DIGIT_GAP;
  const int leftX = centerX - totalW / 2;
  drawDigitInCell(s[0], leftX, centerY);
  drawDigitInCell(s[1], leftX + DIGIT_W + DIGIT_GAP, centerY);
}

void drawStackedTime(const DateTime& dt) {
  char hh[3], mm[3];
  snprintf(hh, sizeof(hh), "%02d", dt.hour);
  snprintf(mm, sizeof(mm), "%02d", dt.minute);

  drawTwoDigitsCentered(hh, TIME_CENTER_X, TIME_GROUP_CENTER_Y - TIME_ROW_GAP / 2);
  drawTwoDigitsCentered(mm, TIME_CENTER_X, TIME_GROUP_CENTER_Y + TIME_ROW_GAP / 2);
}

void drawFrame() {
  DateTime dt = nowDateTime();
  drawBackground();
  drawStackedTime(dt);
}

void setup() {
  pinMode(WIO_5S_PRESS, INPUT_PULLUP);

  tft.begin();
  tft.setRotation(3);
  tft.invertDisplay(false);
  tft.setSwapBytes(true);  // Required for RGB565 arrays generated on PC.

  localEpoch = compileEpoch();
  epochMillis = millis();
  drawFrame();

  syncNtp();
  drawFrame();
}

void loop() {
  DateTime dt = nowDateTime();
  if (dt.minute != lastDrawMinute) {
    drawFrame();
    lastDrawMinute = dt.minute;
  }

  if (millis() - lastSyncTry > RESYNC_MS) {
    syncNtp();
    drawFrame();
  }

  if (digitalRead(WIO_5S_PRESS) == LOW) {
    syncNtp();
    drawFrame();
    delay(280);
    while (digitalRead(WIO_5S_PRESS) == LOW) delay(10);
  }

  delay(20);
}
