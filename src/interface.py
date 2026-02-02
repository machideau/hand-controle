import cv2
import numpy as np

class InterfaceDrawer:
    def __init__(self):
        pass

    def draw_bar(self, img, x, y, w, h, percentage, color, label):
        """
        Draws a modern progress bar.
        """
        # Background Bar
        cv2.rectangle(img, (x, y), (x + w, y + h), (50, 50, 50), cv2.FILLED)
        
        # Foreground Bar (filled based on percentage)
        fill_h = int(h * (percentage / 100))
        # Draw from bottom up
        cv2.rectangle(img, (x, y + h - fill_h), (x + w, y + h), color, cv2.FILLED)
        
        # Border
        cv2.rectangle(img, (x, y), (x + w, y + h), (200, 200, 200), 2)

        # Label & Percentage
        cv2.putText(img, f'{int(percentage)}%', (x, y + h + 30), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 1)
        cv2.putText(img, label, (x, y - 10), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 1)

    def draw_status(self, img, active):
        status_text = "ACTIVE" if active else "STANDBY"
        color = (0, 255, 0) if active else (0, 0, 255)
        
        # Add a semi-transparent overlay at the top left (proportional to image size)
        h, w = img.shape[:2]
        overlay = img.copy()
        cv2.rectangle(overlay, (int(w * 0.009), int(h * 0.014)), (int(w * 0.231), int(h * 0.083)), (0, 0, 0), cv2.FILLED)
        cv2.addWeighted(overlay, 0.6, img, 0.4, 0, img)
        
        cv2.putText(img, status_text, (int(w * 0.019), int(h * 0.063)), 
                    cv2.FONT_HERSHEY_DUPLEX, 1, color, 2)
