import os
import joblib
import numpy as np
import career_data

def test_local_logic():
    print("Starting Direct Local Logic Verification tests...")
    PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
    MODELS_DIR = os.path.join(PROJECT_DIR, 'models')
    
    # 1. Test Model & Scaler Files existence
    scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
    rf_path = os.path.join(MODELS_DIR, 'random_forest_model.pkl')
    
    if os.path.exists(scaler_path) and os.path.exists(rf_path):
        print("[OK] Scaler and RF Model files exist.")
    else:
        print("[FAIL] Model files missing.")
        return
        
    # 2. Test Local ML Prediction
    try:
        scaler = joblib.load(scaler_path)
        rf_model = joblib.load(rf_path)
        
        # Software/Data Science profile input
        features = [9.0, 8.5, 6.0, 6.0, 8.0, 5.0, 5.0, 7.0, 5.0, 85.0]
        features_array = np.array([features])
        scaled_features = scaler.transform(features_array)
        
        prediction = rf_model.predict(scaled_features)[0]
        probabilities = rf_model.predict_proba(scaled_features)[0]
        class_index = list(rf_model.classes_).index(prediction)
        confidence = float(probabilities[class_index])
        
        print(f"[OK] Local ML prediction successful.")
        print(f"     Predicted Career: {prediction}")
        print(f"     Model Confidence: {confidence:.2f}")
        
        # Verify career details lookup
        details = career_data.CAREER_DETAILS.get(prediction)
        if details:
            print(f"[OK] Career details found for '{prediction}' (Department: {details['department']})")
        else:
            print(f"[FAIL] Career details missing for '{prediction}'")
            
    except Exception as e:
        print("[FAIL] Local ML prediction test failed:", e)
        
    # 3. Test Local Class 10 stream mapping logic
    try:
        scores = {"math": 5, "science": 5, "social": 3, "english": 3, "art": 2}
        interests = ["Coding & Technology"]
        hobbies = ["Problem Solving", "Experimenting"]
        
        result = career_data.recommend_stream_class_10(scores, interests, hobbies)
        print(f"[OK] Class 10 stream counselor prediction successful.")
        print(f"     Recommended Stream: {result['recommended_stream']}")
        print(f"     Curriculum: {result['curriculum']}")
        print(f"     Match Score: {result['match_percentage']}%")
    except Exception as e:
        print("[FAIL] Class 10 stream counselor test failed:", e)

if __name__ == "__main__":
    test_local_logic()
