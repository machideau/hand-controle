import cv2
import mediapipe as mp
import math
import numpy as np

class HandDetector:
    def __init__(self, mode=False, max_hands=1, detection_con=0.5, track_con=0.5):
        self.mode = mode
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.max_hands,
            min_detection_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None

    def find_hands(self, img, draw=True):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img

    def find_position(self, img, hand_no=0, draw=True):
        lm_list = []
        bbox = []
        self.hand_type = "Right" # Default
        
        if self.results.multi_hand_landmarks:
            if len(self.results.multi_hand_landmarks) > hand_no:
                my_hand = self.results.multi_hand_landmarks[hand_no]
                
                # Get Hand Type (Left/Right)
                if self.results.multi_handedness:
                    # MediaPipe returns "Right" for Left hand in mirrored selfie view usually, 
                    # but let's stick to the label provided.
                    # Index 0 is usually the first hand detected.
                    # We need to map hand_no to the correct multi_handedness entry.
                    label = self.results.multi_handedness[hand_no].classification[0].label
                    self.hand_type = label
                
                h, w, c = img.shape
                cx_min, cy_min = w, h
                cx_max, cy_max = 0, 0
                
                for id, lm in enumerate(my_hand.landmark):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])
                    
                    if cx < cx_min: cx_min = cx
                    if cx > cx_max: cx_max = cx
                    if cy < cy_min: cy_min = cy
                    if cy > cy_max: cy_max = cy
                    
                    if draw:
                        cv2.circle(img, (cx, cy), 5, (255, 0, 255), cv2.FILLED)
                
                bbox = (cx_min, cy_min, cx_max, cy_max)
                if draw:
                    cv2.rectangle(img, (bbox[0] - 20, bbox[1] - 20), 
                                  (bbox[2] + 20, bbox[3] + 20), (0, 255, 0), 2)
                                  
        return lm_list, bbox

    def find_distance(self, p1, p2, img, lm_list, draw=True, r=15, t=3):
        x1, y1 = lm_list[p1][1], lm_list[p1][2]
        x2, y2 = lm_list[p2][1], lm_list[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        length = math.hypot(x2 - x1, y2 - y1)
        
        if draw:
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), t)
            cv2.circle(img, (x1, y1), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (cx, cy), r, (0, 0, 255), cv2.FILLED)

        return length, img, [x1, y1, x2, y2, cx, cy]

    def get_finger_angle(self, lm_list, finger_name):
        """
        Calculate the flexion angle of a specific finger.
        Returns a percentage (0-100) where:
        - 0% = Finger fully extended (straight)
        - 100% = Finger fully bent (curled)
        
        :param lm_list: List of landmarks
        :param finger_name: 'index' or 'middle'
        :return: Flexion percentage (0-100)
        """
        if len(lm_list) == 0:
            return 0
        
        # Define landmarks for each finger
        # Format: [MCP (knuckle), PIP (middle joint), TIP (fingertip)]
        finger_landmarks = {
            'index': [5, 6, 8],
            'middle': [9, 10, 12]
        }
        
        if finger_name not in finger_landmarks:
            return 0
        
        mcp_id, pip_id, tip_id = finger_landmarks[finger_name]
        
        # Get coordinates
        x1, y1 = lm_list[mcp_id][1], lm_list[mcp_id][2]
        x2, y2 = lm_list[pip_id][1], lm_list[pip_id][2]
        x3, y3 = lm_list[tip_id][1], lm_list[tip_id][2]
        
        # Calculate angle using vectors
        # Vector from PIP to MCP
        v1 = [x1 - x2, y1 - y2]
        # Vector from PIP to TIP
        v2 = [x3 - x2, y3 - y2]
        
        # Calculate angle using dot product
        dot_product = v1[0] * v2[0] + v1[1] * v2[1]
        mag_v1 = math.sqrt(v1[0]**2 + v1[1]**2)
        mag_v2 = math.sqrt(v2[0]**2 + v2[1]**2)
        
        if mag_v1 == 0 or mag_v2 == 0:
            return 0
        
        cos_angle = dot_product / (mag_v1 * mag_v2)
        # Clamp to [-1, 1] to avoid math domain errors
        cos_angle = max(-1, min(1, cos_angle))
        
        angle_rad = math.acos(cos_angle)
        angle_deg = math.degrees(angle_rad)
        
        # Map angle to percentage
        # Fully extended: ~180° -> 0%
        # Fully bent: ~60° -> 100%
        # We use inverse mapping: smaller angle = more bent = higher percentage
        min_angle = 60  # Fully bent
        max_angle = 180  # Fully extended
        
        # Invert so that extended = 0%, bent = 100%
        flexion_percentage = np.interp(angle_deg, [min_angle, max_angle], [100, 0])
        flexion_percentage = np.clip(flexion_percentage, 0, 100)
        
        return flexion_percentage

    def fingers_up(self, lm_list):
        fingers = []
        if len(lm_list) == 0:
            return fingers

        # Thumb
        # RIGHT Hand: Thumb is to the Left of IP (x < x_ip) if palm facing camera?
        # Standard: 
        # If Right Hand: Thumb Tip x < Thumb IP x (if palm facing me)
        # If Left Hand: Thumb Tip x > Thumb IP x
        
        # Note: MediaPipe labels: "Left" implies user's left hand (usually).
        
        if self.hand_type == "Right":
            if lm_list[4][0] > lm_list[3][0]: 
                fingers.append(1)
            else:
                fingers.append(0)
        else: # Left Hand
            if lm_list[4][0] < lm_list[3][0]:
                fingers.append(1)
            else:
                fingers.append(0)

        # 4 Fingers
        tip_ids = [8, 12, 16, 20]
        # PIP ids are tip_id - 2
        for id in tip_ids:
            if lm_list[id][2] < lm_list[id - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        
        return fingers
