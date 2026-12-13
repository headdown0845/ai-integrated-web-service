from io import BytesIO
import requests
import torch
from PIL import Image
from torchvision import models, transforms
from services.yolo_service import detect_objects

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
resnet_model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT).to(device)
resnet_model.eval()

LABELS_URL = "https://raw.githubusercontent.com/pytorch/hub/master/imagenet_classes.txt"
try:
    resp = requests.get(LABELS_URL, timeout=10)
    categories = [s.strip() for s in resp.text.splitlines()] if resp.ok else [f"Class {i}" for i in range(1000)]
except Exception:
    categories = [f"Class {i}" for i in range(1000)]

preprocess = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

DOG_KEYWORDS = [
    "dog", "puppy", "terrier", "retriever", "spaniel", "poodle",
    "beagle", "husky", "shepherd", "bulldog", "chihuahua", "corgi",
    "pug", "malamute", "collie", "dachshund", "hound", "schnauzer", "pomeranian", "shiba"
]
CAT_KEYWORDS = [
    "cat", "kitten", "tabby", "persian", "siamese", "egyptian", "tiger cat", "lynx"
]

def get_animal_type(class_name: str) -> str:
    lower = class_name.lower()
    if any(k in lower for k in DOG_KEYWORDS):
        return "개 (Dog)"
    if any(k in lower for k in CAT_KEYWORDS):
        return "고양이 (Cat)"
    return "기타 객체"

def classify_dog_cat(image_bytes: bytes):
    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    w, h = img.size

    # 1. 이미지 내 객체 위치 자동 탐지
    yolo_res = detect_objects(image_bytes, conf=0.25)
    detected_objs = yolo_res["detections"]

    # 탐지된 객체가 없으면 전체 이미지를 기본 영역으로 설정
    if not detected_objs:
        detected_objs = [{
            "id": "OBJ-01",
            "label": "full_image",
            "confidence": 100.0,
            "bbox": [0, 0, w, h],
        }]

    # 2. [전체 이미지] + [자동 탐지된 각 객체 영역]을 한 번에 ResNet-18로 추론
    tensors = [preprocess(img)]
    for obj in detected_objs:
        x1, y1, x2, y2 = obj["bbox"]
        tensors.append(preprocess(img.crop((x1, y1, x2, y2))))

    batch_tensor = torch.stack(tensors).to(device)
    with torch.no_grad():
        outputs = resnet_model(batch_tensor)
        probs = torch.nn.functional.softmax(outputs, dim=1)

    # 전체 이미지 대표 판별 결과 (index 0)
    full_prob, full_idx = torch.topk(probs[0], 3)
    top_class = categories[full_idx[0].item()]

    # 자동 탐지된 객체별 정밀 판별 결과 (index 1 ~)
    regions = []
    for i, obj in enumerate(detected_objs, start=1):
        r_prob, r_idx = torch.topk(probs[i], 3)
        r_top_class = categories[r_idx[0].item()]
        regions.append({
            "id": obj["id"],
            "detected_base": obj["label"],
            "bbox": obj["bbox"],
            "predicted_class": r_top_class,
            "confidence": round(r_prob[0].item() * 100, 2),
            "animal_type": get_animal_type(r_top_class),
            "top3": [
                {"class": categories[idx.item()], "prob": round(p.item() * 100, 2)}
                for p, idx in zip(r_prob, r_idx)
            ],
        })

    return {
        "width": w,
        "height": h,
        "detected_count": len(regions),
        "predicted_class": top_class,
        "confidence": round(full_prob[0].item() * 100, 2),
        "animal_type": get_animal_type(top_class),
        "top3": [
            {"품종/클래스": categories[idx.item()], "확률(%)": round(p.item() * 100, 2)}
            for p, idx in zip(full_prob, full_idx)
        ],
        "regions": regions,
    }