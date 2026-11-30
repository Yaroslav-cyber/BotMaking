#!/usr/bin/env python3

import time
import math
from ev3dev2.motor import *
from ev3dev2.sound import Sound
from ev3dev2.button import Button
from ev3dev2.sensor import *
from ev3dev2.sensor.lego import *
from ev3dev2.sensor.virtual import *

# ==========================================
# ДАТЧИКИ И МОТОРЫ
# ==========================================

motorA = LargeMotor(OUTPUT_A)
motorB = LargeMotor(OUTPUT_B)

left_motor = motorA
right_motor = motorB

tank_drive = MoveTank(OUTPUT_A, OUTPUT_B)
steering_drive = MoveSteering(OUTPUT_A, OUTPUT_B)

spkr = Sound()
btn = Button()
radio = Radio()
obtr = ObjectTracker()

color_sensor_in1 = ColorSensor(INPUT_1)
color_sensor_in2 = ColorSensor(INPUT_2)
color_sensor_in3 = ColorSensor(INPUT_3)

ultrasonic_sensor_in4 = UltrasonicSensor(INPUT_4)
gyro_sensor_in5 = GyroSensor(INPUT_5)
gps_sensor_in6 = GPSSensor(INPUT_6)

ultrasonic_sensor_in7 = UltrasonicSensor(INPUT_7)
ultrasonic_sensor_in8 = UltrasonicSensor(INPUT_8)

motorC = LargeMotor(OUTPUT_C)  # Arm
motorD = LargeMotor(OUTPUT_D)  # Swivel
motorE = LargeMotor(OUTPUT_E)  # Magnet

# ==========================================
# ПЕРЕМЕННЫЕ
# ==========================================

Start_Time = None
Align = None
Timer = None
Correction = None
Color = None

Current_Action = None

# ==========================================
# ЖУРНАЛ ДЕЙСТВИЙ
# ==========================================

def Log_Action(action):
    global Current_Action

    if Current_Action != action:
        if Current_Action is None:
            print(action)
        else:
            print(f'{Current_Action} -> {action}')

        Current_Action = action


# ==========================================
# ПОВОРОТ НАПРАВО
# ==========================================

def Right():
    Log_Action('Поворот направо')

    while gyro_sensor_in5.angle < 85:
        tank_drive.on(10, -10)

    tank_drive.off(brake=True)
    time.sleep(0.2)

    while gyro_sensor_in5.angle != 90:
        if gyro_sensor_in5.angle < 90:
            tank_drive.on(1, -1)
        elif gyro_sensor_in5.angle > 90:
            tank_drive.on(-1, 1)

    tank_drive.off(brake=True)
    gyro_sensor_in5.reset()


# ==========================================
# ПОВОРОТ НАЛЕВО
# ==========================================

def Left():
    Log_Action('Поворот налево')

    while gyro_sensor_in5.angle > -85:
        tank_drive.on(-10, 10)

    tank_drive.off(brake=True)
    time.sleep(0.2)

    while gyro_sensor_in5.angle != -90:
        if gyro_sensor_in5.angle > -90:
            tank_drive.on(-1, 1)
        elif gyro_sensor_in5.angle < -90:
            tank_drive.on(1, -1)

    tank_drive.off(brake=True)
    gyro_sensor_in5.reset()


# ==========================================
# РАЗВОРОТ НА 180 ГРАДУСОВ
# ==========================================

def Turn_180():
    Log_Action('Разворот на 180°')

    while gyro_sensor_in5.angle < 180:
        tank_drive.on(10, -10)

    tank_drive.off(brake=True)
    time.sleep(0.2)

    while gyro_sensor_in5.angle != 180:
        if gyro_sensor_in5.angle < 180:
            tank_drive.on(1, -1)
        elif gyro_sensor_in5.angle > 180:
            tank_drive.on(-1, 1)

    tank_drive.off(brake=True)
    gyro_sensor_in5.reset()


# ==========================================
# ДВИЖЕНИЕ ВПЕРЁД И ПОИСК КУБА
# ==========================================

def Forward():
    global Start_Time, Color

    Log_Action('Движение вперёд')

    Time_Function()

    while ultrasonic_sensor_in4.distance_centimeters > 14:

        # Проверка переднего цветового датчика
        if color_sensor_in3.color_name == 'Blue':

            Log_Action('Обнаружен синий куб')

            Log_Action('Включение магнита')
            motorE.on(20)

            time.sleep(1)

            Log_Action('Захват куба и подъём механизма')
            motorC.on_to_position(10, 90)

            tank_drive.off(brake=True)

            Log_Action('Куб захвачен')

            return

        tank_drive.on(20, 20)

        # Проверка бокового прохода
        if (ultrasonic_sensor_in7.distance_centimeters > 40
                and 3 + Start_Time < time.time()):

            Log_Action('Корректировка движения')

            tank_drive.on_for_seconds(15, 15, 1)
            break

    tank_drive.off(brake=True)


# ==========================================
# ТАЙМЕР
# ==========================================

def Time_Function():
    global Start_Time

    Start_Time = time.time()


# ==========================================
# ЗАПУСК РОБОТА
# ==========================================

Time_Function()
Timer = time.time()

Log_Action('Робот запущен')

while True:

    # Движение вперёд
    Forward()

    # Проверка цветовых датчиков на точке выгрузки
    if (color_sensor_in1.color_name == 'Blue'
            or color_sensor_in2.color_name == 'Blue'):

        Log_Action('Выгрузка куба')

        motorC.on_to_position(10, 0)
        time.sleep(3)

        motorE.off(brake=True)

        tank_drive.off(brake=True)

        Timer = time.time() - Timer

        print('Время выполнения:', round(Timer, 2), 'с')

        Log_Action('Миссия завершена')

        break

    # Проверка правого прохода
    if ultrasonic_sensor_in7.distance_centimeters > 30:

        Right()

    # Проверка левого прохода
    elif ultrasonic_sensor_in8.distance_centimeters > 30:

        Left()

    # Если все три направления заблокированы
    elif (ultrasonic_sensor_in7.distance_centimeters < 23
            and ultrasonic_sensor_in8.distance_centimeters < 23
            and ultrasonic_sensor_in4.distance_centimeters < 23):

        Turn_180()

    else:

        Log_Action('Ошибка: проход не найден')
