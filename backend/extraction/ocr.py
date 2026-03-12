import cv2
import numpy as np

class OCRExtractor:
    def __init__(self, use_gpu=False):
        try:
            from paddleocr import PaddleOCR
            self.ocr = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=use_gpu)
            self.available = True
        except Exception as e:
            print(f"PaddleOCR initialization failed: {e}. OCR will be disabled.")
            self.available = False

    def extract_text(self, image_path_or_nparray):
        if not self.available:
            return []
        
        try:
            result = self.ocr.ocr(image_path_or_nparray, cls=True)
            full_text = []
            if result:
                for idx in range(len(result)):
                    res = result[idx]
                    if res:
                        for line in res:
                            full_text.append({
                                "bbox": line[0],
                                "text": line[1][0],
                                "conf": float(line[1][1])
                            })
            return full_text
        except Exception as e:
            print(f"OCR Extraction Error: {e}")
            return []

if __name__ == "__main__":
    # Test script
    extractor = OCRExtractor()
    print("OCR extractor initialized.")
