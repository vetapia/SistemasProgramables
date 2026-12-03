import time
import math
from machine import Pin, I2C, ADC, PWM, Timer, time_pulse_us
from MPU6050 import MPU6050


class BrazaleteHAL:
    def __init__(self):
        # --- Parámetros de calibración ---
        self.MAX_INCLINACION_GRADOS = 45.0
        self.ZONA_MUERTA_GRADOS = 4.0

        self.VALOR_PLANO = 100
        self.VALOR_DOBLADO = 2000
        self.SUAVIZADO = 0.15

        # --- Inicialización de Sensores ---
        self.i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
        self.mpu = MPU6050(self.i2c)

        self.sensor_flex1 = ADC(Pin(34))
        self.sensor_flex1.atten(ADC.ATTN_11DB)
        self.sensor_flex1.width(ADC.WIDTH_12BIT)

        # HC-SR04 (ECHO en GPIO 17 con divisor de 3 resistencias de 1 kΩ)
        self.trig = Pin(16, Pin.OUT)
        self.trig.value(0)
        self.echo = Pin(17, Pin.IN)

        # --- Inicialización de Actuadores ---
        self.led_r = PWM(Pin(25), freq=1000, duty=0)
        self.led_g = PWM(Pin(26), freq=1000, duty=0)
        self.led_b = PWM(Pin(27), freq=1000, duty=0)

        self.buzzer = PWM(Pin(2), freq=1000, duty=0)
        self._buzzer_apagar_en = 0
        self.tones = []

        self._timer_laser = Timer(0)
        self._freq_laser = 0

        # --- Estados internos ---
        self.angulo_cero = 0.0
        self.flex1_crudo = self.sensor_flex1.read()
        self._flex1_suavizado = float(self.flex1_crudo)
        self._distancia_suavizada = 100.0

    # ================= SENSORES =================
    def _leer_angulo_crudo(self):
        acel = self.mpu.read_accel_data(g=True)
        return math.atan2(acel["y"], acel["z"]) * (180.0 / math.pi)

    def calibrar_centro(self, muestras=30):
        print("Mantén el brazo en posición neutra (centro)...")
        suma = 0.0
        for _ in range(muestras):
            suma += self._leer_angulo_crudo()
            time.sleep(0.02)
        self.angulo_cero = suma / muestras
        print(f"Centro calibrado en: {self.angulo_cero:.1f}°")

    def leer_inclinacion(self):
        angulo_actual = self._leer_angulo_crudo()
        delta = (angulo_actual - self.angulo_cero + 180.0) % 360.0 - 180.0

        if abs(delta) < self.ZONA_MUERTA_GRADOS:
            return 0.0

        inclinacion = delta / self.MAX_INCLINACION_GRADOS
        return max(-1.0, min(1.0, inclinacion))

    def leer_flex1(self):
        self.flex1_crudo = self.sensor_flex1.read()
        self._flex1_suavizado = (self.SUAVIZADO * self.flex1_crudo) + ((1.0 - self.SUAVIZADO) * self._flex1_suavizado)

        flexion = (self._flex1_suavizado - self.VALOR_PLANO) / (self.VALOR_DOBLADO - self.VALOR_PLANO)
        #return max(0.0, min(1.0, flexion)) * 100.0
        return self.flex1_crudo

    def leer_distancia(self):
        self.trig.value(0)
        time.sleep_us(2)
        self.trig.value(1)
        time.sleep_us(10)
        self.trig.value(0)

        # Timeout de 6000 us (~100 cm máx) para no retrasar los 20 FPS del UDP
        duracion = time_pulse_us(self.echo, 1, 6000)
        if duracion < 0:
            distancia = 100.0
        else:
            distancia = max(2.0, min(100.0, (duracion * 0.0343) / 2.0))

        self._distancia_suavizada = (0.4 * distancia) + (0.6 * self._distancia_suavizada)
        return round(self._distancia_suavizada, 1)

    # ================= ACTUADORES =================
    def set_color(self, r, g, b):
        # Compensa el rojo al 35% para equilibrar las resistencias de 220 ohms
        self.led_r.duty(int((r / 255) * 1023))
        self.led_g.duty(int((g / 255) * 1023))
        self.led_b.duty(int((b / 255) * 1023))

    def tocar_tono(self, frecuencia, duracion_ms):
        self.buzzer.freq(frecuencia)
        self.buzzer.duty(512)
        self._buzzer_apagar_en = time.ticks_add(time.ticks_ms(), duracion_ms)

    def tocar_melodia(self, melodie):
        if melodie == "intro":
            self.tones = [[440, 100], [880, 50], [1760, 500]]
        elif melodie == "connect":
            self.tones = [[880, 50], [1760, 100]]
        elif melodie == "alerta":
            self.tones = [[523, 120], [392, 180]]
        else:
            self.tones = [[1760, 50], [880, 100]]

        for i in self.tones:
            self.buzzer.duty(512)
            self.buzzer.freq(i[0])
            time.sleep_ms(i[1])
            self.buzzer.duty(0)
            time.sleep_ms(15)

    def _paso_laser(self, t):
        if self._freq_laser > 250:
            self.buzzer.freq(self._freq_laser)
            self._freq_laser -= 100
        else:
            self.buzzer.duty(0)
            t.deinit()

    def disparo_laser(self):
        self._freq_laser = 2800
        self.buzzer.duty(512)
        # Actualiza la frecuencia cada 6 ms en segundo plano sin bloquear los sensores
        self._timer_laser.init(period=6, mode=Timer.PERIODIC, callback=self._paso_laser)

    def actualizar(self):
        # Apaga el buzzer cuando vence su tiempo sin detener el ciclo principal
        if self.buzzer.duty() > 0 and time.ticks_diff(time.ticks_ms(), self._buzzer_apagar_en) >= 0:
            self.buzzer.duty(0)
