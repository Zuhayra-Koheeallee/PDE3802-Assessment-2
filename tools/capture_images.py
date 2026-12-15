
"""Capture images manually with a live camera preview.

Press SPACE to capture an image.
Press Q to exit.

Images are saved to ~/dataset/<name>/.
"""

import argparse
import os
import time

import cv2

p = argparse.ArgumentParser()
p.add_argument('--name', required=True, help='object name, used as folder name')
p.add_argument('--count', type=int, default=80)
p.add_argument('--interval', type=float, default=0.7, help='unused in manual mode')
p.add_argument('--device', type=int, default=0)
args = p.parse_args()

# Create the dataset folder
out = os.path.expanduser(f'~/dataset/{args.name}')
os.makedirs(out, exist_ok=True)

# Open the camera
cap = cv2.VideoCapture(args.device, cv2.CAP_V4L2)

# Same resolution as calibration and runtime
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    raise SystemExit('Cannot open camera')

captured = 0

print('Press SPACE to capture an image')
print('Press Q to exit')

while captured < args.count:

    # Read the current camera frame
    ok, frame = cap.read()

    if not ok:
        print('Frame grab failed')
        break

    # Create a separate copy for the live preview
    preview = frame.copy()

    # Display the image counter
    cv2.putText(
        preview,
        f'Captured: {captured}/{args.count}',
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    # Display instructions
    cv2.putText(
        preview,
        'SPACE: Capture | Q: Exit',
        (10, 460),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    # Show the live camera feed
    cv2.imshow('Camera Capture', preview)

    key = cv2.waitKey(1) & 0xFF

    # Capture an image when SPACE is pressed
    if key == 32:

        path = os.path.join(
            out,
            f'{args.name}_{time.time_ns()}_{captured:03d}.jpg'
        )

        if cv2.imwrite(path, frame):
            captured = captured + 1
            print(f'[{captured}/{args.count}] {path}')
        else:
            print('Image could not be saved')

    # Exit when Q is pressed
    elif key == ord('q'):
        break

# Release the camera and close the window
cap.release()
cv2.destroyAllWindows()

print(f'Capture finished: {captured}/{args.count} images')
