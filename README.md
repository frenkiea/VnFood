# VNFood AI – Phân loại 30 món ăn Việt Nam

Nhận diện món ăn Việt từ ảnh bằng ConvNeXt-Tiny (bộ dữ liệu 30VNFoods), kèm ứng dụng web: server FastAPI chạy mô hình, giao diện Streamlit cho người dùng tải ảnh hoặc chụp trực tiếp.

## Kết quả

| Mô hình | Val Acc |
| --- | --- |
| **ConvNeXt-Tiny + data augmentation** | **86,6%** |
| Bài báo gốc của 30VNFoods | 77,5% |

- Dữ liệu: 17.581 ảnh train, 2.515 ảnh validate, 30 món.
- ConvNeXt-Tiny pre-train trên ImageNet, fine-tune toàn bộ, thay lớp cuối thành 30 lớp.
- Augmentation cho tập train: RandomResizedCrop, RandomHorizontalFlip, ColorJitter, TrivialAugmentWide, RandomErasing.
- SGD (lr 0.001, momentum 0.9), batch 32, 12 epoch trên GPU T4 (Kaggle).

## Cấu trúc

```
├── dataset.py        FoodDataset: đọc ảnh thẳng từ thư mục Train / Validate
├── model.py          ConvNeXt-Tiny với lớp cuối 30 lớp
├── train.py          Train, TensorBoard, confusion matrix, checkpoint, resume
├── utils.py          Vẽ confusion matrix vào TensorBoard
└── app/
    ├── inference.py  Load mô hình, trả về top 3 món
    ├── server.py     FastAPI: GET /health, POST /predict
    └── ui.py         Giao diện Streamlit
```

## Cài đặt

```bash
pip install -r requirements.txt
```

## Train

Đặt dữ liệu theo cấu trúc `data/Images/Train/<tên món>/` và `data/Images/Validate/<tên món>/`, rồi chạy:

```bash
python train.py -p ./data/Images -e 12
```

Kết quả: `checkpoints/convnext_tiny_aug_best.pt`, `checkpoints/convnext_tiny_aug_last.pt`, log TensorBoard trong `runs/`, và bảng từng epoch trong `convnext_tiny_aug_results.csv`.

- Train tiếp từ checkpoint: `python train.py -r -e 16 -l 0.0001` (`-e` là tổng số epoch).
- Xem log: `tensorboard --logdir runs`

## Chạy ứng dụng

File trọng số không có trong repo vì vượt giới hạn dung lượng của GitHub. Chép `checkpoints/convnext_tiny_aug_best.pt` vào thư mục `app/`, rồi chạy 2 terminal trong `app`:

```bash
# Terminal 1: server mô hình ở cổng 8000
python -m uvicorn server:app --port 8000

# Terminal 2: giao diện ở cổng 8501
streamlit run ui.py
```

Dự đoán một ảnh từ dòng lệnh: `python inference.py <đường dẫn ảnh>`

## Dữ liệu

30VNFoods, tác giả Quan Dang, giấy phép MIT.
