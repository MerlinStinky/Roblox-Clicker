# Clicks the purple circle with the yellow hand. Windows only.
# Install:  pip install mss opencv-python numpy
# F8 = start/pause, F9 = quit
import ctypes
import time

import cv2
import mss
import numpy as np

def find_button(img):
    """Return a visible (x, y) on the button in a BGR image, or None.

    Works even when the top bar covers part of the circle: the purple pieces
    above and below the bar are matched to one circle.
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    purple = cv2.inRange(hsv, (128, 80, 150), (150, 210, 255))
    height = img.shape[0]
    gray = cv2.GaussianBlur(purple, (5, 5), 1)
    circles = cv2.HoughCircles(
        gray, cv2.HOUGH_GRADIENT, dp=1.5, minDist=height * 0.1,
        param1=100, param2=20,
        minRadius=int(height * 0.065), maxRadius=int(height * 0.095))
    if circles is None:
        return None

    ys, xs = np.nonzero(purple)
    best, best_score = None, 0.35  # at least this much of the circle is purple
    for cx, cy, r in circles[0]:
        inside = (xs - cx) ** 2 + (ys - cy) ** 2 < (r * 0.95) ** 2
        score = inside.sum() / (np.pi * r * r)
        if score > best_score:
            # click the visible purple spot in the lower part (furthest from the bar)
            px, py = xs[inside], ys[inside]
            tx, ty = cx - r * 0.3, cy + r * 0.6
            i = np.argmin((px - tx) ** 2 + (py - ty) ** 2)
            best, best_score = (int(px[i]), int(py[i])), score
    return best

def click(x, y):
    user32 = ctypes.windll.user32
    user32.SetCursorPos(x, y)
    user32.mouse_event(0x0001, 1, 1, 0, 0)    # small wiggle so Roblox sees the mouse
    user32.mouse_event(0x0001, -1, -1, 0, 0)
    time.sleep(0.03)
    user32.mouse_event(0x0002, 0, 0, 0, 0)    # left down
    time.sleep(0.03)
    user32.mouse_event(0x0004, 0, 0, 0, 0)    # left up

def pressed(key):
    return ctypes.windll.user32.GetAsyncKeyState(key) & 1

def main():
    ctypes.windll.user32.SetProcessDPIAware()  # correct positions with display scaling
    running = False
    print("F8 = start/pause, F9 = quit")
    with mss.mss() as screen:
        monitor = screen.monitors[1]           # main monitor
        while not pressed(0x78):               # F9
            if pressed(0x77):                  # F8
                running = not running
                print("Running" if running else "Paused")
            if running:
                img = np.array(screen.grab(monitor))[:, :, :3]
                pos = find_button(img)
                if pos:
                    click(monitor["left"] + pos[0], monitor["top"] + pos[1])
                    time.sleep(0.3)
            time.sleep(0.05)

if __name__ == "__main__":
    main()
