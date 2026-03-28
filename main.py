import random
import cv2
import mediapipe as mp
import numpy as np
import pyautogui
import util
from pynput.mouse import Button, Controller
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
import screen_brightness_control as sbc

pyautogui.FAILSAFE = False
mouse = Controller()
screen_width, screen_height = pyautogui.size()

mpHands = mp.solutions.hands
hands = mpHands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
min_vol, max_vol = volume.GetVolumeRange()[:2]


def move_mouse(index_tip):
    x = int(index_tip.x * screen_width)
    y = int(index_tip.y * screen_height)
    pyautogui.moveTo(x, y, duration=0.05)


def take_screenshot():
    label = random.randint(1, 1000)
    pyautogui.screenshot(f'My_screenshot_{label}.png')


def detect_gestures(frame, landmarks, processed):
    if len(landmarks) < 21:
        return

    index_tip = processed.multi_hand_landmarks[0].landmark[mpHands.HandLandmark.INDEX_FINGER_TIP]
    thumb_index_dist = util.get_distance([landmarks[4], landmarks[5]])

    if thumb_index_dist < 50 and util.get_angle(landmarks[5], landmarks[6], landmarks[8]) > 90:
        move_mouse(index_tip)
    elif util.get_angle(landmarks[5], landmarks[6], landmarks[8]) < 50 and util.get_angle(landmarks[9], landmarks[10],
                                                                                          landmarks[
                                                                                              12]) > 90 and thumb_index_dist > 50:
        mouse.click(Button.left)
        cv2.putText(frame, "Left Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    elif util.get_angle(landmarks[5], landmarks[6], landmarks[8]) > 50 and util.get_angle(landmarks[9], landmarks[10],
                                                                                          landmarks[
                                                                                              12]) < 90 and thumb_index_dist > 50:
        mouse.click(Button.right)
        cv2.putText(frame, "Right Click", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    elif util.get_angle(landmarks[5], landmarks[6], landmarks[8]) < 50 and util.get_angle(landmarks[9], landmarks[10],
                                                                                          landmarks[
                                                                                              12]) < 50 and thumb_index_dist < 50:
        take_screenshot()
    elif all(util.get_angle(landmarks[i], landmarks[i + 1], landmarks[i + 2]) > 80 for i in [13, 9]) and util.get_angle(
            landmarks[17], landmarks[18], landmarks[20]) < 80 and thumb_index_dist > 50:
        vol = np.interp(landmarks[8][1] * screen_height, [0, screen_height], [min_vol, max_vol])
        volume.SetMasterVolumeLevel(vol, None)
        cv2.putText(frame, "Volume Control", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    elif all(util.get_angle(landmarks[i], landmarks[i + 1], landmarks[i + 2]) > 80 for i in
             [17, 9, 13]) and thumb_index_dist > 50:
        brightness = np.interp(landmarks[8][1] * screen_height, [0, screen_height], [0, 100])
        sbc.set_brightness(int(brightness))
        cv2.putText(frame, "Brightness Control", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)


def main():
    cap = cv2.VideoCapture(0)
    draw = mp.solutions.drawing_utils

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        processed = hands.process(rgb_frame)

        landmarks = []
        if processed.multi_hand_landmarks:
            hand = processed.multi_hand_landmarks[0]
            draw.draw_landmarks(frame, hand, mpHands.HAND_CONNECTIONS)
            landmarks = [(lm.x, lm.y) for lm in hand.landmark]

        detect_gestures(frame, landmarks, processed)

        cv2.imshow('Gesture Control', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
