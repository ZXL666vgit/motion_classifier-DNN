import os
import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
import joblib

label_map = {"s": 0, "x": 1, "z": 2, "y": 3}
label_names = {0: "上(up)", 1: "下(down)", 2: "左(left)", 3: "右(right)"}


def extract_features(data):
    """从时间序列数据中提取统计特征"""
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


def load_data(data_dir="csv_output"):
    """加载所有数据，返回特征矩阵 X 和标签 y"""
    X, y = [], []
    for folder, label in label_map.items():
        folder_path = os.path.join(data_dir, folder)
        if not os.path.isdir(folder_path):
            print(f"警告: 文件夹 {folder_path} 不存在")
            continue
        files = os.listdir(folder_path)
        for fname in files:
            fpath = os.path.join(folder_path, fname)
            if not fname.endswith(".csv"):
                continue
            data = np.loadtxt(fpath, delimiter=",")
            if data.ndim != 2 or data.shape[1] != 6:
                print(f"跳过 {fpath}: shape={data.shape}")
                continue
            feats = extract_features(data)
            X.append(feats)
            y.append(label)
    return np.array(X), np.array(y)


def main():
    print("=" * 50)
    print("上下左右方向识别模型训练")
    print("=" * 50)

    # 1. 加载数据
    X, y = load_data("csv_output")
    print(f"\n数据加载完成: {X.shape[0]} 个样本, {X.shape[1]} 个特征")
    for label in sorted(set(y)):
        cnt = sum(1 for v in y if v == label)
        print(f"  {label_names[label]}: {cnt} 个样本")

    # 2. 划分训练集/测试集 (80%/20%)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\n训练集: {len(X_train)} 样本, 测试集: {len(X_test)} 样本")

    # 3. 标准化
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 4. 训练多个模型并对比
    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, random_state=42
        ),
        "SVM (RBF)": SVC(kernel="rbf", C=10, gamma="scale", random_state=42),
        "MLP": MLPClassifier(
            hidden_layer_sizes=(64, 32),
            max_iter=500,
            random_state=42,
            early_stopping=True,
        ),
    }

    best_model = None
    best_score = 0
    best_name = ""

    print("\n" + "-" * 50)
    print("5折交叉验证结果:")
    print("-" * 50)

    for name, clf in models.items():
        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        scores = []
        for train_idx, val_idx in skf.split(X_train_scaled, y_train):
            clf.fit(X_train_scaled[train_idx], np.array(y_train)[train_idx])
            score = clf.score(X_train_scaled[val_idx], np.array(y_train)[val_idx])
            scores.append(score)
        mean_score = np.mean(scores)
        print(f"  {name:20s}: {mean_score:.4f} (+/- {np.std(scores):.4f})")

        if mean_score > best_score:
            best_score = mean_score
            best_model = clf
            best_name = name

    # 5. 用最优模型重新在全部训练集上训练
    print(f"\n使用最优模型: {best_name}")
    best_model.fit(X_train_scaled, y_train)

    # 6. 测试集评估
    y_pred = best_model.predict(X_test_scaled)
    test_acc = accuracy_score(y_test, y_pred)
    print(f"\n测试集准确率: {test_acc:.4f} ({test_acc * 100:.2f}%)")
    print("\n分类报告:")
    print(classification_report(y_test, y_pred, target_names=list(label_names.values())))
    print("混淆矩阵:")
    print(confusion_matrix(y_test, y_pred))

    # 7. 保存模型和标准化器
    model_path = "direction_model.pkl"
    scaler_path = "direction_scaler.pkl"
    joblib.dump(best_model, model_path)
    joblib.dump(scaler, scaler_path)
    print(f"\n模型已保存: {model_path}")
    print(f"标准化器已保存: {scaler_path}")


def predict_new(file_path, model_path="direction_model.pkl", scaler_path="direction_scaler.pkl"):
    """对单个新 CSV 文件进行预测"""
    if not os.path.exists(model_path) or not os.path.exists(scaler_path):
        print("错误: 模型文件未找到，请先运行训练")
        return
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)

    data = np.loadtxt(file_path, delimiter=",")
    if data.ndim == 1:
        data = data.reshape(-1, 6)
    feats = extract_features(data).reshape(1, -1)
    feats_scaled = scaler.transform(feats)

    pred = model.predict(feats_scaled)[0]
    proba = model.predict_proba(feats_scaled)[0] if hasattr(model, "predict_proba") else None

    result = label_names[pred]
    print(f"预测结果: {result}")
    if proba is not None:
        for i, name in label_names.items():
            print(f"  {name}: {proba[i]:.2%}")
    return pred


if __name__ == "__main__":
    main()
