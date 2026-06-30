import cv2
import mediapipe as mp
import numpy as np

class PeaceGestureDetector:
    def __init__(self, max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles

    def process_frame(self, frame):
        """
        Processes a single BGR frame.
        Returns:
            is_peace_sign (bool): True if peace sign gesture is detected.
            hand_info (dict): Hand landmarks data for drawing or HUD, or None.
        """
        # Convert the BGR image to RGB before processing.
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        is_peace_sign = False
        hand_info = None

        if results.multi_hand_landmarks and results.multi_handedness:
            # We process the first detected hand for gesture detection
            hand_landmarks = results.multi_hand_landmarks[0]
            handedness = results.multi_handedness[0].classification[0].label # 'Left' or 'Right'
            
            # Extract landmark coordinates
            h, w, c = frame.shape
            coords = []
            for lm in hand_landmarks.landmark:
                coords.append({
                    'x': lm.x,
                    'y': lm.y,
                    'z': lm.z,
                    'px_x': int(lm.x * w),
                    'px_y': int(lm.y * h)
                })
            
            # Run gesture detection logic
            is_peace_sign, finger_states, ratios = self._check_peace_sign(coords, handedness)
            
            hand_info = {
                'landmarks': hand_landmarks,
                'coords': coords,
                'handedness': handedness,
                'finger_states': finger_states,
                'ratios': ratios
            }

        return is_peace_sign, hand_info

    def _check_peace_sign(self, coords, handedness):
        """
        Checks if the hand landmarks correspond to a peace sign.
        Returns:
            is_peace (bool): True if index and middle are extended, and ring, pinky, thumb are folded.
            finger_states (dict): Extension status of each finger (True for extended, False for folded).
            ratios (dict): Numerical ratios of each finger for debugging/visualization.
        """
        # Helper to compute 3D Euclidean distance
        def dist(p1, p2):
            return np.sqrt((p1['x'] - p2['x'])**2 + (p1['y'] - p2['y'])**2 + (p1['z'] - p2['z'])**2)

        # Estimate palm scale using distance between Wrist (0) and Middle MCP (9)
        palm_scale = dist(coords[0], coords[9])
        if palm_scale == 0:
            palm_scale = 0.001

        # --- Finger Extension Check (Index, Middle, Ring, Pinky) ---
        # A finger is extended if the distance from its Tip to its MCP joint
        # is greater than the distance from its PIP joint to its MCP joint.
        # Index: Tip (8), PIP (6), MCP (5)
        index_tip_mcp = dist(coords[8], coords[5])
        index_pip_mcp = dist(coords[6], coords[5])
        index_extended = index_tip_mcp > index_pip_mcp
        
        # Middle: Tip (12), PIP (10), MCP (9)
        middle_tip_mcp = dist(coords[12], coords[9])
        middle_pip_mcp = dist(coords[10], coords[9])
        middle_extended = middle_tip_mcp > middle_pip_mcp
        
        # Ring: Tip (16), PIP (14), MCP (13)
        ring_tip_mcp = dist(coords[16], coords[13])
        ring_pip_mcp = dist(coords[14], coords[13])
        ring_extended = ring_tip_mcp > ring_pip_mcp
        
        # Pinky: Tip (20), PIP (18), MCP (17)
        pinky_tip_mcp = dist(coords[20], coords[17])
        pinky_pip_mcp = dist(coords[18], coords[17])
        pinky_extended = pinky_tip_mcp > pinky_pip_mcp

        # --- Thumb Extension Check ---
        # The thumb is extended if the distance between Thumb Tip (4) and Index MCP (5)
        # normalized by palm scale is larger than 1.0. If folded, this distance is small.
        thumb_tip_index_mcp = dist(coords[4], coords[5])
        thumb_ratio = thumb_tip_index_mcp / palm_scale
        thumb_extended = thumb_ratio > 0.95

        # Check if index and middle are up, and ring, pinky, and thumb are folded.
        is_peace = (
            index_extended and
            middle_extended and
            not ring_extended and
            not pinky_extended and
            not thumb_extended
        )
        
        finger_states = {
            'Index': index_extended,
            'Middle': middle_extended,
            'Ring': ring_extended,
            'Pinky': pinky_extended,
            'Thumb': thumb_extended
        }
        
        ratios = {
            'index_ratio': index_tip_mcp / index_pip_mcp,
            'middle_ratio': middle_tip_mcp / middle_pip_mcp,
            'ring_ratio': ring_tip_mcp / ring_pip_mcp,
            'pinky_ratio': pinky_tip_mcp / pinky_pip_mcp,
            'thumb_ratio': thumb_ratio
        }
        
        return is_peace, finger_states, ratios

    def close(self):
        self.hands.close()
