import os
from PIL import Image
from torch.utils.data import Dataset

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")


class FoodDataset(Dataset):
    def __init__(self, path, isTrain, classes=None, transform=None):
        super().__init__()

        self.img_path = []
        self.label = []
        self.index_to_class = {}
        self.transform = transform

        split = "Train" if isTrain else "Validate"
        new_path = os.path.join(path, split)

        if classes is None:
            classes = sorted(os.listdir(new_path))
        self.classes = classes

        for i, folder in enumerate(self.classes):
            self.index_to_class[i] = folder
            folder_path = os.path.join(new_path, folder)

            if not os.path.isdir(folder_path):
                continue
            for img in os.listdir(folder_path):
                extension = os.path.splitext(img)[1].lower()
                if extension not in VALID_EXTENSIONS:
                    continue
                img_path = os.path.join(folder_path, img)
                self.label.append(i)
                self.img_path.append(img_path)

    def __len__(self):
        return len(self.label)

    def __getitem__(self, index):
        img_path = self.img_path[index]
        label = self.label[index]
        img = Image.open(img_path)
        img.draft("RGB", (320, 320))
        img = img.convert("RGB")

        if self.transform:
            img = self.transform(img)

        return img, label


if __name__ == "__main__":
    data = FoodDataset(path="./data/Images", isTrain=True)
    print(len(data), data.index_to_class)
