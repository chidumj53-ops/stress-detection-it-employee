import cv2
import numpy as np
import os
from sklearn.neighbors import KNeighborsClassifier

# Project base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dataset path
DATASET_PATH = os.path.join(BASE_DIR, "data", "train")


def load_dataset():

    X = []
    y = []

    if not os.path.exists(DATASET_PATH):
        print("Dataset folder not found:", DATASET_PATH)
        return np.array(X), np.array(y)

    for label in os.listdir(DATASET_PATH):

        folder = os.path.join(DATASET_PATH, label)

        if not os.path.isdir(folder):
            continue

        for img in os.listdir(folder):

            path = os.path.join(folder, img)

            image = cv2.imread(path)

            if image is None:
                continue

            # Convert to grayscale
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Resize
            image = cv2.resize(image, (64, 64))

            # Flatten
            X.append(image.flatten())
            y.append(label)

    return np.array(X), np.array(y)


def train_knn():

    X, y = load_dataset()

    if len(X) == 0:
        raise ValueError("Dataset is empty. Check dataset folder.")

    model = KNeighborsClassifier(n_neighbors=3)

    model.fit(X, y)

    return model


def predict_stress(image_path):

    model = train_knn()

    img = cv2.imread(image_path)

    if img is None:
        return "Invalid Image"

    # Convert to grayscale (VERY IMPORTANT)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Resize
    img = cv2.resize(img, (64, 64))

    # Flatten
    img = img.flatten().reshape(1, -1)

    prediction = model.predict(img)

    return prediction[0]