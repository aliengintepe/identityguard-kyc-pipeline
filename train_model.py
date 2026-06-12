import os
import cv2
import joblib
from image_processor import ImageProcessor
from anomaly_detector import AnomalyDetector

def train_segment(folder_name, model_save_name, label):
    train_path = os.path.join("dataset", folder_name)
    if not os.path.exists(train_path): return None

    images = [os.path.join(train_path, f) for f in os.listdir(train_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    feature_list = []

    print(f" Training {label} model: Processing {len(images)} images...")
    
    for img_path in images:
        try:
            img = cv2.imread(img_path)
            if img is None: continue
            
            img_data = ImageProcessor.process(img)
            target_gray = img_data.get("processed_img")
            texture = AnomalyDetector.analyze_texture(target_gray)
            
            feature_list.append([
                float(img_data.get("focus_score", 0)), 
                float(img_data.get("gradient_magnitude", 0)), 
                float(texture),
                float(img_data.get("color_deviation", 0))
            ])
        except:
            continue

    if feature_list:
        model = AnomalyDetector.get_fresh_model()
        model.fit(feature_list)
        os.makedirs("models", exist_ok=True)
        joblib.dump(model, os.path.join("models", model_save_name))
        print(f" {label} model saved.\n")

def main():
    train_segment("train", "anomaly_model_front.pkl", "Front Side")
    train_segment("test_back", "anomaly_model_back.pkl", "Back Side")

if __name__ == "__main__":
    main()