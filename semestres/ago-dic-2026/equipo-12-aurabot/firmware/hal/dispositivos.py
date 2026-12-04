# ============================================
# Proyecto:  AuraBot — Asistente Interactivo de Escritorio
# Archivo:   hal/dispositivos.py
# Objetivo:  Capa de Abstracción de Hardware (HAL) para lectura filtrada de
#            sensores (PIR, HC-SR04, LDR) y control de actuadores (Servos SG90, OLED)
# Equipo:    Sandoval Cuevas Pedro (23240325), Taboada Ramírez Salvador (23240999),
#            Barroso Garcia Braulio Axel (23240327)
# Materia:   Sistemas Programables — ISC TecNM León
# Semestre:  ago-dic-2026
# ============================================

from machine import Pin, PWM, ADC, I2C, time_pulse_us
import time
import ssd1306

class GestorSensores:
    def __init__(self):
        self.pir = Pin(13, Pin.IN)
        self.trig = Pin(26, Pin.OUT)
        self.echo = Pin(25, Pin.IN)
        self.ldr = ADC(Pin(34))
        self.ldr.atten(ADC.ATTN_11DB)
        
        self.historial_distancia = [200] * 5
        self.historial_luz = [2048] * 5
        self.indice = 0

    def medir_distancia(self):
        self.trig.value(0)
        time.sleep_us(2)
        self.trig.value(1)
        time.sleep_us(10)
        self.trig.value(0)
        duracion = time_pulse_us(self.echo, 1, 30000)
        if duracion > 0:
            return (duracion * 0.0343) / 2
        return -1

    def actualizar_promedios(self):
        dist_actual = self.medir_distancia()
        luz_actual = self.ldr.read()
        
        if dist_actual > 0:
            self.historial_distancia[self.indice] = dist_actual
        self.historial_luz[self.indice] = luz_actual
        
        self.indice = (self.indice + 1) % 5

    def obtener_resumen_sensores(self):
        self.actualizar_promedios()
        distancia_promedio = sum(self.historial_distancia) / 5
        luz_promedio = sum(self.historial_luz) / 5
        luz_porcentaje = 100 - int((luz_promedio / 4095.0) * 100)
        
        return {
            "pir": self.pir.value(),
            "distancia_cm": round(distancia_promedio, 1),
            "luz_porcentaje": luz_porcentaje
        }

class GestorActuadores:
    def __init__(self):
        self.servo_der = PWM(Pin(18), freq=50)
        self.servo_izq = PWM(Pin(19), freq=50)
        self.servo_cabeza = PWM(Pin(27), freq=50)
        
        try:
            self.i2c = I2C(0, scl=Pin(22), sda=Pin(21))
            self.oled = ssd1306.SSD1306_I2C(128, 64, self.i2c)
            self.oled_disponible = True
        except Exception:
            self.oled_disponible = False
            
        self.estado_seguro()

    def _angulo_a_ns(self, grados):
        min_ns = 500000
        max_ns = 2400000
        grados = max(60, min(120, grados))
        return int(min_ns + (grados / 180) * (max_ns - min_ns))

    def mover_brazos(self, grados_der, grados_izq=None):
        # Si no se indica ángulo izquierdo, aplica el espejo automático (180 - grados_der)
        if grados_izq is None:
            grados_izq = 180 - grados_der
        self.servo_der.duty_ns(self._angulo_a_ns(grados_der))
        self.servo_izq.duty_ns(self._angulo_a_ns(grados_izq))

    def mover_cabeza(self, grados):
        self.servo_cabeza.duty_ns(self._angulo_a_ns(grados))

    def controlar_servo(self, comando):
        if comando == "saludar":
            self.mover_brazos(60)
            self.mover_cabeza(75)   # Inclina o gira la cabeza hacia un lado
            time.sleep(0.25)
            
            self.mover_brazos(120)
            self.mover_cabeza(105)  # Inclina o gira hacia el lado opuesto
            time.sleep(0.25)
            
            self.mover_brazos(90)
            self.mover_cabeza(90)   # Regresa la cabeza al centro
        else:
            self.mover_brazos(90)
            self.mover_cabeza(90)

    def controlar_oled(self, expresion):
        if not self.oled_disponible:
            return
        self.oled.fill(0)
        if expresion == "feliz":
            self.oled.text("^   ^", 40, 20)
            self.oled.text("\\___/", 40, 40)
        elif expresion == "neutral":
            self.oled.text("-   -", 40, 20)
            self.oled.text(" --- ", 40, 40)
        elif expresion != "apagada":
            self.oled.text(str(expresion)[:16], 4, 28)
        self.oled.show()

    def estado_seguro(self):
        self.controlar_servo("reposo")
        self.controlar_oled("neutral")