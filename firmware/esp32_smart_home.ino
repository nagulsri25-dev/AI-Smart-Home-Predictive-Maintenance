/*
  AI Smart Home - low-voltage DC appliance monitoring demo
  Sensors: MPU6050 (I2C), INA219 (I2C), DS18B20 (OneWire)
  Publishes JSON to MQTT topic smart-home/room1/telemetry.

  SAFETY: Use only an isolated low-voltage DC demonstration supply/load.
  Never connect this prototype directly to household AC/mains wiring.
*/
#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_INA219.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST = "192.168.1.100"; // Computer LAN IP running Mosquitto
const int MQTT_PORT = 1883;
const char* DEVICE_ID = "esp32-room1";
const char* MQTT_TOPIC = "smart-home/room1/telemetry";

#define ONE_WIRE_PIN 4
#define I2C_SDA 21
#define I2C_SCL 22

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);
Adafruit_MPU6050 mpu;
Adafruit_INA219 ina219;
OneWire oneWire(ONE_WIRE_PIN);
DallasTemperature tempSensor(&oneWire);

unsigned long lastPublish = 0;
const unsigned long PUBLISH_INTERVAL_MS = 2000;

void connectWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connected: " + WiFi.localIP().toString());
}

void connectMQTT() {
  while (!mqtt.connected()) {
    String clientId = String(DEVICE_ID) + "-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    Serial.print("Connecting to MQTT...");
    if (mqtt.connect(clientId.c_str())) {
      Serial.println("connected");
    } else {
      Serial.print("failed, state=");
      Serial.println(mqtt.state());
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin(I2C_SDA, I2C_SCL);

  if (!mpu.begin()) {
    Serial.println("MPU6050 not found. Check I2C wiring.");
    while (true) delay(1000);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  if (!ina219.begin()) {
    Serial.println("INA219 not found. Check I2C wiring.");
    while (true) delay(1000);
  }

  tempSensor.begin();
  connectWiFi();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setBufferSize(512);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!mqtt.connected()) connectMQTT();
  mqtt.loop();

  if (millis() - lastPublish >= PUBLISH_INTERVAL_MS) {
    lastPublish = millis();

    sensors_event_t accel, gyro, tempEvent;
    mpu.getEvent(&accel, &gyro, &tempEvent);

    tempSensor.requestTemperatures();
    float temperatureC = tempSensor.getTempCByIndex(0);
    if (temperatureC == DEVICE_DISCONNECTED_C) temperatureC = -127.0;

    float busVoltage = ina219.getBusVoltage_V();
    float currentMa = ina219.getCurrent_mA();

    // Simple short-window acceleration magnitude variation.
    // This is an indicative feature, not calibrated vibration analysis.
    float sumSq = 0.0;
    const int samples = 20;
    for (int i = 0; i < samples; i++) {
      sensors_event_t a, g, t;
      mpu.getEvent(&a, &g, &t);
      float magnitude = sqrt(a.acceleration.x * a.acceleration.x +
                             a.acceleration.y * a.acceleration.y +
                             a.acceleration.z * a.acceleration.z);
      float delta = magnitude - 9.80665;
      sumSq += delta * delta;
      delay(5);
    }
    float vibrationRms = sqrt(sumSq / samples);

    char payload[512];
    snprintf(payload, sizeof(payload),
      "{\"device_id\":\"%s\",\"timestamp_ms\":%lu,"
      "\"temperature_c\":%.2f,\"voltage_v\":%.3f,\"current_ma\":%.2f,"
      "\"accel_x\":%.4f,\"accel_y\":%.4f,\"accel_z\":%.4f,"
      "\"vibration_rms\":%.5f}",
      DEVICE_ID, millis(), temperatureC, busVoltage, currentMa,
      accel.acceleration.x, accel.acceleration.y, accel.acceleration.z,
      vibrationRms);

    mqtt.publish(MQTT_TOPIC, payload);
    Serial.println(payload);
  }
}
