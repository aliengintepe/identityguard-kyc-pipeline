from skimage.feature import local_binary_pattern
from sklearn.ensemble import IsolationForest
import numpy as np

class AnomalyDetector:
    @staticmethod
    def get_fresh_model():
        return IsolationForest(contamination=0.01, random_state=42)
    
    @staticmethod
    def analyze_texture(gray_img):
        lbp = local_binary_pattern(gray_img, 8, 1, method='uniform')
        return float(np.std(lbp))

    @staticmethod
    def verify_features(trained_model, features):
        if trained_model is None:
            return False
        clean_features = np.nan_to_num(features)
        prediction = trained_model.predict(clean_features)
        return True if prediction[0] == 1 else False