import os
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader

# 1. 特征提取函数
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

# 2. 构建数据集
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

# 3. PyTorch 数据集类
class MotionDataset(Dataset):
    def __init__(self, data, labels):
        self.data = torch.tensor(data, dtype=torch.float32)
        self.labels = torch.tensor(labels, dtype=torch.long)

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        return self.data[idx], self.labels[idx]

# 4. 定义 DNN 模型
class DNN(nn.Module):
    def __init__(self, input_size=30, hidden_size=32, num_classes=2):
        super(DNN, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu1 = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.relu2 = nn.ReLU()
        self.fc3 = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        x = self.relu1(self.fc1(x))  # 第一隐藏层：30 → 32
        x = self.relu2(self.fc2(x))  # 第二隐藏层：32 → 32
        x = self.fc3(x)  # 输出层：32 → 2
        return x

# 5. 训练 + 保存 + 加载 + 推理
if __name__ == "__main__":
    data_dir = r"D:\File\Anaconda\envs\DL\newdata"
    X, y = build_dataset(data_dir)

    # 划分训练集和测试集
    train_X, test_X = X[:16], X[16:]
    train_y, test_y = y[:16], y[16:]

    train_dataset = MotionDataset(train_X, train_y)
    test_dataset = MotionDataset(test_X, test_y)

    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=4, shuffle=False)

    # 初始化模型
    model = DNN()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    # 训练
    num_epochs = 50
    for epoch in range(num_epochs):
        for inputs, labels in train_loader:
            outputs = model(inputs)
            loss = criterion(outputs, labels)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        if (epoch+1) % 10 == 0:
            print(f"Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.4f}")

    # 保存模型参数
    torch.save(model.state_dict(), "dnn.pth")
    print("模型已保存为 dnn.pth")

    # 测试
    model.eval()
    with torch.no_grad():
        correct, total = 0, 0
        for inputs, labels in test_loader:
            outputs = model(inputs)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()

        print(f"Test Accuracy: {100 * correct / total:.2f}%")

    # 推理示例：加载模型并预测新数据
    model2 = DNN()
    model2.load_state_dict(torch.load("dnn.pth"))
    model2.eval()

    # 假设有一个新文件 test_sample.csv
    file_path = os.path.join(data_dir, "test_sample.csv")
    if os.path.exists(file_path):
        new_data = np.loadtxt(file_path, delimiter=",")
        features = extract_features(new_data)
        features_tensor = torch.tensor(features, dtype=torch.float32).unsqueeze(0)

        with torch.no_grad():
            outputs = model2(features_tensor)
            _, predicted = torch.max(outputs.data, 1)
            print("预测结果:", "向左" if predicted.item() == 0 else "向右")
