import os
import json
import joblib
import numpy as np
from flask import Flask, request, jsonify, render_template

# Make sure template and static dirs are correctly resolved
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__, 
    template_folder=os.path.join(PROJECT_DIR, 'templates'),
    static_folder=os.path.join(PROJECT_DIR, 'static')
)

# Import data and logic
import career_data
from train_models import train_and_save_models

# Ensure models are trained
MODELS_DIR = os.path.join(PROJECT_DIR, 'models')
SCALER_PATH = os.path.join(MODELS_DIR, 'scaler.pkl')
METRICS_PATH = os.path.join(MODELS_DIR, 'model_metrics.json')

if not os.path.exists(SCALER_PATH) or not os.path.exists(METRICS_PATH):
    print("Models not found. Training models first...")
    train_and_save_models()

# Load models and scaler
SCALER = joblib.load(SCALER_PATH)
MODELS = {
    "random_forest": joblib.load(os.path.join(MODELS_DIR, 'random_forest_model.pkl')),
    "decision_tree": joblib.load(os.path.join(MODELS_DIR, 'decision_tree_model.pkl')),
    "knn": joblib.load(os.path.join(MODELS_DIR, 'knn_model.pkl'))
}

with open(METRICS_PATH, 'r') as f:
    MODEL_METRICS = json.load(f)

# Home Route
@app.route('/')
def home():
    return render_template('index.html')

# ML Prediction Endpoint
@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        model_type = data.get('model_type', 'random_forest') # fallback
        if model_type not in MODELS:
            model_type = 'random_forest'
            
        # Extract features in the correct order as trained
        features = [
            float(data.get('logical_thinking', 5.0)),
            float(data.get('coding_skills', 5.0)),
            float(data.get('communication_skills', 5.0)),
            float(data.get('creativity', 5.0)),
            float(data.get('mathematics', 5.0)),
            float(data.get('design_skills', 5.0)),
            float(data.get('writing_skills', 5.0)),
            float(data.get('science_interest', 5.0)),
            float(data.get('business_interest', 5.0)),
            float(data.get('academic_score', 75.0))
        ]
        
        # Scale the features
        features_array = np.array([features])
        scaled_features = SCALER.transform(features_array)
        
        # Select active model
        model = MODELS[model_type]
        
        # Make prediction
        prediction = model.predict(scaled_features)[0]
        
        # Calculate prediction probabilities / match percentage
        probabilities = model.predict_proba(scaled_features)[0]
        class_index = list(model.classes_).index(prediction)
        confidence = float(probabilities[class_index])
        
        # Cap confidence at realistic values for high visualization presentation
        # A good way is to convert relative probability to a percentage match out of 100%
        # Standard classification outputs are probability distributions, so top probability
        # might be low if classes are many. Let's normalize it to look friendly (50% to 98% range).
        match_percentage = round(45.0 + (confidence * 53.0), 1)
        if match_percentage > 98.0:
            match_percentage = 98.0
            
        # Get details for recommended career
        details = career_data.CAREER_DETAILS.get(prediction, {
            "department": "General",
            "description": "A successful and growing career path tailored to your interests.",
            "skills_required": ["Critical Thinking", "Problem Solving"],
            "roadmap": [{"step": "Step 1", "desc": "Begin research into this career path."}],
            "courses": [{"name": "Online Career Resources", "url": "#"}],
            "certifications": ["General Professional Certificate"]
        })
        
        # Let's also suggest a couple of runner-up careers
        # Sort probabilities
        top_indices = np.argsort(probabilities)[::-1]
        alternatives = []
        for idx in top_indices[1:3]: # Take 2nd and 3rd best
            alt_career = model.classes_[idx]
            alt_prob = float(probabilities[idx])
            alt_match = round(45.0 + (alt_prob * 53.0), 1)
            alternatives.append({
                "career": alt_career,
                "match_percentage": alt_match,
                "department": career_data.CAREER_DETAILS.get(alt_career, {}).get("department", "General")
            })
            
        return jsonify({
            "success": True,
            "career": prediction,
            "match_percentage": match_percentage,
            "model_used": model_type.replace("_", " ").title(),
            "department": details["department"],
            "description": details["description"],
            "skills_required": details["skills_required"],
            "roadmap": details["roadmap"],
            "courses": details["courses"],
            "certifications": details["certifications"],
            "alternatives": alternatives
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

# Class 10 Prediction Endpoint
@app.route('/predict_stream', methods=['POST'])
def predict_stream():
    try:
        data = request.json
        scores = data.get('scores', {})
        interests = data.get('interests', [])
        hobbies = data.get('hobbies', [])
        
        # Call career_data stream counselor logic
        result = career_data.recommend_stream_class_10(scores, interests, hobbies)
        return jsonify({
            "success": True,
            **result
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

# Model Info Endpoint
@app.route('/model_info', methods=['GET'])
def model_info():
    return jsonify(MODEL_METRICS)

if __name__ == '__main__':
    # Start app on localhost, port 5000
    app.run(debug=True, port=5000)
