### Mapa de Hardware (`BrazaleteHAL`)

| Componente | Pines en ESP32 | Señal / Protocolo | Dato entregado / Acción |
| :--- | :--- | :--- | :--- |
| **MPU-6050** (Giroscopio / Acelerómetro) | `SDA: GPIO 21`, `SCL: GPIO 22` | Bus I2C (`400 kHz`, addr `0x68`) | Inclinación normalizada (`-1.0` a `1.0`) |
| **Sensor Flex 1** | `GPIO 34` (divisor `10 kΩ`) | Entrada analógica ADC (`12 bits`) | Nivel de flexión normalizado (`0.0` a `1.0`) |
| **HC-SR04 (Ultrasónico)** | TRIG: GPIO 16, ECHO: GPIO 17 | Pulsos digitales (divisor 1 kΩ / 2 kΩ) | Distancia a obstáculos (2.0 a 100.0 cm) para detectar espacio reducido |
| **LED RGB** (Cátodo común) | `R: 25`, `G: 26`, `B: 27` | Salida PWM (`1000 Hz`) | Retroalimentación visual RGB (`0–255`) |
| **Buzzer Pasivo** | `GPIO 2` | Salida PWM (`2000 Hz`) + `Timer(0)` | Tonos, melodías y efecto láser sin bloqueo |

### Interfaz Pública de `BrazaleteHAL`

* **`calibrar_centro(muestras=30)`:** Captura el estado inicial en reposo para fijar el punto cero de inclinación y flexión.
* **`actualizar()`:** Lee los sensores físicos y aplica los filtros de suavizado y normalización en cada iteración del bucle.
* **`leer_inclinacion()` / `leer_flex1()` / `leer_distancia()`:** Devuelven las métricas procesadas listas para empaquetarse en JSON y enviarse a GameMaker.
* **`set_color(r, g, b)`:** Controla el color e intensidad del LED RGB aceptando valores de `0` a `255` por canal.
* **`tocar_tono(freq, duracion_ms)` / `tocar_melodia(nombre)` / `disparo_laser()`:** Generan señales auditivas de retroalimentación mediante ondas cuadradas PWM.