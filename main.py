import cv2
import time
import numpy as np
from src.hand_detector import HandDetector
from src.system_controller import VolumeController, BrightnessController
from src.utils import map_range
from src.smoothing import Smoother
from src.interface import InterfaceDrawer

def main():
    wCam, hCam = 1080, 720
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    cap.set(3, wCam)
    cap.set(4, hCam)

    detector = HandDetector(detection_con=0.7, max_hands=1)
    
    try:
        vol_control = VolumeController()
        bright_control = BrightnessController()
    except Exception as e:
        print(f"Error initializing controllers: {e}")
        return

    # Slightly higher alpha for slider feeling (more responsive)
    vol_smoother = Smoother(alpha=0.4) 
    bright_smoother = Smoother(alpha=0.4)
    ui = InterfaceDrawer()

    pTime = 0
    current_mode = "LOCKED"

    current_vol_per = vol_control.get_volume()
    current_bright_per = bright_control.get_brightness()

    print("System Started. Press 'q' to exit.")

    while True:
        success, img = cap.read()
        if not success:
            break

        img = detector.find_hands(img, draw=True)
        lm_list, bbox = detector.find_position(img, draw=False)

        if len(lm_list) != 0:
            fingers = detector.fingers_up(lm_list)
            
            # fingers = [Thumb, Index, Middle, Ring, Pinky]
            index_up = fingers[1]
            middle_up = fingers[2]
            ring_up = fingers[3]
            pinky_up = fingers[4]

            # MODE SELECTION (Use Strict Mode logic)
            
            # VOLUME: ONLY Index Up
            if index_up and not middle_up and not ring_up and not pinky_up:
                current_mode = "VOLUME"
            
            # BRIGHTNESS: ONLY Middle Up
            elif middle_up and not index_up and not ring_up and not pinky_up:
                current_mode = "BRIGHTNESS"
            
            # LOCK: Everything else
            else:
                current_mode = "LOCKED"

            # EXECUTE MODE (FINGER FLEXION)
            if current_mode == "VOLUME":
                # Use Index Finger Flexion Angle
                flexion = detector.get_finger_angle(lm_list, 'index')
                
                # Visual Feedback: Draw circle on index fingertip
                index_tip = lm_list[8]
                cv2.circle(img, (index_tip[1], index_tip[2]), 15, (0, 255, 0), cv2.FILLED)
                
                # Display flexion percentage
                cv2.putText(img, f'{int(flexion)}%', (index_tip[1] + 20, index_tip[2]), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                # Map flexion to volume (inverted: extended = 100%, bent = 0%)
                target_vol = 100 - flexion
                target_vol = np.clip(target_vol, 0, 100)
                
                smooth_vol = vol_smoother.get_value(target_vol)
                vol_control.set_volume(smooth_vol)
                current_vol_per = smooth_vol


            elif current_mode == "BRIGHTNESS":
                # Use Middle Finger Flexion Angle
                flexion = detector.get_finger_angle(lm_list, 'middle')

                # Visual Feedback
                middle_tip = lm_list[12]
                cv2.circle(img, (middle_tip[1], middle_tip[2]), 15, (0, 255, 255), cv2.FILLED)
                
                # Display flexion percentage
                cv2.putText(img, f'{int(flexion)}%', (middle_tip[1] + 20, middle_tip[2]), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                # Map flexion to brightness (inverted: extended = 100%, bent = 0%)
                target_bright = 100 - flexion
                target_bright = np.clip(target_bright, 0, 100)
                
                smooth_bright = bright_smoother.get_value(target_bright)
                bright_control.set_brightness(smooth_bright)
                current_bright_per = smooth_bright

        else:
            current_mode = "No Hand"

        # DRAW UI
        ui.draw_status(img, current_mode != "LOCKED")
        
        status_color = (150, 150, 150)
        if current_mode == "VOLUME":
            status_color = (0, 255, 0)
        elif current_mode == "BRIGHTNESS":
            status_color = (0, 255, 255)
        elif current_mode == "LOCKED":
            status_color = (0, 0, 255)
        
        cv2.putText(img, f"MODE: {current_mode}", (int(wCam * 0.019), int(hCam * 0.125)), 
                    cv2.FONT_HERSHEY_DUPLEX, 1, status_color, 2)
        
        ui.draw_bar(img, int(wCam * 0.037), int(hCam * 0.208), int(wCam * 0.032), int(hCam * 0.347), current_vol_per, (0, 255, 0), "Vol")
        ui.draw_bar(img, int(wCam * 0.519), int(hCam * 0.208), int(wCam * 0.032), int(hCam * 0.347), current_bright_per, (0, 255, 255), "Lum")

        cTime = time.time()
        fps = 1 / (cTime - pTime) if (cTime - pTime) != 0 else 0
        pTime = cTime
        cv2.putText(img, f'FPS: {int(fps)}', (int(wCam * 0.481), int(hCam * 0.056)), cv2.FONT_HERSHEY_PLAIN, 1.5, (100, 255, 100), 2)

        cv2.imshow("GestControl Flexion", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
