import numpy as np
import argparse
import cv2
import os

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import matplotlib as mpl
mpl.use('TkAgg')
import matplotlib.pyplot as plt

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Flatten, Conv2D, MaxPooling2D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator


# ---------------- ARGUMENT ----------------

ap = argparse.ArgumentParser()
ap.add_argument("--mode", help="train/display")
args = ap.parse_args()
mode = args.mode


# ---------------- PLOT FUNCTION ----------------

def plot_model_history(model_history):

    fig, axs = plt.subplots(1, 2, figsize=(15, 5))

    axs[0].plot(range(1, len(model_history.history['accuracy']) + 1),
                model_history.history['accuracy'])

    axs[0].plot(range(1, len(model_history.history['val_accuracy']) + 1),
                model_history.history['val_accuracy'])

    axs[0].set_title('Model Accuracy')
    axs[0].set_ylabel('Accuracy')
    axs[0].set_xlabel('Epoch')
    axs[0].legend(['train', 'val'])

    axs[1].plot(range(1, len(model_history.history['loss']) + 1),
                model_history.history['loss'])

    axs[1].plot(range(1, len(model_history.history['val_loss']) + 1),
                model_history.history['val_loss'])

    axs[1].set_title('Model Loss')
    axs[1].set_ylabel('Loss')
    axs[1].set_xlabel('Epoch')
    axs[1].legend(['train', 'val'])

    fig.savefig('training_plot.png')
    plt.show()


# ---------------- DATASET PATH ----------------

train_dir = "data/train"
val_dir = "data/test"

batch_size = 64
epochs = 50


train_datagen = ImageDataGenerator(rescale=1./255)
val_datagen = ImageDataGenerator(rescale=1./255)


train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(48, 48),
    batch_size=batch_size,
    color_mode="grayscale",
    class_mode='categorical'
)

validation_generator = val_datagen.flow_from_directory(
    val_dir,
    target_size=(48, 48),
    batch_size=batch_size,
    color_mode="grayscale",
    class_mode='categorical'
)


# ---------------- CNN MODEL ----------------

model = Sequential()

model.add(Conv2D(32, kernel_size=(3,3), activation='relu', input_shape=(48,48,1)))
model.add(Conv2D(64, kernel_size=(3,3), activation='relu'))
model.add(MaxPooling2D(pool_size=(2,2)))
model.add(Dropout(0.25))

model.add(Conv2D(128, kernel_size=(3,3), activation='relu'))
model.add(MaxPooling2D(pool_size=(2,2)))

model.add(Conv2D(128, kernel_size=(3,3), activation='relu'))
model.add(MaxPooling2D(pool_size=(2,2)))
model.add(Dropout(0.25))

model.add(Flatten())

model.add(Dense(1024, activation='relu'))
model.add(Dropout(0.5))

model.add(Dense(7, activation='softmax'))


# ---------------- TRAIN MODEL ----------------

if mode == "train":

    model.compile(
        loss='categorical_crossentropy',
        optimizer=Adam(learning_rate=0.0001),
        metrics=['accuracy']
    )

    model_info = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=validation_generator
    )

    plot_model_history(model_info)

    model.save_weights("model.h5")

    print("Model Training Completed")


# ---------------- WEBCAM EMOTION DETECTION ----------------

elif mode == "display":

    model.load_weights("model.h5")

    cv2.ocl.setUseOpenCL(False)

    emotion_dict = {
        0: "Angry",
        1: "Disgusted",
        2: "Fearful",
        3: "Happy",
        4: "Neutral",
        5: "Sad",
        6: "Surprised"
    }

    cap = cv2.VideoCapture(0)

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        facecascade = cv2.CascadeClassifier(
            "haarcascade_frontalface_default.xml"
        )

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = facecascade.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5
        )

        for (x, y, w, h) in faces:

            cv2.rectangle(frame, (x, y-50), (x+w, y+h+10), (255,0,0), 2)

            roi_gray = gray[y:y+h, x:x+w]

            roi_gray = cv2.resize(roi_gray, (48,48))

            cropped_img = np.expand_dims(
                np.expand_dims(roi_gray, -1), 0
            )

            prediction = model.predict(cropped_img)

            maxindex = int(np.argmax(prediction))

            emotion = emotion_dict[maxindex]

            cv2.putText(
                frame,
                emotion,
                (x+20, y-60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255,255,255),
                2,
                cv2.LINE_AA
            )

        cv2.imshow("Stress Detection Camera - Press Q to Exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()