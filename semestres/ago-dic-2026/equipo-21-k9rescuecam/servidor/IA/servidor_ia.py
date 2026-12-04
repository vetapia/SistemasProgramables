# ============================================
# Proyecto: K9-Locate & Care (K9 Rescue Cam)
# Archivo:   servidor_ia.py
# Objetivo: Crea el servidor con el cual la IA analizara los rostros.
# Equipo: Monserrat Lagos Guerrero (23240348), Ian Alberto Vargas Martínez (23240371)
# Materia: Sistemas Programables — ISC TecNM León 
# Semestre: ago-dic-2026
# ============================================
import json
import os
import socket
import threading
import time
import cv2
import numpy as np
import requests
import paho.mqtt.client as mqtt
from requests.adapters import HTTPAdapter
from flask import Flask, Response, jsonify, send_from_directory
from flask_cors import CORS
from analizador_ia import AnalizadorIA
from controlador_arnes import ControladorArnes

# ================= CONFIGURACIÓN DE RED Y MQTT =================
IP_CAMARA = "192.168.137.218"   # Actualiza si cambia la IP en tu Hotspot
IP_PRINCIPAL = "192.168.137.29"  # Actualiza si cambia la IP en tu Hotspot
IP_HOTSPOT_PC = "192.168.137.1"
CARPETA_INDEX = os.path.dirname(os.path.abspath(__file__))

# Similitud biométrica SFace (0.0 a 1.0): >= 0.42 entra como familiar, >= 0.37 se mantiene
UMBRAL_ENTRADA = 0.42
UMBRAL_ACTIVO = 0.37
TIEMPO_CONFIRMACION_DESCONOCIDO = 10.0

MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
TOPIC_TELEMETRIA = "k9locate_cookie/telemetria"
TOPIC_COMANDOS = "k9locate_cookie/comandos"


class AdaptadorInterfazLocal(HTTPAdapter):
    def __init__(self, ip_origen, **kwargs):
        self.source_address = (ip_origen, 0)
        super().__init__(**kwargs)

    def init_poolmanager(self, *args, **kwargs):
        kwargs["source_address"] = self.source_address
        return super().init_poolmanager(*args, **kwargs)


def _crear_sesion_local():
    sesion = requests.Session()
    sesion.trust_env = False
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind((IP_HOTSPOT_PC, 0))
        s.close()
        sesion.mount("http://192.168.137.", AdaptadorInterfazLocal(IP_HOTSPOT_PC))
        print(f"[INFO] Enlazado directamente a interfaz Hotspot ({IP_HOTSPOT_PC})")
    except Exception:
        pass
    return sesion


app = Flask(__name__)
CORS(app)

ia = AnalizadorIA(
    umbral_confianza=UMBRAL_ENTRADA,
    umbral_mantener=UMBRAL_ACTIVO,
    ventana_votos=5,
)
arnes = ControladorArnes(IP_PRINCIPAL)

frame_actual = None
lock_frame = threading.Lock()

inicio_desconocido = None
ultimo_visto_desconocido = 0.0
cooldown_alerta = 0
alerta_id_actual = 0

estado_ia = {
    "detectado": False,
    "es_familiar": False,
    "nombre": None,
    "buzzer_alerta": False,
    "alerta_id": 0,
    "mensaje": "IA: Buscando rostros...",
}

estado_mqtt = {
    "conectado": False,
    "broker": MQTT_BROKER,
    "topic_telemetria": TOPIC_TELEMETRIA,
    "topic_comandos": TOPIC_COMANDOS,
    "ultima_telemetria": {},
    "ultimo_comando": None,
}


def _on_connect(client, userdata, flags, reason_code, properties=None):
    estado_mqtt["conectado"] = True
    client.subscribe(TOPIC_TELEMETRIA)
    print(f"[✓ MQTT] Conectado a {MQTT_BROKER} | Suscrito a '{TOPIC_TELEMETRIA}'")


def _on_disconnect(client, userdata, flags, reason_code, properties=None):
    estado_mqtt["conectado"] = False
    print("[!] Desconectado del broker MQTT, reintentando...")


def _on_message(client, userdata, msg):
    try:
        texto = msg.payload.decode("utf-8", "ignore")
        datos = json.loads(texto)
        estado_mqtt["ultima_telemetria"] = datos
    except Exception:
        pass


try:
    cliente_mqtt = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="k9locate_servidor_ia"
    )
except AttributeError:
    cliente_mqtt = mqtt.Client(client_id="k9locate_servidor_ia")

cliente_mqtt.on_connect = _on_connect
cliente_mqtt.on_disconnect = _on_disconnect
cliente_mqtt.on_message = _on_message


def iniciar_mqtt():
    try:
        cliente_mqtt.connect_async(MQTT_BROKER, MQTT_PORT, keepalive=30)
        cliente_mqtt.loop_start()
    except Exception as e:
        print(f"[X MQTT] Error iniciando cliente MQTT: {e}")


def publicar_comando_mqtt(comando):
    estado_mqtt["ultimo_comando"] = comando
    if estado_mqtt["conectado"]:
        try:
            cliente_mqtt.publish(TOPIC_COMANDOS, comando)
            print(f"[MQTT TX] Publicado en '{TOPIC_COMANDOS}': {comando}")
        except Exception as e:
            print(f"[X MQTT] Error publicando comando: {e}")


def hilo_captura_fotos():
    global frame_actual, estado_ia, inicio_desconocido, ultimo_visto_desconocido, cooldown_alerta, alerta_id_actual
    url_foto = f"http://{IP_CAMARA}:8080/foto"
    sesion = _crear_sesion_local()
    ultimo_log_error = 0

    print("[INFO] Hilo de captura por fotos individuales iniciado.")

    while True:
        try:
            res = sesion.get(
                url_foto,
                timeout=(3.0, 4.0),
                headers={"Connection": "close"},
            )
            if res.status_code == 200:
                img_np = np.frombuffer(res.content, dtype=np.uint8)
                cuadro = cv2.imdecode(img_np, cv2.IMREAD_COLOR)

                if cuadro is not None:
                    hay_persona, conocida, imagen_dibujada = ia.evaluar_rostro(cuadro)
                    tiempo_actual = time.time()

                    if hay_persona:
                        if conocida:
                            nombre_persona = ia.ultimo_nombre or "Familiar"
                            inicio_desconocido = None
                            estado_ia["nombre"] = nombre_persona
                            estado_ia["mensaje"] = f"IA: Familiar detectado ({nombre_persona})"
                            estado_ia["detectado"] = True
                            estado_ia["es_familiar"] = True
                        else:
                            if inicio_desconocido is None:
                                inicio_desconocido = tiempo_actual
                            ultimo_visto_desconocido = tiempo_actual

                            segundos_analizando = tiempo_actual - inicio_desconocido
                            estado_ia["nombre"] = None
                            estado_ia["detectado"] = True
                            estado_ia["es_familiar"] = False

                            if segundos_analizando < TIEMPO_CONFIRMACION_DESCONOCIDO:
                                estado_ia["mensaje"] = (
                                    f"IA: Analizando sujeto... ({int(segundos_analizando)}s / {int(TIEMPO_CONFIRMACION_DESCONOCIDO)}s)"
                                )
                            else:
                                estado_ia["mensaje"] = "¡ALERTA: Persona Desconocida!"
                                if tiempo_actual - cooldown_alerta > TIEMPO_CONFIRMACION_DESCONOCIDO:
                                    alerta_id_actual += 1
                                    estado_ia["buzzer_alerta"] = True
                                    estado_ia["alerta_id"] = alerta_id_actual
                                    print(
                                        "[¡ALERTA!] Persona desconocida confirmada tras 10s. Activando buzzer..."
                                    )
                                    publicar_comando_mqtt("buzzer_on")
                                    threading.Thread(
                                        target=lambda: (
                                            arnes.enviar_comando("buzzer_on"),
                                            time.sleep(0.3),
                                            publicar_comando_mqtt("vibrar_pulso"),
                                            arnes.enviar_comando("vibrar_pulso"),
                                        ),
                                        daemon=True,
                                    ).start()
                                    cooldown_alerta = tiempo_actual
                    else:
                        if (
                            inicio_desconocido is not None
                            and (tiempo_actual - ultimo_visto_desconocido) > 1.5
                        ):
                            inicio_desconocido = None

                        estado_ia["nombre"] = None
                        if inicio_desconocido is None:
                            estado_ia["mensaje"] = "IA: Buscando rostros..."
                        estado_ia["detectado"] = False
                        estado_ia["es_familiar"] = False

                    with lock_frame:
                        frame_actual = imagen_dibujada.copy()
            else:
                time.sleep(0.1)
        except Exception as e:
            if time.time() - ultimo_log_error > 4:
                print(f"[WARN CAM] Reintentando conexión con {IP_CAMARA}: {e}")
                ultimo_log_error = time.time()
            time.sleep(0.15)

        time.sleep(0.15)


def generar_frames():
    global frame_actual
    while True:
        with lock_frame:
            if frame_actual is None:
                img_vacia = np.zeros((240, 320, 3), dtype=np.uint8)
                cv2.putText(
                    img_vacia,
                    "Conectando...",
                    (80, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    1,
                )
                ret, buffer = cv2.imencode(".jpg", img_vacia)
            else:
                ret, buffer = cv2.imencode(
                    ".jpg", frame_actual, [cv2.IMWRITE_JPEG_QUALITY, 80]
                )

            frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
        )
        time.sleep(0.04)


@app.route("/")
def inicio():
    return send_from_directory(CARPETA_INDEX, "index.html")


@app.route("/video_ia")
def video_ia():
    return Response(
        generar_frames(), mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/estado_ia")
def get_estado_ia():
    return jsonify(estado_ia)


@app.route("/estado_mqtt")
def get_estado_mqtt():
    return jsonify(estado_mqtt)


@app.route("/mqtt_comando/<accion>", methods=["GET", "POST"])
def enviar_mqtt_web(accion):
    publicar_comando_mqtt(accion)
    return jsonify({"ok": True, "comando": accion})


@app.route("/apagar_alerta_ia", methods=["GET", "POST"])
def apagar_alerta_ia():
    global inicio_desconocido, cooldown_alerta
    estado_ia["buzzer_alerta"] = False
    inicio_desconocido = None
    cooldown_alerta = time.time()
    publicar_comando_mqtt("buzzer_off")
    threading.Thread(
        target=lambda: arnes.enviar_comando("buzzer_off"),
        daemon=True,
    ).start()
    print("[INFO] Alerta de buzzer apagada (MQTT + HTTP).")
    return jsonify({"ok": True})


if __name__ == "__main__":
    print("==================================================")
    print(" SERVIDOR IA K9-LOCATE (BIOMETRÍA SFACE + MQTT)")
    print(f" Similitud Entrada: {UMBRAL_ENTRADA} | Activo: {UMBRAL_ACTIVO}")
    print(f" Espera confirmación desconocido: {TIEMPO_CONFIRMACION_DESCONOCIDO}s")
    print(f" Broker MQTT: {MQTT_BROKER}:{MQTT_PORT}")
    print(f" ESP32-CAM: http://{IP_CAMARA}:8080/foto")
    print(" URL Laptop: http://localhost:5000/")
    print("==================================================")

    iniciar_mqtt()
    t = threading.Thread(target=hilo_captura_fotos, daemon=True)
    t.start()

    app.run(host="0.0.0.0", port=5000, threaded=True)