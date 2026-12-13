FROM python:3.11-slim

WORKDIR /app

# OpenCV(YOLOv8) 실행에 필요한 시스템 라이브러리 설치
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 추론 모델 가중치(ResNet-18, YOLOv8n)를 이미지 내부에 미리 캐싱
RUN python -c "from torchvision import models; models.resnet18(weights=models.ResNet18_Weights.DEFAULT); from ultralytics import YOLO; YOLO('yolov8n.pt')"

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]