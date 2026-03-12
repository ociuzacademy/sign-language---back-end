import numpy as np
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import os

class LandmarkProcessor:
    _detector = None

    @classmethod
    def get_detector(cls):
        if cls._detector is None:
            # Absolute path to the model file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            model_path = os.path.join(project_root, 'models', 'hand_landmarker.task')
            
            if not os.path.exists(model_path):
                raise FileNotFoundError(f"MediaPipe model not found at {model_path}. Please ensure 'models/hand_landmarker.task' exists.")
                
            base_options = python.BaseOptions(model_asset_path=model_path)
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=1,
                # Lowered thresholds for better detection on static/lesson images
                min_hand_detection_confidence=0.2,
                min_hand_presence_confidence=0.2,
                min_tracking_confidence=0.2
            )
            cls._detector = vision.HandLandmarker.create_from_options(options)
        return cls._detector

    @staticmethod
    def extract_landmarks(image_bytes):
        """
        Extracts hand landmarks from image bytes.
        Pads image to square to fix MediaPipe dimension warnings.
        """
        try:
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return None
            
            # Pad to square to prevent MediaPipe aspect ratio issues
            h, w = img.shape[:2]
            size = max(h, w)
            pad_img = np.zeros((size, size, 3), dtype=np.uint8)
            pad_img[(size-h)//2 : (size-h)//2 + h, (size-w)//2 : (size-w)//2 + w] = img
            
            # Convert to RGB
            img_rgb = cv2.cvtColor(pad_img, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
            
            detector = LandmarkProcessor.get_detector()
            detection_result = detector.detect(mp_image)
            
            if not detection_result.hand_landmarks:
                return None
                
            landmarks = []
            # Take the first hand detected
            for landmark in detection_result.hand_landmarks[0]:
                # We need to remap landmarks back to original coordinates if needed, 
                # but since we normalize later anyway, x/y relative to square is fine.
                landmarks.append({
                    'x': landmark.x,
                    'y': landmark.y,
                    'z': landmark.z
                })
                
            return landmarks
        except Exception as e:
            print(f"Extraction Error: {e}")
            return None

    @staticmethod
    def extract_landmarks_from_video(video_bytes, max_frames=30):
        """
        Extracts landmarks from a video file.
        Samples up to max_frames evenly across the video.
        """
        import tempfile
        
        # Create a temporary file to store video bytes for OpenCV
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
        tfile.write(video_bytes)
        tfile.close()
        
        try:
            cap = cv2.VideoCapture(tfile.name)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if total_frames == 0:
                return None
                
            # Selection logic: extract exactly max_frames
            step = max(1, total_frames // max_frames)
            
            sequence_landmarks = []
            detector = LandmarkProcessor.get_detector()
            
            frame_idx = 0
            while len(sequence_landmarks) < max_frames and frame_idx < total_frames:
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if not ret:
                    break
                    
                img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
                detection_result = detector.detect(mp_image)
                
                if detection_result.hand_landmarks:
                    # Collect landmarks for this frame
                    frame_landmarks = []
                    for landmark in detection_result.hand_landmarks[0]:
                        frame_landmarks.append({
                            'x': landmark.x,
                            'y': landmark.y,
                            'z': landmark.z
                        })
                    sequence_landmarks.append(frame_landmarks)
                
                frame_idx += step
                
            cap.release()
            return sequence_landmarks
        finally:
            if os.path.exists(tfile.name):
                os.unlink(tfile.name)

    @staticmethod
    def normalize_landmarks(landmarks):
        """
        Normalizes hand landmarks to be independent of position and scale.
        Input: List of dicts [{'x':, 'y':, 'z':}, ...] or list of lists
        Output: Flattened numpy array of normalized coordinates.
        """
        if not landmarks:
            return None

        if isinstance(landmarks[0], dict):
            coords = np.array([[l['x'], l['y'], l['z']] for l in landmarks])
        else:
            coords = np.array(landmarks)
        
        # 1. Translate: Center at Wrist (Landmark 0)
        base_coords = coords[0]
        coords = coords - base_coords
        
        # 2. Scale: Normalize by max distance to make hand size uniform
        # We use the distance between wrist (0) and middle finger MCP (9) as a reference scale
        scale = np.linalg.norm(coords[9])
        if scale > 0:
            coords = coords / scale
            
        return coords.flatten()

    @staticmethod
    def calculate_similarity(reference_landmarks, user_landmarks):
        """
        Calculates similarity between reference and user performance.
        Returns a score between 0 and 1.
        """
        try:
            ref_norm = LandmarkProcessor.normalize_landmarks(reference_landmarks)
            user_norm = LandmarkProcessor.normalize_landmarks(user_landmarks)
            
            if ref_norm is None or user_norm is None:
                return 0.0
                
            # Cosine similarity calculation
            dot_product = np.dot(ref_norm, user_norm)
            norm_ref = np.linalg.norm(ref_norm)
            norm_user = np.linalg.norm(user_norm)
            
            if norm_ref == 0 or norm_user == 0:
                return 0.0
                
            similarity = dot_product / (norm_ref * norm_user)
            # Ensure it's between 0 and 1
            return max(0, float(similarity))
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0

    @staticmethod
    def classify_sign(landmarks):
        """
        Classifies a sign using a trained Machine Learning model.
        """
        import joblib
        import os
        from django.conf import settings
        
        # 1. Try to load the trained model
        model_path = os.path.join(settings.BASE_DIR, 'models', 'sign_classifier.pkl')
        if os.path.exists(model_path):
            try:
                model_data = joblib.load(model_path)
                classifier = model_data['model']
                
                # We need to flatten and normalize to match training data
                features = LandmarkProcessor.normalize_landmarks(landmarks).reshape(1, -1)
                prediction = classifier.predict(features)[0]
                probabilities = classifier.predict_proba(features)[0]
                confidence = np.max(probabilities)
                
                return {
                    "sign_name": str(prediction),
                    "confidence": float(confidence),
                    "method": "ml_model"
                }
            except Exception as e:
                print(f"Model Inference Error: {e}")

        # 2. Fallback to basic heuristics
        return LandmarkProcessor.heuristic_detect(landmarks)

    @staticmethod
    def heuristic_detect(landmarks):
        """
        Heuristic-based detection for very basic signs (A, B, 5, etc.)
        """
        if not landmarks: return None
        
        # Tip indices (MediaPipe): 8, 12, 16, 20
        # MCP indices: 5, 9, 13, 17
        try:
            tips_y = [landmarks[8]['y'], landmarks[12]['y'], landmarks[16]['y'], landmarks[20]['y']]
            mcps_y = [landmarks[5]['y'], landmarks[9]['y'], landmarks[13]['y'], landmarks[17]['y']]
            
            # Extended if Tip is significantly ABOVE MCP (smaller Y)
            extended = [tips_y[i] < mcps_y[i] for i in range(4)]
            count = sum(extended)
            
            if count == 4: return {"sign_name": "Open Hand / B", "confidence": 0.6}
            if count == 0: return {"sign_name": "Fist / A", "confidence": 0.6}
            if count == 1 and extended[0]: return {"sign_name": "Index Up / 1", "confidence": 0.6}
            
        except:
            pass
        return None
