import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report

# Setup paths
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(PROJECT_DIR, 'career_dataset.csv')
MODELS_DIR = os.path.join(PROJECT_DIR, 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

# 1. Generate Realistic Synthetic Dataset
def generate_dataset(num_samples=2500):
    np.random.seed(42)
    
    # Feature columns:
    # 1. Logical_Thinking (1-10)
    # 2. Coding_Skills (1-10)
    # 3. Communication_Skills (1-10)
    # 4. Creativity (1-10)
    # 5. Mathematics (1-10)
    # 6. Design_Skills (1-10)
    # 7. Writing_Skills (1-10)
    # 8. Science_Interest (1-10)
    # 9. Business_Interest (1-10)
    # 10. Academic_Score (50-100)
    
    careers = [
        "Software Engineer", "Data Scientist", "Cybersecurity Specialist", 
        "Cloud Architect", "UI/UX Designer", "Graphic Designer", 
        "Content Writer", "Digital Marketer", "Financial Analyst", 
        "Investment Banker", "HR Manager", "Healthcare Analyst", 
        "Bioinformatician", "Clinical Researcher", "Animator"
    ]
    
    data = []
    
    for _ in range(num_samples):
        # Pick a random target career to generate features matching its profile
        career = np.random.choice(careers)
        
        # Base distributions (mean, std) for each skill based on career profile
        # Features: [Logical, Coding, Comm, Creative, Math, Design, Write, Science, Business, Academics]
        if career == "Software Engineer":
            profile = [8.5, 9.0, 5.5, 6.0, 8.0, 5.0, 5.0, 7.0, 5.0, 80]
        elif career == "Data Scientist":
            profile = [9.0, 8.5, 6.5, 6.0, 9.0, 5.0, 6.0, 8.0, 6.5, 85]
        elif career == "Cybersecurity Specialist":
            profile = [8.5, 7.5, 6.0, 5.0, 7.0, 4.0, 5.5, 7.5, 5.0, 78]
        elif career == "Cloud Architect":
            profile = [8.0, 8.0, 7.5, 6.0, 7.0, 5.5, 6.0, 7.0, 7.5, 82]
        elif career == "UI/UX Designer":
            profile = [7.0, 5.0, 7.5, 9.0, 5.0, 9.0, 6.0, 5.0, 7.0, 76]
        elif career == "Graphic Designer":
            profile = [6.0, 3.0, 7.0, 9.5, 4.0, 9.5, 6.0, 4.0, 6.0, 70]
        elif career == "Content Writer":
            profile = [6.5, 2.0, 8.5, 8.5, 4.0, 5.0, 9.5, 5.0, 6.0, 75]
        elif career == "Digital Marketer":
            profile = [7.0, 4.0, 9.0, 8.0, 6.0, 7.0, 7.5, 5.0, 9.0, 72]
        elif career == "Financial Analyst":
            profile = [8.5, 5.0, 7.5, 5.5, 9.0, 4.0, 6.5, 6.0, 8.5, 82]
        elif career == "Investment Banker":
            profile = [8.5, 4.0, 9.0, 6.0, 9.0, 4.0, 7.0, 5.0, 9.5, 90]
        elif career == "HR Manager":
            profile = [7.0, 2.0, 9.5, 6.5, 5.0, 4.0, 7.5, 5.0, 8.5, 75]
        elif career == "Healthcare Analyst":
            profile = [8.0, 6.0, 7.0, 5.5, 7.5, 4.0, 7.0, 9.0, 6.0, 80]
        elif career == "Bioinformatician":
            profile = [8.5, 8.0, 6.0, 6.0, 8.5, 4.0, 6.5, 9.5, 5.0, 85]
        elif career == "Clinical Researcher":
            profile = [8.5, 4.0, 7.0, 6.0, 7.0, 4.0, 8.5, 9.5, 5.0, 82]
        elif career == "Animator":
            profile = [6.5, 5.5, 6.5, 9.5, 4.0, 9.0, 5.5, 4.0, 5.5, 72]
            
        # Add random noise (normal distribution) to skills, clip to 1-10 range
        skills = []
        for val in profile[:-1]:
            noisy_val = np.random.normal(val, 1.0)
            skills.append(np.clip(round(noisy_val, 1), 1.0, 10.0))
            
        # Add random noise to academic score, clip to 50-100 range
        academic_val = np.random.normal(profile[-1], 6.0)
        skills.append(np.clip(round(academic_val, 1), 50.0, 100.0))
        
        # Append features + target career label
        data.append(skills + [career])
        
    columns = [
        "Logical_Thinking", "Coding_Skills", "Communication_Skills", "Creativity",
        "Mathematics", "Design_Skills", "Writing_Skills", "Science_Interest",
        "Business_Interest", "Academic_Score", "Career"
    ]
    
    df = pd.DataFrame(data, columns=columns)
    df.to_csv(DATASET_PATH, index=False)
    print(f"Dataset generated and saved to {DATASET_PATH} with {num_samples} records.")
    return df

# 2. Train and Evaluate Models
def train_and_save_models():
    # Load dataset
    if not os.path.exists(DATASET_PATH):
        df = generate_dataset()
    else:
        df = pd.read_csv(DATASET_PATH)
        
    X = df.drop(columns=['Career'])
    y = df['Career']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save the scaler
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler.pkl'))
    
    # Dict to hold trained models
    models = {
        "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, max_depth=12),
        "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=10),
        "KNN": KNeighborsClassifier(n_neighbors=7)
    }
    
    metrics = {}
    
    for name, model in models.items():
        # Train model
        model.fit(X_train_scaled, y_train)
        
        # Predict & Evaluate
        y_pred = model.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        metrics[name] = {
            "accuracy": round(float(acc) * 100, 2),
            "report": classification_report(y_test, y_pred, output_dict=True)
        }
        
        # Save model
        model_filename = name.lower().replace(" ", "_") + "_model.pkl"
        joblib.dump(model, os.path.join(MODELS_DIR, model_filename))
        print(f"{name} Model trained with accuracy: {acc*100:.2f}%")
        
    # Get feature importances from Random Forest
    rf_model = models["Random Forest"]
    importances = rf_model.feature_importances_
    feature_names = list(X.columns)
    feature_importance_dict = {
        name: round(float(imp) * 100, 2) 
        for name, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True)
    }
    
    # Compile training summary metrics
    summary = {
        "model_accuracies": {k: v["accuracy"] for k, v in metrics.items()},
        "feature_importances": feature_importance_dict,
        "features": feature_names
    }
    
    with open(os.path.join(MODELS_DIR, 'model_metrics.json'), 'w') as f:
        json.dump(summary, f, indent=4)
        
    print("Training complete. Models and metrics saved successfully in 'models/' directory.")

if __name__ == "__main__":
    train_and_save_models()
