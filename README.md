# SmartSweep ♻️

**Station intelligente de tri des déchets par vision artificielle**

SmartSweep reconnaît un déchet grâce à une webcam et un modèle d'intelligence artificielle, puis le fait tomber automatiquement dans le bon bac grâce à un plateau basculant piloté par Arduino. La station mesure aussi le niveau de remplissage de ses deux bacs et se pilote sans fil en Bluetooth.

Projet réalisé par **Julienne VALDEZ** et **Bleck-Eric BINOUYO**, encadré par **Yasmine GHAZLANE**.
Licence IA & Business, 2e année, SUP'RH Casablanca, 2026-2027.

---

## Fonctionnement

1. Le déchet est posé sur le plateau.
2. La webcam filme le plateau en continu.
3. Le modèle MobileNetV2 identifie le déchet : bouteille en plastique, mouchoir ou autre.
4. Si le modèle est sûr à au moins 85 % sur 5 images d'affilée, le PC envoie une lettre à l'Arduino : `B` (bouteille) ou `M` (mouchoir).
5. L'Arduino fait basculer le plateau vers le bon bac, puis le remet à plat.
6. Deux capteurs à ultrasons mesurent le niveau des bacs. Une LED jaune s'allume si un bac est plein à 90 %.

```
Webcam USB → PC (Python, OpenCV, TensorFlow) → USB ou Bluetooth → Arduino Uno → servo, capteurs, LED
```

## Résultats

| Test | Résultat |
| --- | --- |
| Reconnaissance d'une bouteille | 91 % de confiance |
| Reconnaissance d'un mouchoir | entre 91 % et 100 % de confiance |
| Tri complet piloté en Bluetooth | fonctionnel |

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `capture_dataset.py` | Prise de photos avec la webcam pour créer le dataset (mode rafale) |
| `entrainer_modele.py` | Entraînement du modèle MobileNetV2 par transfert d'apprentissage |
| `smartsweep.py` | Programme principal : reconnaissance en direct et envoi des ordres à l'Arduino |
| `smartsweep_arduino_bluetooth.ino` | Programme Arduino : bascule du plateau, mesure des niveaux, Bluetooth |
| `Rapport_SmartSweep.pdf` | Rapport complet du projet |

## Matériel

- Arduino Uno
- Webcam USB
- Servomoteur SG90
- 2 capteurs à ultrasons HC-SR04
- Module Bluetooth HC-06
- 1 LED verte, 1 LED jaune
- Résistances 220 Ω
- Breadboard et fils
- Carton pour la structure
- Un ordinateur sous Windows

## Câblage

| Composant | Broches Arduino |
| --- | --- |
| Servo SG90 (signal) | D9 |
| Capteur bac bouteilles | Trig D7, Echo D6 |
| Capteur bac mouchoirs | Trig D5, Echo D4 |
| LED verte / LED jaune | D2 / D3 |
| HC-06 TXD | D10 |
| HC-06 RXD | D11, via un pont diviseur (3 résistances de 220 Ω) |

Tous les composants sont alimentés en 5 V et reliés au GND de l'Arduino.

## Installation

Python **3.13** est nécessaire (TensorFlow ne fonctionne pas encore avec les versions plus récentes).

```
py -3.13 -m pip install opencv-python tensorflow numpy pyserial
```

## Utilisation

1. **Créer le dataset** : lancer `py -3.13 capture_dataset.py`, puis appuyer sur `m`, `b` ou `a` pour photographier un mouchoir, une bouteille ou autre chose (`q` pour quitter).
2. **Entraîner le modèle** : `py -3.13 entrainer_modele.py`. Le fichier `smartsweep_model.keras` est créé.
3. **Téléverser le code Arduino** `smartsweep_arduino_bluetooth.ino` avec l'Arduino IDE.
4. **Régler le port** dans `smartsweep.py` : le port USB de l'Arduino, ou le port Bluetooth « Sortant » du HC-06.
5. **Lancer la station** : `py -3.13 smartsweep.py` (touche `q` pour quitter).

## Perspectives

- Raspberry Pi pour une station autonome, sans PC
- Écran LCD pour afficher le déchet reconnu
- Nouvelles catégories : canettes, papier, verre
- Version mobile appelée par une application
