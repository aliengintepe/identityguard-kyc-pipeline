import cv2
import pytesseract
import re
import os

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class OcrEngine:
    @staticmethod
    def clean_text(text):
        cleaned = re.sub(r'[^A-ZÇĞİÖŞÜ ]', '', text.upper()).strip()
        for word in ["SOYADI", "SURNAME", "ADI", "GIVEN", "NAME", "REPUBLIC", "TURKEY", "IDENTITY", "KIMLIK", "KARTI"]:
            cleaned = cleaned.replace(word, "")
        return cleaned.strip()

    @staticmethod
    def extract_front(gray_img):
        h, w = gray_img.shape[:2]
        
        regions = {
            "tc_no": gray_img[min(h, 3300):min(h, 3700), min(w, 500):min(w, 3300)],    
            "surname": gray_img[min(h, 3900):min(h, 4250), min(w, 2400):min(w, 5100)],  
            "name": gray_img[min(h, 4350):min(h, 4700), min(w, 2400):min(w, 5100)]       
        }
        
        os.makedirs("ocr_debug", exist_ok=True)
        results = {}
        
        
        text_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZÇĞİÖŞÜ '
        tc_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789'
        
        for field_name, roi in regions.items():
            if roi is None or roi.size == 0:
                results[field_name] = ""
                continue
            
           
            roi_large = cv2.resize(roi, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
            _, roi_thresh = cv2.threshold(roi_large, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            cv2.imwrite(f"ocr_debug/{field_name}.jpg", roi_thresh)
            
            
            current_config = tc_config if field_name == "tc_no" else text_config
            text = pytesseract.image_to_string(roi_thresh, lang='tur', config=current_config)
            
            if field_name == "tc_no":
                corrected_front_tc = text.strip().replace("I", "1").replace("l", "1").replace("O", "0").replace("L", "1")
                results[field_name] = corrected_front_tc
            else:
                results[field_name] = OcrEngine.clean_text(text)

        raw_tc_text = "".join(filter(str.isdigit, results.get("tc_no", "")))
        tc_match = re.findall(r'\d{10,11}', raw_tc_text)
        
        if tc_match:
            tc_cleaned = tc_match[0]
        else:
            tc_cleaned = raw_tc_text[:11] if len(raw_tc_text) >= 10 else raw_tc_text

        results["tc_no"] = tc_cleaned if tc_cleaned else None
        results["is_tc_valid"] = bool(tc_cleaned and len(tc_cleaned) >= 10)
        return results

    @staticmethod
    def extract_back(gray_img):
        h, w = gray_img.shape[:2]
        mrz_roi = gray_img[min(h, 4800):h, min(w, 500):min(w, 5900)]
        
        if mrz_roi is None or mrz_roi.size == 0:
            return {"mrz_tc": None, "name": None, "surname": None, "raw_mrz": []}
            
       
        mrz_large = cv2.resize(mrz_roi, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
        _, mrz_thresh = cv2.threshold(mrz_large, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        cv2.imwrite("ocr_debug/mrz_band.jpg", mrz_thresh)
        
        config = '--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789<'
        
       
        text = pytesseract.image_to_string(mrz_thresh, lang='eng', config=config)
        
        raw_lines = text.split("\n")
        mrz_lines = [re.sub(r'[^A-Z0-9<]', '', l.upper()).strip() for l in raw_lines if len(l.strip()) >= 15]

        mrz_tc, surname, name = None, None, None
        
        if len(mrz_lines) >= 1:
            line1 = mrz_lines[0]
            parts = [p for p in line1.split("<") if p]
            
            if len(parts) >= 3:
                raw_tc_part = parts[2]
                corrected_mrz_tc = raw_tc_part.replace("I", "1").replace("l", "1").replace("O", "0").replace("L", "1")
                mrz_tc = "".join(filter(str.isdigit, corrected_mrz_tc))[:11]

        for line in mrz_lines:
            if "==" in line or "<<" in line:
                mrz_parts = line.split("<<" if "<<" in line else "==")
                if len(mrz_parts) >= 2:
                    surname = mrz_parts[0].replace("<", "").replace("0", "O")
                    name = " ".join(p.replace("<", "").replace("0", "O").strip() for p in mrz_parts[1:] if p)

        return {"mrz_tc": mrz_tc, "name": name, "surname": surname, "raw_mrz": mrz_lines[:3]}