# ===== SmartSweep - entraînement du modèle (MobileNetV2) =====
# À lancer UNE fois, dans le dossier qui contient le dossier "dataset".
# Résultat : un fichier "smartsweep_model.keras".

import tensorflow as tf
layers = tf.keras.layers

TAILLE = (224, 224)

# 1. Charger les photos (80 % pour apprendre, 20 % pour vérifier)
train_ds, val_ds = tf.keras.utils.image_dataset_from_directory(
    "dataset",
    validation_split=0.2,
    subset="both",
    seed=42,
    image_size=TAILLE,
    batch_size=16,
)
print("Classes trouvées :", train_ds.class_names)

# 2. Variations automatiques des photos pendant l'apprentissage
augmentation = tf.keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.1),
    layers.RandomBrightness(0.2),
])

# 3. MobileNetV2 déjà entraîné sur ImageNet (téléchargé la 1re fois, il faut Internet)
base = tf.keras.applications.MobileNetV2(
    input_shape=TAILLE + (3,), include_top=False, weights="imagenet"
)
base.trainable = False  # on garde ce qu'il sait déjà, on n'entraîne que la fin

# 4. Assemblage du modèle
entree = tf.keras.Input(shape=TAILLE + (3,))
x = augmentation(entree)
x = layers.Rescaling(1 / 127.5, offset=-1)(x)  # pixels 0-255 -> -1..1 (format attendu par MobileNetV2)
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
sortie = layers.Dense(len(train_ds.class_names), activation="softmax")(x)
modele = tf.keras.Model(entree, sortie)

modele.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

# 5. Entraînement
modele.fit(train_ds, validation_data=val_ds, epochs=10)

# 6. Sauvegarde
modele.save("smartsweep_model.keras")
print("Modèle enregistré : smartsweep_model.keras")
print("Ordre des classes à reporter dans smartsweep.py :", train_ds.class_names)
