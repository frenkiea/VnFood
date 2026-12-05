import os
import argparse

import torch
import torch.nn as nn
from torch.optim import SGD
from torch.utils.data import DataLoader
from torch.utils.tensorboard import SummaryWriter
from sklearn.metrics import confusion_matrix
from torchvision.models import ConvNeXt_Tiny_Weights
from torchvision.transforms import (
    Compose,
    RandomResizedCrop,
    RandomHorizontalFlip,
    RandomApply,
    ColorJitter,
    TrivialAugmentWide,
    ToTensor,
    Normalize,
    RandomErasing,
)
from tqdm import tqdm

from dataset import FoodDataset
from model import build_model
from utils import plot_confusion_matrix

RUN_NAME = "convnext_tiny_aug"


def build_transforms():
    val_transform = ConvNeXt_Tiny_Weights.DEFAULT.transforms()
    crop = val_transform.crop_size[0]
    train_transform = Compose([
        RandomResizedCrop(crop, scale=(0.7, 1.0)),
        RandomHorizontalFlip(),
        RandomApply([ColorJitter(0.2, 0.2, 0.2, 0.02)], p=0.8),
        TrivialAugmentWide(),
        ToTensor(),
        Normalize(mean=val_transform.mean, std=val_transform.std),
        RandomErasing(p=0.25),
    ])
    return train_transform, val_transform


def get_arg():
    parser = argparse.ArgumentParser()
    parser.add_argument("-e", "--epochs", type=int, default=12)
    parser.add_argument("-l", "--lr", type=float, default=0.001)
    parser.add_argument("-m", "--momentum", type=float, default=0.9)
    parser.add_argument("-w", "--weight_decay", type=float, default=0.0)
    parser.add_argument("-n", "--num_workers", type=int, default=4)
    parser.add_argument("-b", "--batch_size", type=int, default=32)
    parser.add_argument("-p", "--path", type=str, default="./data/Images")
    parser.add_argument("-o", "--output", type=str, default=".")
    parser.add_argument("-r", "--resume", action="store_true")
    parser.add_argument("--resume_path", type=str, default=None)
    arg = parser.parse_args()
    return arg


def train():
    # Config
    device = "cuda" if torch.cuda.is_available() else "cpu"
    arg = get_arg()

    checkpoint_dir = os.path.join(arg.output, "checkpoints")
    log_dir = os.path.join(arg.output, "runs", RUN_NAME)
    os.makedirs(checkpoint_dir, exist_ok=True)
    last_path = os.path.join(checkpoint_dir, RUN_NAME + "_last.pt")
    best_path = os.path.join(checkpoint_dir, RUN_NAME + "_best.pt")
    result_path = os.path.join(arg.output, RUN_NAME + "_results.csv")

    # Load data
    train_transform, val_transform = build_transforms()

    train_data = FoodDataset(path=arg.path, isTrain=True, transform=train_transform)
    train_loader = DataLoader(
        dataset=train_data,
        batch_size=arg.batch_size,
        shuffle=True,
        num_workers=arg.num_workers,
        persistent_workers=arg.num_workers > 0,
        drop_last=True,
    )
    val_data = FoodDataset(
        path=arg.path, isTrain=False, classes=train_data.classes, transform=val_transform
    )
    val_loader = DataLoader(
        dataset=val_data,
        batch_size=arg.batch_size,
        shuffle=False,
        num_workers=arg.num_workers,
        persistent_workers=arg.num_workers > 0,
        drop_last=False,
    )
    print("So mon:", len(train_data.classes), "| Train:", len(train_data), "| Val:", len(val_data))

    # Model Config
    model = build_model(len(train_data.classes), pretrained=True)
    model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = SGD(
        params=model.parameters(),
        lr=arg.lr,
        momentum=arg.momentum,
        weight_decay=arg.weight_decay,
    )

    if arg.resume:
        if arg.resume_path is not None:
            load_path = arg.resume_path
        else:
            load_path = last_path
        checkpoint = torch.load(load_path, map_location=device)
        model.load_state_dict(checkpoint["model"])
        optimizer.load_state_dict(checkpoint["optimizer"])
        for group in optimizer.param_groups:
            group["lr"] = arg.lr
        best_acc = checkpoint["best_acc"]
        start_epoch = checkpoint["epoch"]
        print("Train tiep tu epoch", start_epoch)
    else:
        best_acc = 0
        start_epoch = 0
        with open(result_path, "w") as f:
            f.write("epoch,train_acc,val_acc,val_loss\n")

    # Train and Val
    writer = SummaryWriter(log_dir)
    num_iters = len(train_loader)

    for epoch in range(start_epoch, arg.epochs):
        model.train()
        correct = 0
        total = 0
        progress_bar = tqdm(train_loader, colour="cyan", mininterval=10)
        for iterations, (images, labels) in enumerate(progress_bar):
            optimizer.zero_grad()
            images = images.to(device)
            labels = labels.to(device)
            output = model(images)
            prediction = torch.argmax(output, dim=1)
            loss = criterion(output, labels)
            loss.backward()
            writer.add_scalar(
                "Train/Loss",
                loss.item(),
                global_step=epoch * num_iters + iterations + 1,
            )
            correct += (prediction == labels).sum().item()
            total += len(labels)
            optimizer.step()
            progress_bar.set_description(f"{epoch + 1}/{arg.epochs}")
            progress_bar.set_postfix(loss=loss.item())
        train_acc = correct / total
        writer.add_scalar("Train/Acc", train_acc, global_step=epoch)

        model.eval()
        correct = 0
        total = 0
        y_pred = []
        y_true = []
        val_losses = []
        with torch.no_grad():
            for iterations, (images, labels) in enumerate(val_loader):
                images = images.to(device)
                labels = labels.to(device)
                output = model(images)
                prediction = torch.argmax(output, dim=1)
                loss = criterion(output, labels)
                val_losses.append(loss.item())
                y_pred.extend(prediction.tolist())
                y_true.extend(labels.tolist())
                correct += (prediction == labels).sum().item()
                total += len(labels)

        cur_acc = correct / total
        val_loss = sum(val_losses) / len(val_losses)
        print(f"epoch {epoch} | train_acc {train_acc:.4f} | val_acc {cur_acc:.4f} | val_loss {val_loss:.4f}")
        writer.add_scalar("Val/Loss", val_loss, global_step=epoch)
        writer.add_scalar("Val/Acc", cur_acc, global_step=epoch)
        with open(result_path, "a") as f:
            f.write(f"{epoch},{train_acc},{cur_acc},{val_loss}\n")

        cm = confusion_matrix(
            y_true, y_pred, labels=list(range(len(train_data.classes)))
        )
        plot_confusion_matrix(writer, cm, class_names=train_data.classes, epoch=epoch)

        is_best = cur_acc > best_acc
        if is_best:
            best_acc = cur_acc
        checkpoint = {
            "epoch": epoch + 1,
            "model": model.state_dict(),
            "optimizer": optimizer.state_dict(),
            "best_acc": best_acc,
            "last_acc": cur_acc,
            "classes": train_data.classes,
            "model_name": "convnext_tiny",
        }
        torch.save(checkpoint, last_path)
        if is_best:
            torch.save(checkpoint, best_path)
    writer.close()
    print("Xong | best_acc:", best_acc)


if __name__ == "__main__":
    train()
