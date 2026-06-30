import cv2
import numpy as np
import time
from gesture_detector import PeaceGestureDetector

def draw_hud(frame, hand_info, is_peace_sign, blur_intensity, show_debug):
    """
    Renders a premium HUD overlay on the frame.
    """
    h, w, c = frame.shape
    
    # 1. Determine active color theme
    # Neon Green for active peace sign, Neon Cyan/Blue for searching
    theme_color = (0, 255, 0) if is_peace_sign else (255, 255, 0)
    bg_color = (15, 10, 10) # dark charcoal background
    
    # 2. Draw semi-transparent Glassmorphic Sidebar (HUD)
    hud_w = 260
    hud_h = 360
    hud_x = 20
    hud_y = 20
    
    overlay = frame.copy()
    # Draw dark backing
    cv2.rectangle(overlay, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), bg_color, -1)
    # Blend overlay for glass effect
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
    
    # Draw double border for premium tech-hud feel
    cv2.rectangle(frame, (hud_x, hud_y), (hud_x + hud_w, hud_y + hud_h), (50, 50, 50), 1)
    cv2.rectangle(frame, (hud_x + 3, hud_y + 3), (hud_x + hud_w - 3, hud_y + hud_h - 3), theme_color, 1)
    
    # 3. Add HUD Content Text
    font_header = cv2.FONT_HERSHEY_DUPLEX
    font_body = cv2.FONT_HERSHEY_SIMPLEX
    
    # Title
    cv2.putText(frame, "PROJECT BLUR", (hud_x + 20, hud_y + 35), font_header, 0.7, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, "GESTURE ENGINE v1.0", (hud_x + 20, hud_y + 55), font_body, 0.4, (150, 150, 150), 1, cv2.LINE_AA)
    
    # Separator Line
    cv2.line(frame, (hud_x + 20, hud_y + 70), (hud_x + hud_w - 20, hud_y + 70), (80, 80, 80), 1)
    
    # State Indicators
    cv2.putText(frame, "SYSTEM STATUS:", (hud_x + 20, hud_y + 95), font_body, 0.45, (180, 180, 180), 1, cv2.LINE_AA)
    status_text = "BLUR ACTIVE" if is_peace_sign else "SCANNING..."
    cv2.putText(frame, status_text, (hud_x + 130, hud_y + 95), font_body, 0.45, theme_color, 1, cv2.LINE_AA)
    
    # Blur intensity bar
    cv2.putText(frame, "BLUR FACTOR:", (hud_x + 20, hud_y + 120), font_body, 0.45, (180, 180, 180), 1, cv2.LINE_AA)
    blur_percent = int(blur_intensity * 100)
    cv2.putText(frame, f"{blur_percent}%", (hud_x + 130, hud_y + 120), font_body, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    
    # Draw mini progress bar
    bar_x = hud_x + 20
    bar_y = hud_y + 135
    bar_w = hud_w - 40
    bar_h = 6
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (50, 50, 50), -1) # background
    cv2.rectangle(frame, (bar_x, bar_y), (bar_x + int(bar_w * blur_intensity), bar_y + bar_h), theme_color, -1) # fill
    
    # Hand detection status
    cv2.putText(frame, "HAND TRACKING:", (hud_x + 20, hud_y + 165), font_body, 0.45, (180, 180, 180), 1, cv2.LINE_AA)
    if hand_info:
        hand_text = f"DETECTED ({hand_info['handedness']})"
        hand_color = (0, 255, 255) # Cyan
    else:
        hand_text = "NOT DETECTED"
        hand_color = (100, 100, 100) # Gray
    cv2.putText(frame, hand_text, (hud_x + 130, hud_y + 165), font_body, 0.45, hand_color, 1, cv2.LINE_AA)
    
    if hand_info:
        # Finger Status header
        cv2.putText(frame, "FINGER STATES:", (hud_x + 20, hud_y + 200), font_body, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        
        fingers = ['Thumb', 'Index', 'Middle', 'Ring', 'Pinky']
        start_y = hud_y + 225
        
        for i, finger in enumerate(fingers):
            y_pos = start_y + (i * 24)
            cv2.putText(frame, f"{finger.upper():<8}:", (hud_x + 25, y_pos), font_body, 0.45, (160, 160, 160), 1, cv2.LINE_AA)
            
            is_extended = hand_info['finger_states'][finger]
            state_text = "EXTENDED" if is_extended else "FOLDED"
            # Color encoding: Blue/Cyan for extended, Gray/Darker for folded
            state_color = (255, 200, 0) if is_extended else (120, 120, 120)
            
            # Special indicator color validation for peace sign
            # In peace sign: Index/Middle must be extended, Thumb/Ring/Pinky must be folded
            expected_extended = finger in ['Index', 'Middle']
            if is_extended == expected_extended:
                indicator_color = (0, 255, 0) # Green check
                marker = "[OK]"
            else:
                indicator_color = (0, 0, 255) # Red cross/mismatch
                marker = "[X]"
                
            cv2.putText(frame, state_text, (hud_x + 110, y_pos), font_body, 0.45, state_color, 1, cv2.LINE_AA)
            cv2.putText(frame, marker, (hud_x + 200, y_pos), font_body, 0.4, indicator_color, 1, cv2.LINE_AA)
    else:
        # High-tech clean scanning message instead of placeholder lists
        scan_y = hud_y + 245
        cv2.putText(frame, "AWAITING TARGET...", (hud_x + 50, scan_y), font_body, 0.5, (150, 150, 150), 1, cv2.LINE_AA)
        cv2.putText(frame, "[ NO HAND TRACKED ]", (hud_x + 52, scan_y + 25), font_body, 0.4, (80, 80, 80), 1, cv2.LINE_AA)
        
    # Keyboard shortcut instructions at the bottom
    cv2.putText(frame, "[D] Toggle HUD | [Q] Quit", (hud_x + 20, hud_y + hud_h - 15), font_body, 0.35, (120, 120, 120), 1, cv2.LINE_AA)

    # 4. Draw detailed skeleton tracking and target bounding box (only if hand is detected and debug is on)
    if hand_info and show_debug:
        coords = hand_info['coords']
        
        # Calculate bounding box from landmarks
        xs = [pt['px_x'] for pt in coords]
        ys = [pt['px_y'] for pt in coords]
        x_min, x_max = max(0, min(xs) - 20), min(w, max(xs) + 20)
        y_min, y_max = max(0, min(ys) - 20), min(h, max(ys) + 20)
        
        # Draw tech corner targeting reticle around the hand
        r = 15 # length of corner lines
        thickness = 2
        # Top-left corner
        cv2.line(frame, (x_min, y_min), (x_min + r, y_min), theme_color, thickness)
        cv2.line(frame, (x_min, y_min), (x_min, y_min + r), theme_color, thickness)
        # Top-right corner
        cv2.line(frame, (x_max, y_min), (x_max - r, y_min), theme_color, thickness)
        cv2.line(frame, (x_max, y_min), (x_max, y_min + r), theme_color, thickness)
        # Bottom-left corner
        cv2.line(frame, (x_min, y_max), (x_min + r, y_max), theme_color, thickness)
        cv2.line(frame, (x_min, y_max), (x_min, y_max - r), theme_color, thickness)
        # Bottom-right corner
        cv2.line(frame, (x_max, y_max), (x_max - r, y_max), theme_color, thickness)
        cv2.line(frame, (x_max, y_max), (x_max, y_max - r), theme_color, thickness)
        
        # Label the hand bounding box
        cv2.putText(frame, f"TARGET: {hand_info['handedness'].upper()} HAND", (x_min, y_min - 8), font_body, 0.4, theme_color, 1, cv2.LINE_AA)
        
        # Draw skeleton connections manually with cool custom styles
        # Joint list for drawing lines
        connections = [
            # Thumb
            (0, 1), (1, 2), (2, 3), (3, 4),
            # Index
            (0, 5), (5, 6), (6, 7), (7, 8),
            # Middle
            (9, 10), (10, 11), (11, 12),
            # Ring
            (13, 14), (14, 15), (15, 16),
            # Pinky
            (0, 17), (17, 18), (18, 19), (19, 20),
            # Palm base connections
            (5, 9), (9, 13), (13, 17)
        ]
        
        # Draw connection lines
        for connection in connections:
            pt1 = coords[connection[0]]
            pt2 = coords[connection[1]]
            cv2.line(frame, (pt1['px_x'], pt1['px_y']), (pt2['px_x'], pt2['px_y']), theme_color, 1, cv2.LINE_AA)
            
        # Draw joints (circles)
        for idx, pt in enumerate(coords):
            # Key joints (tips) get larger indicator circles
            is_tip = idx in [4, 8, 12, 16, 20]
            radius = 5 if is_tip else 3
            color = (255, 255, 255) if is_tip else theme_color
            cv2.circle(frame, (pt['px_x'], pt['px_y']), radius, color, -1, cv2.LINE_AA)
            cv2.circle(frame, (pt['px_x'], pt['px_y']), radius + 2, theme_color, 1, cv2.LINE_AA)


def main():
    # Initialize webcam capture
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Could not open webcam. Please verify it is connected and not in use by another program.")
        return

    # Set frame resolution for optimal balance between speed and quality
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Initialize peace gesture detector
    detector = PeaceGestureDetector(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )
    
    # State variables
    blur_intensity = 0.0
    show_hud_overlay = True
    show_skeleton = True
    
    print("\n" + "="*50)
    print(" PROJECT BLUR - GESTURE CONTROLLED SCREEN BLURRING")
    print("="*50)
    print(" Instructions:")
    print(" - Show your hand to the webcam.")
    print(" - Hold up the Peace Sign (Index & Middle extended, others folded) to blur the screen.")
    print(" - Press 'd' to toggle HUD overlay and skeleton graphics.")
    print(" - Press 'q' or 'ESC' to quit the application.")
    print("="*50 + "\n")

    # Time measurement for FPS calculation
    prev_time = time.time()
    fps = 0.0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERROR] Failed to read frame from webcam.")
            break
            
        # Flip frame horizontally to create a natural mirror effect
        frame = cv2.flip(frame, 1)
        original_frame = frame.copy()
        
        # Process the frame for hand landmarks and gesture status
        is_peace_sign, hand_info = detector.process_frame(original_frame)
        
        # Smoothly interpolate the blur intensity factor (0.0 <-> 1.0)
        # We increase or decrease the intensity by a small step per frame
        # to achieve a fade-in and fade-out animation effect.
        transition_speed = 0.08
        if is_peace_sign:
            blur_intensity = min(1.0, blur_intensity + transition_speed)
        else:
            blur_intensity = max(0.0, blur_intensity - transition_speed)
            
        # Apply Gaussian Blur if blur intensity is greater than 0
        if blur_intensity > 0.0:
            # Scale kernel size based on intensity. Must be odd and >= 3.
            # Max kernel size is 51.
            max_ksize = 51
            ksize = int(blur_intensity * (max_ksize - 3)) + 3
            if ksize % 2 == 0:
                ksize += 1
                
            blurred_frame = cv2.GaussianBlur(original_frame, (ksize, ksize), 0)
            
            # Blend original and blurred frames for smooth transition
            # This handles transitions perfectly especially at the very low/high ranges.
            frame = cv2.addWeighted(original_frame, 1.0 - blur_intensity, blurred_frame, blur_intensity, 0)
            
        # Calculate and display FPS
        curr_time = time.time()
        fps = 0.9 * fps + 0.1 * (1.0 / (curr_time - prev_time)) if (curr_time - prev_time) > 0 else fps
        prev_time = curr_time
        
        # Render the premium HUD overlay and skeleton annotations
        if show_hud_overlay:
            draw_hud(frame, hand_info, is_peace_sign, blur_intensity, show_skeleton)
            # Display FPS on screen (outside of glass card for better placement)
            cv2.putText(frame, f"FPS: {fps:.1f}", (frame.shape[1] - 100, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if fps > 25 else (0, 255, 255), 1, cv2.LINE_AA)
        
        # Display the result in a windows with a styled title
        cv2.imshow("Project Blur - Hand Gesture Engine", frame)
        
        # Capture keyboard input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27: # 'q' or ESC
            break
        elif key == ord('d'):
            show_hud_overlay = not show_hud_overlay
            
    # Clean up and release resources
    cap.release()
    cv2.destroyAllWindows()
    detector.close()
    print("[INFO] Application closed successfully.")

if __name__ == "__main__":
    main()
