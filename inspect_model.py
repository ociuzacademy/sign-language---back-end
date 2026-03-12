import joblib
import os

model_path = os.path.join('models', 'sign_classifier.pkl')
if os.path.exists(model_path):
    try:
        data = joblib.load(model_path)
        print("Model loaded successfully.")
        print("Type:", type(data))
        if isinstance(data, dict):
            print("Keys:", data.keys())
            if 'model' in data:
                print("Classifier Model:", type(data['model']))
                if hasattr(data['model'], 'classes_'):
                    print("Classes:", data['model'].classes_)
        else:
            print("Data:", data)
    except Exception as e:
        print(f"Error loading model: {e}")
else:
    print(f"Model not found at {model_path}")
