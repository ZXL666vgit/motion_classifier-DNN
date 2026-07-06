# inference.py
import numpy as np
import torch
import torch.nn as nn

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

def predict(file_path, model_path="dnn.pth"):
    data = np.loadtxt(file_path, delimiter=",")  # (20,6)
    features = extract_features(data)
    features_tensor = torch.tensor(features, dtype=torch.float32).unsqueeze(0)

    model = DNN()
    model.load_state_dict(torch.load(model_path))
    model.eval()

    with torch.no_grad():
        outputs = model(features_tensor)
        _, predicted = torch.max(outputs.data, 1)
        return "向左" if predicted.item() == 0 else "向右"

if __name__ == "__main__":
    file_path = r"D:\File\Anaconda\envs\DL\newdata\test_sample.csv"
    result = predict(file_path)
    print("预测结果:", result)
