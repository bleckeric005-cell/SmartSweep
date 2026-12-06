# ===== SmartSweep - programme principal (PC) =====
# Webcam -> modèle IA -> envoi de 'B' ou 'M' à l'Arduino
# + affichage des niveaux de remplissage envoyés par l'Arduino.

import time
import cv2
import numpy as np
import serial
import serial.tools.list_ports
import tensorflow as tf
# ----- Réglages -----
PORT = "COM11"                       # port de l'Arduino (Arduino IDE > Outils > Port)
CAMERA = 0                          # 0 ou 1 selon ta webcam
MODELE = "smartsweep_model.keras"
CLASSES = ["AUTRE", "BOUTEILLE_PLASTIQUE", "MOUCHOIR"]  # ordre affiché par entrainer_modele.py
SEUIL_CONFIANCE = 0.85              # le modèle doit être sûr à 85 % minimum
IMAGES_STABLES = 5                  # même réponse sur 5 images d'affilée avant de trier
PAUSE_APRES_TRI = 3.0               # secondes d'attente après un tri

# ----- Démarrage -----
print("Chargement du modèle...")
modele = tf.keras.models.load_model(MODELE)

try:
    arduino = serial.Serial(PORT, 9600, timeout=0.05)
except serial.SerialException:
    print(f"Impossible d'ouvrir {PORT}. Ports disponibles :")
    for p in serial.tools.list_ports.comports():
        print("  ", p.device, "-", p.description)
    print("Vérifie aussi que le Moniteur série de l'Arduino IDE est FERMÉ.")
    exit()
time.sleep(2)  # l'Arduino redémarre quand on ouvre le port

cam = cv2.VideoCapture(CAMERA, cv2.CAP_DSHOW)
if not cam.isOpened():
    print("Caméra introuvable : vérifie le port USB")
    exit()

derniere_classe = None
compteur = 0
fin_pause = 0
niveaux = "Niveaux : en attente..."

print("SmartSweep démarré. Touche q pour quitter.")

while True:
    ok, image = cam.read()
    if not ok:
        print("Caméra perdue (port USB ?)")
        break

    # 1. Lire les messages de l'Arduino
    while arduino.in_waiting:
        ligne = arduino.readline().decode(errors="ignore").strip()
        if ligne.startswith("NIVEAU:"):
            try:
                b, m = ligne[7:].split(",")
                niveaux = f"Bouteilles {b}%  |  Mouchoirs {m}%"
            except ValueError:
                pass  # ligne incomplète, on ignore
        elif ligne:
            print("Arduino :", ligne)

    # 2. Reconnaissance du déchet
    petite = cv2.resize(image, (224, 224))
    rgb = cv2.cvtColor(petite, cv2.COLOR_BGR2RGB)  # OpenCV lit en BGR, le modèle a appris en RGB
    proba = modele.predict(np.expand_dims(rgb, 0).astype("float32"), verbose=0)[0]
    i = int(np.argmax(proba))
    classe = CLASSES[i]
    confiance = float(proba[i])

    # 3. Décision : on trie seulement si la réponse est sûre et stable
    en_pause = time.time() < fin_pause
    if not en_pause and classe != "AUTRE" and confiance >= SEUIL_CONFIANCE:
        compteur = compteur + 1 if classe == derniere_classe else 1
    else:
        compteur = 0
    derniere_classe = classe

    if compteur >= IMAGES_STABLES:
        ordre = b"B" if classe == "BOUTEILLE_PLASTIQUE" else b"M"
        arduino.write(ordre)
        print(f"Envoyé à l'Arduino : {ordre.decode()} ({classe}, {confiance:.0%})")
        compteur = 0
        fin_pause = time.time() + PAUSE_APRES_TRI

    # 4. Affichage
    texte = f"{classe} {confiance:.0%}" + ("  (pause)" if en_pause else "")
    cv2.putText(image, texte, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(image, niveaux, (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2)
    cv2.imshow("SmartSweep", image)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cam.release()
arduino.close()
cv2.destroyAllWindows()
