# train.py
import os
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader

# 特征提取
def extract_features(data):
    features = []
    for i in range(data.shape[1]):
        channel = data[:, i]
        mean = np.mean(channel)
        var = np.var(channel)
        max_val = np.max(channel)
        min_val = np.min(channel)
        norm = np.linalg.norm(channel)
        features.extend([mean, var, max_val, min_val, norm])
    return np.array(features)

# 构建数据集
def build_dataset(data_dir):
    X, y = [], []
    for prefix, label in [("l", 0), ("r", 1)]:
        for i in range(1, 11):
            file_path = os.path.join(data_dir, f"{prefix}{i}_20.csv")
            if os.path.exists(file_path):
                data = np.loadtxt(file_path, delimiter=",")
                if data.shape == (20, 6):
                    features = extract_features(data)
                    X.append(features)
                    y.append(label)
    return np.array(X), np.array(y)

class MotionDataset(Dataset):
    def __init__(self, data, labels):
        self.data = torch.tensor(data, dtype=torch.float32)
        self.labels = torch.tensor(labels, dtype=torch.long)
    def __len__(self): return len(self.data)
    def __getitem__(self, idx): return self.data[idx], self.labels[idx]

class DNN(nn.Module):
    def __init__(self, input_size=30, hidden_size=32, num_classes=2):
        super(DNN, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu1 = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.relu2 = nn.ReLU()
        self.fc3 = nn.Linear(hidden_size, num_classes)
    def forward(self, x):
        x = self.relu1(self.fc1(x))
        x = self.relu2(self.fc2(x))
        x = self.fc3(x)
        return x

if __name__ == "__main__":
    data_dir = r"D:\File\Anaconda\envs\DL\newdata"
    X, y = build_dataset(data_dir)

    train_X, test_X = X[:16], X[16:]
    train_y, test_y = y[:16], y[16:]

    train_loader = DataLoader(MotionDataset(train_X, train_y), batch_size=4, shuffle=True)
    test_loader = DataLoader(MotionDataset(test_X, test_y), batch_size=4, shuffle=False)

    model = DNN()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    for epoch in range(50):
        for inputs, labels in train_loader:
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            optimizer.zero_grad(); loss.backward(); optimizer.step()
        if (epoch+1) % 10 == 0:
            print(f"Epoch [{epoch+1}/50], Loss: {loss.item():.4f}")

    torch.save(model.state_dict(), "dnn.pth")
    print("模型已保存为 dnn.pth")

    # 简单测试
    model.eval()
    with torch.no_grad():
        correct, total = 0, 0
        for inputs, labels in test_loader:
            outputs = model(inputs)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        print(f"Test Accuracy: {100 * correct / total:.2f}%")
