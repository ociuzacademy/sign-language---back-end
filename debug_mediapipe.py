import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import cv2
import numpy as np
import os

def debug_detection(image_path):
    model_path = os.path.join('models', 'hand_landmarker.task')
    if not os.path.exists(model_path):
        print(f"Model not found at {model_path}")
        return

    print(f"Loading model from {model_path}...")
    base_options = python.BaseOptions(model_asset_path=model_path)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        num_hands=1,
        min_hand_detection_confidence=0.1,  # Lower confidence for debugging
        min_hand_presence_confidence=0.1,
        min_tracking_confidence=0.1
    )
    
    try:
        detector = vision.HandLandmarker.create_from_options(options)
        print("Detector created successfully.")
        
        img = cv2.imread(image_path)
        if img is None:
            print(f"Failed to load image at {image_path}")
            return
            
        print(f"Image loaded: {img.shape}")
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        print("Running detection...")
        detection_result = detector.detect(mp_image)
        
        if detection_result.hand_landmarks:
            print(f"SUCCESS: Detected {len(detection_result.hand_landmarks)} hand(s).")
            for i, hand in enumerate(detection_result.hand_landmarks):
                print(f"Hand {i} has {len(hand)} landmarks.")
        else:
            print("FAILURE: No hand landmarks detected.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_images = [
        'media/lesson_images/sign_a.png',
        'media/lesson_images/6b2342c3-8e09-4dd8-b512-680f9b76d2e1.jpeg',
        'media/lesson_images/asl_num_1.png'
    ]
    for img in test_images:
        print(f"\n--- Testing {img} ---")
        debug_detection(img)
