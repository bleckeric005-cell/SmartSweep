import cv2
import os

# Les 3 dossiers du dataset (créés automatiquement s'ils n'existent pas)
classes = {"m": "MOUCHOIR", "b": "BOUTEILLE_PLASTIQUE", "a": "AUTRE"}
for nom in classes.values():
    os.makedirs(os.path.join("dataset", nom), exist_ok=True)

cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)   # mets 1 si c'était 1 au test
if not cam.isOpened():
    print("Caméra introuvable : vérifie le port USB")
    exit()

while True:
    ok, image = cam.read()
    if not ok:
        print("Caméra perdue (port USB ?)")
        break

    cv2.imshow("Capture : m / b / a  -  q pour quitter", image)
    touche = cv2.waitKey(1) & 0xFF

    if touche == ord('q'):
        break

    lettre = chr(touche) if touche < 128 else ""
    if lettre in classes:
        dossier = os.path.join("dataset", classes[lettre])
        numero = len(os.listdir(dossier))          # pour ne rien écraser
        chemin = os.path.join(dossier, f"{numero:04d}.jpg")
        cv2.imwrite(chemin, image)
        print(f"Photo enregistrée : {chemin}")

cam.release()
cv2.destroyAllWindows()