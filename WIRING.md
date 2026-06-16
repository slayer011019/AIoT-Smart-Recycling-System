# Wiring Guide

모든 배선은 Raspberry Pi 전원을 끈 상태에서 진행하세요.

## Pin Map

BCM 번호와 physical pin 번호를 함께 사용합니다.

| Device | BCM GPIO | Physical Pin | Recommended Wire Color |
| --- | --- | --- | --- |
| Ultrasonic TRIG | GPIO23 | 16 | Yellow |
| Ultrasonic ECHO | GPIO24 | 18 | Orange |
| DHT DATA | GPIO4 | 7 | Green |
| I2C LCD SDA | GPIO2 | 3 | Blue |
| I2C LCD SCL | GPIO3 | 5 | Purple |
| Servo Signal | GPIO18 | 12 | White |
| VCC | 3.3V or 5V | sensor dependent | Red |
| GND | GND | any GND pin | Black |

## Important Warnings

- HC-SR04 ECHO is a 5V signal. Do not connect ECHO directly to GPIO24.
- Use a voltage divider before GPIO24.
- Servo power from Raspberry Pi 5V is not recommended. Use an external 5V supply if possible.
- If using external servo power, connect external GND and Raspberry Pi GND together.
- I2C LCD uses SDA=GPIO2 and SCL=GPIO3.

## HC-SR04 ECHO Voltage Divider

```text
HC-SR04 ECHO -> 1kΩ -> GPIO24 connection point -> 2kΩ -> GND
```

The GPIO24 connection point is between the 1kΩ and 2kΩ resistors.

## Servo External Power

```text
External 5V (+) -> Servo VCC
External GND   -> Servo GND
Raspberry Pi GND -> External GND
GPIO18 physical pin 12 -> Servo Signal
```

The common GND connection is required so the servo signal has the same reference voltage.

Servo VCC should use external 5V power.
External power GND must be connected to Raspberry Pi GND.
Servo signal uses BCM GPIO18, physical pin 12.

## Servo Pointer Behavior

The SG90 servo is used as a pointer arrow, not as a lid opener.

| Classification | Pointer Angle |
| --- | --- |
| general | 20° |
| plastic | 60° |
| can | 120° |
| bottle | 160° |
| unknown | 90° |

Physical arrow direction may require calibration. If the arrow points the wrong way, adjust `SERVO_POINTER_ANGLES` in `config.py`.

## Recommended Test Order

1. Raspberry Pi power off
2. Connect GND
3. Connect power wires
4. Connect TRIG/ECHO, including ECHO voltage divider
5. Connect DHT DATA
6. Connect I2C LCD SDA/SCL
7. Connect Servo Signal and external servo power
8. Power on Raspberry Pi
9. Run hardware checks
10. Run main application

```bash
python3 hardware_check.py --pinmap
python3 hardware_check.py --i2c
python3 hardware_check.py --ultrasonic
python3 hardware_check.py --dht
python3 hardware_check.py --lcd
python3 hardware_check.py --servo
python3 main.py
```
