import os
import sys
import numpy as np
import joblib

label_names = {0: "上(up)", 1: "下(down)", 2: "左(left)", 3: "右(right)"}


def extract_features(data):
    features = []
    for i in range(data.shape[1]):
        channel = data[:, i]
        mean = np.mean(channel)
        var = np.var(channel)
        std = np.std(channel)
        max_val = np.max(channel)
        min_val = np.min(channel)
        norm = np.linalg.norm(channel)
        peak_to_peak = max_val - min_val
        features.extend([mean, var, std, max_val, min_val, norm, peak_to_peak])
    return np.array(features)


def predict(file_path, model_path="direction_model.pkl", scaler_path="direction_scaler.pkl"):
    if not os.path.exists(model_path):
        print(f"错误: 模型文件 '{model_path}' 未找到，请先运行 train_direction.py")
        return
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)

    data = np.loadtxt(file_path, delimiter=",")
    if data.ndim == 1:
        data = data.reshape(-1, 6)

    feats = extract_features(data).reshape(1, -1)
    feats_scaled = scaler.transform(feats)

    pred = model.predict(feats_scaled)[0]
    result = label_names[pred]

    print(f"文件: {file_path}")
    print(f"预测结果: {result}")

    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(feats_scaled)[0]
        print("置信度:")
        for i, name in label_names.items():
            bar = "█" * int(proba[i] * 20)
            print(f"  {name}: {proba[i]:.2%} {bar}")

    return pred


if __name__ == "__main__":
    if len(sys.argv) > 1:
        predict(sys.argv[1])
    else:
        # 演示: 从每个类别随机选一个文件预测
        print("=" * 50)
        print("演示: 对各类别数据进行预测")
        print("=" * 50)
        for folder, label in [("s", 0), ("x", 1), ("z", 2), ("y", 3)]:
            files = os.listdir(f"csv_output/{folder}")
            fname = np.random.choice(files)
            fpath = f"csv_output/{folder}/{fname}"
            print()
            predict(fpath)
