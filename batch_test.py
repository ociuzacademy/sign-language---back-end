import os
import sys
import numpy as np
import cv2
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sign.settings')
django.setup()

from ai_core.landmark_processor import LandmarkProcessor

def run_batch_test():
    img_dir = os.path.join('media', 'lesson_images')
    if not os.path.exists(img_dir):
        print(f"Directory not found: {img_dir}")
        return

    images = [f for f in os.listdir(img_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
    images = sorted(images)
    
    print(f"Found {len(images)} images in {img_dir}")
    print("-" * 50)
    print(f"{'Image':<30} | {'Prediction':<15} | {'Confidence'}")
    print("-" * 50)

    for img_name in images:
        img_path = os.path.join(img_dir, img_name)
        try:
            with open(img_path, 'rb') as f:
                image_bytes = f.read()
            
            landmarks = LandmarkProcessor.extract_landmarks(image_bytes)
            if not landmarks:
                result = "No Hand Detected"
                conf = "0%"
            else:
                prediction = LandmarkProcessor.classify_sign(landmarks)
                if prediction:
                    result = prediction.get('sign_name', 'Unknown')
                    conf = f"{prediction.get('confidence', 0)*100:.1f}%"
                else:
                    result = "Unrecognized"
                    conf = "N/A"
            
            print(f"{img_name[:29]:<30} | {result:<15} | {conf}")
        except Exception as e:
            print(f"{img_name[:29]:<30} | Error: {str(e)[:20]}")

if __name__ == "__main__":
    run_batch_test()
