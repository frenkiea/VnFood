import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_confusion_matrix(writer, cm, class_names, epoch):
    """Vẽ confusion matrix và đưa vào TensorBoard (tab Images)."""
    figure = plt.figure(figsize=(20, 20))
    plt.imshow(cm, interpolation="nearest", cmap="viridis")
    plt.title("Confusion matrix")
    plt.colorbar()

    tick_marks = np.arange(len(class_names))
    plt.xticks(tick_marks, class_names, rotation=45, ha="right")
    plt.yticks(tick_marks, class_names)

    row_sums = cm.sum(axis=1, keepdims=True)
    row_sums[row_sums == 0] = 1
    cm_percent = np.around(cm.astype("float") / row_sums, decimals=2)

    threshold = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            if cm[i, j] > threshold:
                color = "black"
            else:
                color = "white"
            plt.text(j, i, cm_percent[i, j], ha="center", va="center", color=color, fontsize=8)

    plt.ylabel("True label")
    plt.xlabel("Predicted label")
    plt.tight_layout()

    writer.add_figure("Confusion matrix", figure, epoch)
    plt.close(figure)
