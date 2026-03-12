import os
import sys
import numpy as np
import cv2

# Add current directory to path so we can import ai_core
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_core.landmark_processor import LandmarkProcessor

def test_model(image_path):
    print(f"--- Testing Sign Recognition ---")
    print(f"Image: {image_path}")
    
    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    # Check if classifier exists
    project_root = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(project_root, 'models', 'sign_classifier.pkl')
    
    # Mocking settings.BASE_DIR for LandmarkProcessor.classify_sign
    class MockSettings:
        BASE_DIR = project_root
    
    import ai_core.landmark_processor
    # We need to inject this into the module where classify_sign is defined
    # But classify_sign imports it locally. 
    # Let's see if we can just set it in sys.modules or provide a dummy django settings
    
    if not os.environ.get('DJANGO_SETTINGS_MODULE'):
        os.environ['DJANGO_SETTINGS_MODULE'] = 'sign.settings'
        import django
        django.setup()

    try:
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
            
        print("Extracting landmarks...")
        landmarks = LandmarkProcessor.extract_landmarks(image_bytes)
        
        if not landmarks:
            print("No hands detected in the image.")
            return
            
        print(f"Detected {len(landmarks)} landmarks.")
        
        print("Classifying sign...")
        prediction = LandmarkProcessor.classify_sign(landmarks)
        
        if prediction:
            print("\n" + "="*30)
            print(f"PREDICTED SIGN: {prediction.get('sign_name')}")
            print(f"CONFIDENCE:     {prediction.get('confidence', 0)*100:.2f}%")
            print(f"METHOD:         {prediction.get('method', 'Heuristic')}")
            print("="*30)
        else:
            print("Could not identify the sign.")
            
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # Default test image
    test_img = os.path.join('media', 'lesson_images', 'sign_a.png')
    
    if len(sys.argv) > 1:
        test_img = sys.argv[1]
        
    test_model(test_img)
