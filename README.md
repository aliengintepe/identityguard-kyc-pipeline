# 🛡️ IdentityGuard AI: Dual-Layer KYC Verification & Anomaly Detection Pipeline

IdentityGuard AI is an enterprise-grade, asynchronous Know Your Customer (KYC) verification framework. The system combines programmatic synthetic dataset generation via **Pillow**, unsupervised machine learning (**Isolation Forest**) for hardware-agnostic document authenticity/texture analysis, and segmented **Tesseract OCR** for automated metadata extraction.

The architecture is split into a robust **FastAPI microservice backend** and an interactive **Streamlit web demonstration portal**, communicating over a structured REST API.

---

## 🚀 Key Engineering Highlights

- **Synthetic Dataset Factory (`data_generator.py`):** Solves cold-start data scarcity and privacy regulation bottlenecks (GDPR/KVKK) by programmatically generating thousands of paired front/back identity documents using **Pillow (PIL)**. It maps dynamic data fields, handles rotated security stamps, and generates compliant Machine Readable Zone (MRZ) string bands with formal weighted checksums (`calculate_mrz_checksum`).
- **Unsupervised Anomaly Detection Layer (`anomaly_detector.py`):** Trains an **Isolation Forest** model on stateless statistical features extracted from document matrices: Laplacian focus variance, Sobel gradient magnitudes, Local Binary Patterns (LBP) uniform texture standard deviations, and color distribution metrics. This validates whether the physical texture of the card matches an authentic document footprint without requiring deep-learning GPU servers.
- **Segmented ROI OCR Strategy (`ocr_engine.py`):** Instead of executing blind full-page scans, the pipeline projects static Region of Interest (ROI) bounding boxes mapping specific data layouts (T.C. Number, Name, Surname, MRZ bands). Images are upscaled via cubic interpolation (`cv2.INTER_CUBIC`) and binarized via **Otsu's Thresholding** before hitting Tesseract, minimizing Word Error Rates (WER).
- **Decoupled RESTful Architecture:** Completely isolates presentation and computation. `app.py` acts as a pure reactive client driving binary payloads to a production-configured FastAPI microservice router (`controller.py`), ensuring scalability and clean boundaries.
- **Fail-Safe String I/O Normalization:** Integrates strict regex filtering and structural cleanup routines to normalize text outputs, sanitize digital OCR noise, and repair character swap anomalies (e.g., parsing `I`/`l` as `1` or `O` as `0`) during data extraction.

---

## 🛠️ Tech Stack

- **Backend Framework:** FastAPI (Uvicorn ASGI server)
- **Frontend Framework:** Streamlit (Reactive Web Portal)
- **Machine Learning:** Scikit-Learn (Isolation Forest), Scikit-Image (Local Binary Patterns)
- **Data Synthesis:** Pillow (PIL)
- **Computer Vision & OCR:** OpenCV (cv2), NumPy, Pytesseract (Tesseract OCR Engine)

---

## 📂 Project Architecture

```text
IdentityGuard-KYC-Pipeline/
│
├── app.py                  # Streamlit Web Presentation Client
├── controller.py           # FastAPI Microservice Router & Pipeline Coordinator
├── data_generator.py       # Pillow-based Synthetic Data Factory & Checksum Generator
├── train_model.py          # Machine Learning Training Pipeline
├── anomaly_detector.py     # LBP Texture Extraction & Isolation Forest Model Defs
├── image_processor.py      # Core Computer Vision Filters & Feature Extractors
├── ocr_engine.py           # Segmented ROI Tesseract Routing & MRZ Parsing
└── README.md               # Production documentation
