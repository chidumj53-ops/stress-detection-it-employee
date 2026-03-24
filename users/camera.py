import cv2
import numpy as np

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, Flatten, Conv2D, MaxPooling2D


class VideoCamera(object):

    def __init__(self):

        self.video = cv2.VideoCapture(0)

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        # Build the SAME model architecture
        self.model = Sequential()

        self.model.add(Conv2D(32, kernel_size=(3,3), activation='relu', input_shape=(48,48,1)))
        self.model.add(Conv2D(64, kernel_size=(3,3), activation='relu'))
        self.model.add(MaxPooling2D(pool_size=(2,2)))
        self.model.add(Dropout(0.25))

        self.model.add(Conv2D(128, kernel_size=(3,3), activation='relu'))
        self.model.add(MaxPooling2D(pool_size=(2,2)))

        self.model.add(Conv2D(128, kernel_size=(3,3), activation='relu'))
        self.model.add(MaxPooling2D(pool_size=(2,2)))
        self.model.add(Dropout(0.25))

        self.model.add(Flatten())

        self.model.add(Dense(1024, activation='relu'))
        self.model.add(Dropout(0.5))

        self.model.add(Dense(7, activation='softmax'))

        # Load trained weights
        self.model.load_weights("model.h5")

        self.emotions = [
            "Angry",
            "Disgusted",
            "Fearful",
            "Happy",
            "Neutral",
            "Sad",
            "Surprised"
        ]


    def __del__(self):
        self.video.release()


    def get_frame(self):

        success, frame = self.video.read()

        if not success:
            return None

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:

            roi_gray = gray[y:y+h, x:x+w]
            roi_gray = cv2.resize(roi_gray, (48,48))

            roi = roi_gray / 255.0
            roi = np.reshape(roi, (1,48,48,1))

            prediction = self.model.predict(roi, verbose=0)

            label = self.emotions[prediction.argmax()]

            cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)

            cv2.putText(frame,label,(x,y-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,255,0),2)

        ret, jpeg = cv2.imencode('.jpg', frame)

        return jpeg.tobytes()