# Wiring guide (conceptual)

Use an ESP32 DevKit with 3.3 V logic. Check the exact breakout-board documentation before connecting power.

## Shared I2C bus
- ESP32 GPIO21 (SDA) -> MPU6050 SDA and INA219 SDA
- ESP32 GPIO22 (SCL) -> MPU6050 SCL and INA219 SCL
- ESP32 GND -> both sensor GND pins
- Sensor VCC -> the voltage specified by the breakout board. Prefer 3.3 V-compatible modules.

## DS18B20
- DATA -> ESP32 GPIO4
- VDD -> 3.3 V
- GND -> GND
- 4.7 kΩ pull-up resistor between DATA and 3.3 V

## INA219 and DC demonstration load
The INA219 is placed in series with the positive side of the isolated low-voltage DC load supply according to the breakout board's VIN+ and VIN- labels. Follow the INA219 module documentation. Do not exceed its voltage/current ratings. Keep the ESP32 and sensor grounds common where required by the chosen module arrangement.

## Important
This is not a mains wiring diagram. Do not attach the INA219 or breadboard to household AC. Use only a small, isolated, current-limited DC supply and a suitable low-voltage fan/motor. Ask a qualified supervisor to check the circuit before powering it.
