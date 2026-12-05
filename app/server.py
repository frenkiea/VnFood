import io
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image

import inference

RESOURCES = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    model, classes, transform = inference.load_model(inference.CHECKPOINT)
    RESOURCES["model"] = model
    RESOURCES["classes"] = classes
    RESOURCES["transform"] = transform
    yield
    RESOURCES.clear()


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(file: UploadFile):
    data = file.file.read()
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except OSError:
        raise HTTPException(status_code=400, detail="Không đọc được file ảnh")
    results = inference.predict(
        image, RESOURCES["model"], RESOURCES["classes"], RESOURCES["transform"]
    )
    best = results[0]
    sure = best["confidence"] >= 50
    return {
        "label": best["label"],
        "confidence": best["confidence"],
        "sure": sure,
        "top3": results,
    }
