import sys

import torch
from torch import nn
from torchvision import models
from PIL import Image

CHECKPOINT = "convnext_tiny_aug_best.pt"


def load_model(path):
    checkpoint = torch.load(path, map_location="cpu")
    classes = checkpoint["classes"]
    model = models.convnext_tiny(weights=None)
    model.classifier[2] = nn.Linear(768, len(classes))
    model.load_state_dict(checkpoint["model"])
    model.eval()
    transform = models.ConvNeXt_Tiny_Weights.DEFAULT.transforms()
    return model, classes, transform


def predict(image, model, classes, transform, k=3):
    image = image.convert("RGB")
    x = transform(image)
    x = x.unsqueeze(0)
    with torch.no_grad():
        logits = model(x)
    probs = torch.softmax(logits, dim=1)
    top_probs, top_idx = torch.topk(probs, k=k, dim=1)
    results = []
    for i in range(k):
        idx = top_idx[0, i].item()
        percent = top_probs[0, i].item() * 100
        results.append({"label": classes[idx], "confidence": round(percent, 2)})
    return results


if __name__ == "__main__":
    model, classes, transform = load_model(CHECKPOINT)
    image = Image.open(sys.argv[1])
    results = predict(image, model, classes, transform)
    for r in results:
        print(r["label"], r["confidence"], "%")
