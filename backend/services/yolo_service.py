from io import BytesIO
from PIL import Image
from ultralytics import YOLO

# 경량 YOLOv8 Nano 모델 로드 (3번 정밀 분류와 4번 객체 탐지에서 공용 사용)
yolo_model = YOLO("yolov8n.pt")


def detect_objects(image_bytes: bytes, conf: float = 0.25):
    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    w, h = img.size

    results = yolo_model.predict(img, conf=conf, verbose=False)
    r = results[0]

    detections = []
    for idx, box in enumerate(r.boxes):
        cls_id = int(box.cls[0])
        x1, y1, x2, y2 = [int(round(v)) for v in box.xyxy[0].tolist()]
        # 이미지 경계 안으로 좌표 보정
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        if x2 <= x1 or y2 <= y1:
            continue

        detections.append({
            "id": f"OBJ-{idx + 1:02d}",
            "label": r.names[cls_id],
            "confidence": round(float(box.conf[0]) * 100, 2),
            "bbox": [x1, y1, x2, y2],
            "area": (x2 - x1) * (y2 - y1),
        })

    # 큰 박스를 먼저, 작은 박스를 나중에 배치해 겹친 객체도 마우스 오버가 잘 되도록 정렬
    detections.sort(key=lambda d: d["area"], reverse=True)

    return {
        "width": w,
        "height": h,
        "count": len(detections),
        "detections": detections,
    }