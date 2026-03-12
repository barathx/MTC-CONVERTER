# MTC Verification AI System

AI-powered system to automatically extract data from Material Test Certificate (MTC) PDFs and verify values against material standards.

## 🚀 The Easiest Way to Run (Recommended)
Due to complex AI dependencies (PaddleOCR, PyTorch), we recommend using **Docker**. This will "run all" (Backend + Frontend) in one command without environment issues.

1. **Make sure Docker Desktop is running**.
2. **Build and Run**:
   ```powershell
   docker build -t mtc-verifier .
   docker run -p 8000:8000 mtc-verifier
   ```
3. Open `http://localhost:8000` in your browser.

---

## 🛠️ Manual Run (Local)

### 1. Backend
```powershell
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```
*Note: If you see `ImportError: generic_type...`, it is a known PaddleOCR conflict. Use Docker instead.*

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```

## Features
- **PDF Extraction**: Extracts Heat number, Material grade, Chemical composition, and Mechanical properties.
- **AI Pipeline**: Uses YOLOv8 for layout and PaddleOCR for text.
- **Verification Engine**: Compares extracted data against industry standards.
- **Premium Dashboard**: Modern React.js interface with glassmorphism design.

## Deployment
This project is ready for deployment on **Render**, **Railway**, or **HuggingFace Spaces** using the provided `Dockerfile`.
