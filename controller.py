from fastapi import FastAPI, File, UploadFile, HTTPException
import cv2
import numpy as np
import joblib
import os
from image_processor import ImageProcessor
from ocr_engine import OcrEngine
from anomaly_detector import AnomalyDetector

app = FastAPI(title="IdentityGuard AI - Final KYC Controller")

MODEL_FRONT_PATH = "models/anomaly_model_front.pkl"
MODEL_BACK_PATH = "models/anomaly_model_back.pkl"

if os.path.exists(MODEL_FRONT_PATH) and os.path.exists(MODEL_BACK_PATH):
    model_front = joblib.load(MODEL_FRONT_PATH)
    model_back = joblib.load(MODEL_BACK_PATH)
else:
    model_front, model_back = None, None

def normalize_tc(tc):
    if tc is None: return None
    tc_str = str(tc).strip().replace(" ", "")
    tc_cleaned = "".join(c for c in tc_str if c.isdigit())
    if len(tc_cleaned) > 11:
        tc_cleaned = tc_cleaned[:11]
    return tc_cleaned if len(tc_cleaned) == 11 or len(tc_cleaned) == 10 else None

def similarity(a, b):
    str_a = normalize_tc(a)
    str_b = normalize_tc(b)
    
    if not str_a or not str_b: return 0.0
    if str_a == str_b: return 1.0
    
    min_len = min(len(str_a), len(str_b))
    matches = sum(1 for i in range(min_len) if str_a[i] == str_b[i])
    return matches / max(len(str_a), len(str_b))

@app.post("/v1/validate-identity")
async def validate_identity(front_file: UploadFile = File(...), back_file: UploadFile = File(...)):
    if not front_file.content_type.startswith("image/") or not back_file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid File Format.")

    try:
        front_img = cv2.imdecode(np.frombuffer(await front_file.read(), np.uint8), cv2.IMREAD_COLOR)
        back_img = cv2.imdecode(np.frombuffer(await back_file.read(), np.uint8), cv2.IMREAD_COLOR)

        if front_img is None or back_img is None: raise ValueError("Images can't be read.")

        front_results = ImageProcessor.process(front_img)
        back_results = ImageProcessor.process(back_img)

        # 1. AI Texture Validation Layer
        f_texture = AnomalyDetector.analyze_texture(front_results["processed_img"])
        b_texture = AnomalyDetector.analyze_texture(back_results["processed_img"])
        is_front_authentic = AnomalyDetector.verify_features(model_front, [[front_results["focus_score"], front_results["gradient_magnitude"], f_texture, front_results["color_deviation"]]])
        is_back_authentic = AnomalyDetector.verify_features(model_back, [[back_results["focus_score"], back_results["gradient_magnitude"], b_texture, back_results["color_deviation"]]])

        # 2. OCR Layer
        front_ocr_data = OcrEngine.extract_front(front_results["ocr_ready_img"])
        back_ocr_data = OcrEngine.extract_back(back_results["ocr_ready_img"])

        front_tc = normalize_tc(front_ocr_data.get("tc_no"))
        back_tc = normalize_tc(back_ocr_data.get("mrz_tc"))

        final_name = front_ocr_data.get("name") or back_ocr_data.get("name")
        final_surname = front_ocr_data.get("surname") or back_ocr_data.get("surname")
        final_tc = front_tc if front_tc else back_tc

        
        
        
        system_approval = bool(is_front_authentic and is_back_authentic)

        return {
            "success": True,
            "system_approval": system_approval,
            "security_report": {
                "is_front_authentic": is_front_authentic,
                "is_back_authentic": is_back_authentic,
                
            },
            "extracted_data": {
                "tc_no": final_tc,
                "mrz_tc_no": back_tc,
                "name": final_name,
                "surname": final_surname,
                
                "raw_mrz_lines": back_ocr_data.get("raw_mrz")
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        await front_file.close()
        await back_file.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("controller:app", host="127.0.0.1", port=8000, reload=True)