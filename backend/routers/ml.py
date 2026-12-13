from fastapi import APIRouter, HTTPException
from services.ml_service import run_eda_datasets, run_titanic_benchmark

router = APIRouter()

@router.get("/eda")
def get_eda():
    try:
        return run_eda_datasets()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"EDA 실행 오류: {str(e)}")

@router.get("/titanic")
def get_titanic_ml():
    try:
        return run_titanic_benchmark()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML 모델 학습 오류: {str(e)}")