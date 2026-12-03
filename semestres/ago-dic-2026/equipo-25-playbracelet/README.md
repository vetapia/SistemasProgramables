# PlayBracelet

![Estado](https://img.shields.io/badge/estado-en--desarrollo-yellow)
![Semestre](https://img.shields.io/badge/semestre-ago--dic--2026-blue)
![Materia](https://img.shields.io/badge/materia-Sistemas%20Programables-orange)

> **Semestre:** ago-dic-2026
> **Materia:** Sistemas Programables — ISC TecNM León
> **Integrantes:**

| Nombre | Matrícula | Rol | GitHub |
|--------|-----------|-----|--------|
| Alejandro Javier Rivera Romo | L23051134 | 🔧 Firmware ESP32, Servidor udp y Hardware | @AleRivera-proj |
| Leon Mateo Cuevas Miranda | L22240264 | 🧠 IA, Playtesting y Firebase |  |

---

## 📌 Descripción General

**PlayBracelet** es un ecosistema de videojuegos interactivos controlados mediante un brazalete inalámbrico, creado para ayudar a personas con afecciones o movilidad reducida en las articulaciones del brazo a estimular su movimiento activo. El proyecto resuelve la monotonía y la falta de constancia en las rutinas tradicionales de ejercicio articular, las cuales suelen resultar repetitivas y desmotivadoras para el usuario. A diferencia de los métodos convencionales o controles comerciales estándar, transforma el movimiento del brazo en mecánicas de juego dinámicas donde todos los parámetros —rangos de inclinación, niveles de flexión, distancia y retroalimentación visual o sonora— son completamente configurables según las capacidades físicas de cada persona.

### Esto se logra mediante:

- **¿A quién ayuda?**
  A personas que presentan dolor, rigidez, procesos de recuperación o limitaciones en las articulaciones del brazo (muñeca, codo y hombro) y necesitan ejercitar su movilidad de forma segura y progresiva.
- **¿Qué problema resuelve?**
  El abandono y la baja adherencia a las actividades de movilidad articular causados por el aburrimiento de los ejercicios repetitivos y la falta de estímulos inmediatos que reflejen el progreso del usuario.
- **¿Qué lo hace diferente?**
  - **Enfoque 100 % lúdico:** Sustituye las repeticiones mecánicas por videojuegos dinámicos que requieren movimientos reales del brazo para avanzar.
  - **Personalización total:** Todos los umbrales de sensores (giroscopio, flexión y proximidad), tiempos de respuesta y alertas (LED RGB y sonido) se ajustan al rango de movimiento cómodo y seguro de cada persona, evitando esfuerzos excesivos.
  - **Retroalimentación multisensorial en tiempo real:** Combina respuesta visual en pantalla con señales luminosas y auditivas directamente en el brazalete para reforzar cada logro durante la partida.
  - **Seguridad a prueba de situaciones de riesgo:**
  Incorpora un sensor ultrasónico configurable que mide la cercanía a paredes u obstáculos alrededor del brazo; si el espacio es muy reducido, alerta al jugador mediante el brazalete y en pantalla para que busque un área más amplia y ejercite sus articulaciones sin riesgo de golpes.

---

## 🏗️ Arquitectura del Sistema

![Arquitectura del sistema](hardware/diagrama_arquitectura.png)

## Protocolo de Comunicación UDP

A diferencia de una arquitectura basada en broker (como MQTT/Mosquitto), **playBracelet** emplea comunicación **UDP unidireccional punto a punto** sobre Wi-Fi local. Esta decisión elimina la latencia de intermediarios y permite transmitir el estado completo del brazalete hacia GameMaker a **20 FPS (cada 50 ms)** mediante paquetes **JSON** ligeros a través del puerto **6510**.

### Canales y Claves JSON

| Canal / Puerto | Dirección | Clave JSON | Tipo / Rango | Descripción |
| :--- | :--- | :--- | :--- | :--- |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `inclinacion` | `float` (`-1.0` a `1.0`) | Ángulo normalizado y suavizado del giroscopio MPU-6050 |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `flex1` | `float` (`0.0` a `1.0`) | Nivel de flexión normalizado del sensor resistivo (`GPIO 34`) |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `lugar_apretado` | `int` (`0` o `1`) | Alerta de seguridad (`1` cuando un obstáculo está por debajo del umbral configurado) |
| **Telemetría (`UDP 6510`)** | ESP32 → GameMaker | `distancia` | `float` (`2.0` a `100.0`) | Distancia en centímetros medida por el ultrasónico HC-SR04 |

### Estructura del Paquete

**Paquete de sensores (ESP32 → GameMaker, Puerto `6510`):**
```json
{
  "inclinacion": -0.342,
  "flex1": 0.68,
  "lugar_apretado": 0,
  "distancia": 54.2
}
```
---

## 🛠️ Hardware

| # | Componente | Tipo | Cantidad | Costo aprox. MXN |
|---|-----------|------|----------|-----------------|
| 1 | **ESP32 DevKit (30 pines)** | Microcontrolador | 1 | $120 |
| 2 | **MPU-6050 (GY-521)** — Giroscopio y acelerómetro | Sensor | 1 | $65 |
| 3 | **HC-SR04** — Sensor ultrasónico de proximidad | Sensor | 1 | $40 |
| 4 | **LED RGB (cátodo común)** | Actuador | 1 | $10 |
| 5 | **Buzzer pasivo (módulo de 3 pines)** | Actuador | 1 | $20 |
| 6 | **Sensor de flexión resistivo (Flex Sensor 2.2")** | Sensor / Componente estrella (No convencional) | 1 | $250 |
| 7 | **Alimentación y pasivos** (batería/power bank, interruptor `S1`, resistencias de `220 Ω`, `1 kΩ`, `2 kΩ` y `10 kΩ`) | Complementos | 1 kit | $110 |
| **Total** | | | | **~$615 MXN (< $800 MXN)** |
---
### Diagrama de conexiones
---
![Diagrama de conexiones](hardware/playBracelet_esquemático.png)

---

## 💻 Software y Firmware

### Requisitos previos

Este proyecto **no requiere un servidor Python en la PC, broker MQTT ni archivo `requirements.txt`**. Todo el procesamiento embebido utiliza módulos nativos incluidos en el firmware de **MicroPython**, mientras que la lógica del juego, la recepción UDP y la conexión con Firebase se ejecutan directamente dentro de **GameMaker Studio (GML)**.

- **Firmware en placa:** MicroPython cargado en el ESP32 (gestionado desde Thonny IDE).
- **Entorno en PC:** GameMaker Studio (con permiso de entrada UDP en el puerto `6510` en el Firewall de Windows).

### Cómo ejecutar el sistema completo

**1. Instalar dependencias y cargar firmware en el ESP32:**
Abrir Thonny → conectar el ESP32 → instalar la librería del **MPU-6050** en la placa (desde *Herramientas → Gestionar paquetes* o subiendo el módulo `.py` correspondiente) → actualizar `ssid`, `password` y `pc_ip` en `config.py` → guardar `config.py`, `hal.py` y `main.py` dentro del microcontrolador y reiniciarlo.

**2. Iniciar los videojuegos en GameMaker Studio:**
Abrir el proyecto en GameMaker → ejecutar el juego (`F5`). El objeto controlador comenzará a recibir los paquetes UDP del brazalete de forma automática a 20 FPS.

### Librerías y Módulos ESP32 (MicroPython — corren en la placa)

| Librería / Módulo | Origen | Uso |
|---------|---------|-----|
| `MPU6050` (driver IMU) | Externa (instalada en ESP32) | Lectura y comunicación I2C con el acelerómetro y giroscopio MPU-6050 |
| `hal.py` (`BrazaleteHAL`) | Módulo local | Capa de abstracción de hardware: calibración en reposo, filtros EMA, normalización de sensores y control local de LED RGB y buzzer |
| `config.py` (`ajustes`) | Módulo local | Almacena credenciales Wi-Fi (`ssid`, `password`), dirección IP de la PC (`pc_ip`) y puerto UDP (`pc_port`) |
| `machine` (`Pin`, `I2C`, `ADC`, `PWM`, `Timer`, `time_pulse_us`) | Nativa de MicroPython | Control de GPIO, bus I2C, lectura analógica (Flex 1), medición de pulso echo del HC-SR04 (sin driver externo) y señales PWM |
| `math` | Nativa de MicroPython | Cálculo trigonométrico (`atan2`) para obtener el ángulo de inclinación del brazo |
| `time` | Nativa de MicroPython | Pulsos de disparo en microsegundos (`sleep_us`), tiempos de calibración (`sleep_ms`) y cadencia del bucle (20 FPS) |
| `network` | Nativa de MicroPython | Conexión Wi-Fi en modo estación (`WLAN.STA_IF`) y reconexión automática ante pérdida de señal |
| `socket` | Nativa de MicroPython | Envío de paquetes UDP de telemetría hacia GameMaker (puerto `6510`) |
| `ujson` | Nativa de MicroPython | Serialización de lecturas de sensores y alertas en formato JSON |
| `gc` | Nativa de MicroPython | Recolección periódica de basura para liberar memoria RAM durante partidas prolongadas |

### Módulos en PC (GameMaker Studio — corren en GML)

| Módulo / Funcionalidad | Tipo | Uso |
|---------|---------|-----|
| Networking (`UDP Sockets`) | Nativo GML | Recepción asíncrona de telemetría desde el brazalete en el puerto `6510` (`Async - Networking`) |
| Buffers y JSON (`json_parse`) | Nativo GML | Lectura de paquetes entrantes en memoria (`buffer_read`) y conversión de estructuras JSON |
| Cliente REST (`Async - HTTP`) | Nativo GML | Consulta y registro asíncrono de puntuaciones máximas en la nube de Firebase (`http_get` / `http_post_string`) |

## 🧠 Inteligencia Artificial

--- Pendiente ---
- **Modelo:** _(OpenCV / MediaPipe / TensorFlow Lite / otro)_
- **Qué detecta:** _(descripción de la tarea de clasificación o detección)_
- **Cómo toma decisiones:** _(lógica: si detecta X → publica cmd Y)_
- **Confianza mínima aceptada:** _%_

---

## 🎥 Demostración

**Video demostrativo (YouTube):** [▶️ Pendiente](https://youtube.com/watch?v=XXXXXXXX)

### Fotos del prototipo final

| Vista frontal | Vista interna | Sistema en operación |
|--------------|---------------|----------------------|
| ![frontal](media/prototipo-frontal.jpg) | ![interna](media/prototipo-interno.jpg) | ![operacion](media/sistema-operacion.jpg) |

---

## 📋 HAL — Hardware Abstraction Layer

| # | Componente | Pin ESP32 | Canal / Disparador | Unidad | Rango válido |
|---|-----------|-----------|------------------------|--------|-------------|
| 1 | **MPU-6050** (Giroscopio / Acelerómetro) | `SDA: GPIO 21`, `SCL: GPIO 22` (I2C) | `UDP :6510` → `"inclinacion"` | Normalizado (adimensional) | `-1.0` a `1.0` (suavizado EMA) |
| 2 | **Flex Sensor 1** (Sensor de flexión) | `GPIO 34` (ADC + divisor `10 kΩ`) | `UDP :6510` → `"flex1"` | Normalizado (adimensional) | `0.0` a `1.0` (`0`–`4095` crudo ADC) |
| 3 | **HC-SR04** (Sensor ultrasónico) | `TRIG: GPIO 16`, `ECHO: GPIO 17` (divisor `1 kΩ / 2 kΩ`) | `UDP :6510` → `"distancia"` / `"lugar_apretado"` | Centímetros (`cm`) / Estado lógico | `2.0` a `100.0 cm` / `0` o `1` (alerta `< 30 cm`) |
| 4 | **LED RGB** (Cátodo común) | `R: GPIO 25`, `G: GPIO 26`, `B: GPIO 27` (PWM + `220 Ω`) | Local en ESP32 (estado Wi-Fi, calibración y alerta `lugar_apretado`) | Intensidad RGB (8 bits/canal) | `[0–255, 0–255, 0–255]` |
| 5 | **Buzzer Pasivo** (3 pines, modo 2 pines) | `GPIO 2` (PWM, pin `S` + `100–220 Ω`) | Local en ESP32 (inicio, conexión y alerta `lugar_apretado`) | Frecuencia (`Hz`) y tiempo (`ms`) | `0` a `5000 Hz` / melodías internas |

---

## 🔥 Esquema Firebase (Cloud Firestore)

A diferencia de las lecturas de sensores (que viajan exclusivamente por red local UDP para mantener baja latencia), **playBracelet** utiliza **Cloud Firestore** para almacenar de forma persistente las puntuaciones máximas alcanzadas en cada videojuego desde GameMaker Studio.

```text
(default) [Cloud Firestore]
 └── 📁 Records (Colección)
      └── 📄 Games (Documento)
           ├── Game 1: 0   (number — Puntuación máxima del Minijuego 1)
           └── Game 2: 0   (number — Puntuación máxima del Minijuego 2)
```
---

## ⚠️ Retos técnicos encontrados

_(Llenar al finalizar el proyecto — esta sección alimenta las conclusiones del reporte)_

1.
2.
3.

---

*Sistemas Programables · ISC TecNM León · ago-dic-2026*