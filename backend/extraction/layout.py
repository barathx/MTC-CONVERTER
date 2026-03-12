import cv2
from ultralytics import YOLO
import numpy as np

class LayoutDetector:
    def __init__(self, model_path="models/doclayout-yolo.pt"):
        # Placeholder for model path, in a real scenario we'd download the weights
        # For now, we initialize with a standard yolov8n if the specific one isn't found
        try:
            self.model = YOLO(model_path)
        except:
            print(f"Model {model_path} not found. Using yolov8n as fallback.")
            self.model = YOLO("yolov8n.pt")

    def detect(self, image_path):
        results = self.model(image_path)
        detections = []
        for result in results:
            for box in result.boxes:
                detections.append({
                    "bbox": box.xyxy[0].tolist(),
                    "conf": float(box.conf[0]),
                    "class": int(box.cls[0]),
                    "label": self.model.names[int(box.cls[0])]
                })
        return detections

if __name__ == "__main__":
    # Test script
    detector = LayoutDetector()
    print("Layout detector initialized.")
