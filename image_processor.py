import cv2
import numpy as np

class ImageProcessor:
    @staticmethod
    def process(img_bgr):
        
        gray_raw = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        
        img_fast = cv2.resize(img_bgr, (800, 512), interpolation=cv2.INTER_AREA)
        gray_fast = cv2.cvtColor(img_fast, cv2.COLOR_BGR2GRAY)
        
        focus_score = cv2.Laplacian(gray_fast, cv2.CV_64F).var()
        sobelx = cv2.Sobel(gray_fast, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray_fast, cv2.CV_64F, 0, 1, ksize=3)
        mag = float(np.mean(cv2.magnitude(sobelx, sobely)))
        
        hist_b = cv2.calcHist([img_fast], [0], None, [256], [0, 256])
        color_std = float(np.std(hist_b))
        
        return {
            "resized_img": img_fast,
            "ocr_ready_img": gray_raw,       
            "processed_img": gray_fast,      
            "focus_score": focus_score,
            "gradient_magnitude": mag,
            "color_deviation": color_std
        }