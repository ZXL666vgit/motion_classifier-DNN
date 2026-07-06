import os
import numpy as np

def extract_features(data):
    """
    输入: data 是二维数组 (20行, 6列)
    输出: 30维特征向量 (6通道 × 5统计特征)
    """
    features = []
    for i in range(data.shape[1]):  # 遍历每个通道
        channel = data[:, i]
        mean = np.mean(channel)
        var = np.var(channel)
        max_val = np.max(channel)
        min_val = np.min(channel)
        norm = np.linalg.norm(channel)
        features.extend([mean, var, max_val, min_val, norm])
    return np.array(features)

# 数据集路径
data_dir = r"D:\File\Anaconda\envs\DL\newdata"

X = []
y = []

# 遍历 l1-l10 (标签=0) 和 r1-r10 (标签=1)
for prefix, label in [("l", 0), ("r", 1)]:
    for i in range(1, 11):
        file_path = os.path.join(data_dir, f"{prefix}{i}_20.csv")
        if os.path.exists(file_path):
            data = np.loadtxt(file_path, delimiter=",")
            if data.shape == (20, 6):
                features = extract_features(data)
                X.append(features)
                y.append(label)
            else:
                print(f"文件 {file_path} 格式错误，shape={data.shape}")
        else:
            print(f"文件不存在: {file_path}")

X = np.array(X)  # (20, 30)
y = np.array(y)  # (20,)

print("训练数据 X:", X.shape)
print("标签 y:", y)
