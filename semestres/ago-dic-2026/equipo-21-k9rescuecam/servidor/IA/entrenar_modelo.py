# ============================================
# Proyecto: K9-Locate & Care (K9 Rescue Cam)
# Archivo:   entrenar_modelo.py
# Objetivo:  Entrenar y generar el modelo de reconocimiento facial 
# Equipo: Monserrat Lagos Guerrero (23240348), Ian Alberto Vargas Martínez (23240371)
# Materia: Sistemas Programables — ISC TecNM León 
# Semestre: ago-dic-2026
# ============================================
import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Entrena estrictamente solo a Monse (1) e Ian (2)
personas = {
    os.path.join(BASE_DIR, "dataset", "Monserrat"): 1,
    os.path.join(BASE_DIR, "dataset", "Ian"): 2,
}

caras = []
etiquetas = []
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

print("Entrenando modelo exclusivo para Monse e Ian...")

for ruta_carpeta, id_persona in personas.items():
    if os.path.exists(ruta_carpeta):
        for nombre_foto in sorted(os.listdir(ruta_carpeta)):
            if not nombre_foto.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            ruta_foto = os.path.join(ruta_carpeta, nombre_foto)
            imagen = cv2.imread(ruta_foto, cv2.IMREAD_GRAYSCALE)
            if imagen is not None:
                base = cv2.resize(imagen, (120, 120), interpolation=cv2.INTER_LINEAR)
                base_eq = clahe.apply(base)
                base_blur = cv2.GaussianBlur(base_eq, (3, 3), 0)

                caras.append(base_blur)
                etiquetas.append(id_persona)

                espejo = cv2.flip(base_blur, 1)
                caras.append(espejo)
                etiquetas.append(id_persona)

if len(caras) > 0:
    reconocedor = cv2.face.LBPHFaceRecognizer_create(
        radius=1, neighbors=8, grid_x=8, grid_y=8
    )
    reconocedor.train(caras, np.array(etiquetas))
    ruta_salida = os.path.join(BASE_DIR, "modelo_rostros.xml")
    reconocedor.write(ruta_salida)
    print(
        f"¡Modelo entrenado con éxito ({len(caras)} muestras solo de Monse e Ian)!"
    )
else:
    print("[!] Error: No se encontraron fotos en dataset/Monserrat ni dataset/Ian.")