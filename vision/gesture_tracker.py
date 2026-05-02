import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import threading
import pyautogui

class GestureTracker:
    def __init__(self):
        base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
        options = vision.HandLandmarkerOptions(base_options=base_options,
                                               running_mode=vision.RunningMode.VIDEO,
                                               num_hands=1,
                                               min_hand_detection_confidence=0.7,
                                               min_hand_presence_confidence=0.7,
                                               min_tracking_confidence=0.7)
        self.hands = vision.HandLandmarker.create_from_options(options)
        self.is_tracking = False
        self.screen_w, self.screen_h = pyautogui.size()
        
    def start_tracking(self, callback):
        """
        callback(x, y, gesture)
        gesture options: 'move', 'click', 'wait'
        """
        self.is_tracking = True
        
        def _track_loop():
            cap = cv2.VideoCapture(0)
            print("Webcam initialized for gesture tracking.")
            
            # Smoothing parameters
            prev_x, prev_y = 0, 0
            smoothing = 5
            
            timestamp_ms = 0
            
            while self.is_tracking and cap.isOpened():
                success, frame = cap.read()
                if not success:
                    continue
                    
                # Flip horizontally for natural mirror behavior
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                
                timestamp_ms += 33 # approx 30 fps
                result = self.hands.detect_for_video(mp_image, timestamp_ms)
                
                gesture = None
                tx, ty = prev_x, prev_y
                
                if result and result.hand_landmarks:
                    for hand_landmarks in result.hand_landmarks:
                        # Index 8 is INDEX_FINGER_TIP, Index 4 is THUMB_TIP
                        index_tip = hand_landmarks[8]
                        thumb_tip = hand_landmarks[4]
                        middle_tip = hand_landmarks[12]
                        ring_tip = hand_landmarks[16]
                        pinky_tip = hand_landmarks[20]
                        wrist = hand_landmarks[0]
                        
                        cam_x = index_tip.x
                        cam_y = index_tip.y
                        
                        raw_tx = int(cam_x * self.screen_w)
                        raw_ty = int(cam_y * self.screen_h)
                        
                        # Smooth movements
                        tx = prev_x + (raw_tx - prev_x) // smoothing
                        ty = prev_y + (raw_ty - prev_y) // smoothing
                        prev_x, prev_y = tx, ty
                        
                        gesture = 'move'
                        
                        # Distances
                        def calc_dist(p1, p2):
                            return ((p1.x - p2.x)**2 + (p1.y - p2.y)**2)**0.5
                            
                        dst_thumb_index = calc_dist(thumb_tip, index_tip)
                        dst_thumb_middle = calc_dist(thumb_tip, middle_tip)
                        dst_thumb_ring = calc_dist(thumb_tip, ring_tip)
                        dst_thumb_pinky = calc_dist(thumb_tip, pinky_tip)
                        dst_index_middle = calc_dist(index_tip, middle_tip)
                        
                        pinch_thresh = 0.05
                        
                        if dst_thumb_index < pinch_thresh and dst_thumb_middle < pinch_thresh:
                            gesture = 'volume'
                        elif dst_thumb_index < pinch_thresh:
                            gesture = 'click'
                        elif dst_thumb_middle < pinch_thresh:
                            gesture = 'double_click'
                        elif dst_thumb_ring < pinch_thresh:
                            gesture = 'right_click'
                        elif dst_thumb_pinky < pinch_thresh:
                            gesture = 'enter'
                        elif dst_index_middle < 0.05 and index_tip.y < wrist.y - 0.1:
                            gesture = 'scroll'
                            
                if gesture:
                    try:
                        callback(tx, ty, gesture)
                    except Exception as e:
                        print(f"Error in vision callback: {e}")
                
            cap.release()
            cv2.destroyAllWindows()
            
        threading.Thread(target=_track_loop, daemon=True).start()
        
    def stop_tracking(self):
        self.is_tracking = False
