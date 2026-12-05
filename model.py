import torch
from torch import nn
from torchvision.models import convnext_tiny, ConvNeXt_Tiny_Weights


def build_model(num_classes, pretrained=True):
    if pretrained:
        weights = ConvNeXt_Tiny_Weights.DEFAULT
    else:
        weights = None
    model = convnext_tiny(weights=weights)
    model.classifier[2] = nn.Linear(model.classifier[2].in_features, num_classes)
    return model


if __name__ == "__main__":
    x = torch.rand(2, 3, 224, 224)
    model = build_model(30, pretrained=False)
    print(model(x).shape)
