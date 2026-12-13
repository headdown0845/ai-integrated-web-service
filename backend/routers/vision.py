from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from services.cnn_service import classify_dog_cat
from services.yolo_service import detect_objects

router = APIRouter()

@router.post("/cnn")
async def predict_cnn(file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()
        return classify_dog_cat(image_bytes)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CNN 이미지 분류 오류: {str(e)}")

@router.post("/yolo")
async def predict_yolo(file: UploadFile = File(...), conf: float = Form(0.25)):
    try:
        image_bytes = await file.read()
        return detect_objects(image_bytes, conf=conf)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"YOLO 객체 탐지 오류: {str(e)}")