"""
训练小型 DNN 模型，导出 .h5 / .onnx / .tflite 供 STM32CubeAI 部署。
数据集: csv_output/ 中的 MPU6050 运动数据 (s=上, x=下, z=左, y=右)

使用方法:
  python train_dnn_cubeai.py

输出:
  - direction_dnn.h5     (Keras 模型, CubeAI 可直接导入)
  - direction_dnn.tflite (TFLite 模型)
  - direction_dnn.onnx   (ONNX 模型, CubeAI 可选)
"""

import os
import numpy as np
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_USE_LEGACY_KERAS'] = '1'

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="tf_keras")

import tensorflow as tf
import tf_keras as keras
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix

# ─── 配置 ─────────────────────────────────────────────
LABEL_MAP = {"s": 0, "x": 1, "z": 2, "y": 3}
LABEL_NAMES = ["上(up)", "下(down)", "左(left)", "右(right)"]
CHANNEL_NAMES = ["AX", "AY", "AZ", "GX", "GY", "GZ"]

# DNN 架构 (极小，适合 STM32F4)
# 先用 24 个神经元提高准确率，仍在 5KB 以内
HIDDEN_SIZE = 24
N_FEATURES = 42   # 7 统计量 × 6 通道
N_CLASSES = 4

# ─── 特征提取 ─────────────────────────────────────────
def extract_features(data):
    """
    对 20×6 的时间序列提取 42 维统计特征。
    MCU 端也需要实现完全相同的逻辑。
    """
    feats = []
    for i in range(data.shape[1]):
        ch = data[:, i]
        mean = float(np.mean(ch))
        var  = float(np.var(ch))
        std  = float(np.std(ch))
        mx   = float(np.max(ch))
        mn   = float(np.min(ch))
        nrm  = float(np.linalg.norm(ch))
        ptp  = mx - mn
        feats.extend([mean, var, std, mx, mn, nrm, ptp])
    return np.array(feats, dtype=np.float32)


def load_data(data_dir="csv_output"):
    """加载所有 CSV 数据"""
    X, y = [], []
    for folder, label in LABEL_MAP.items():
        folder_path = os.path.join(data_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        for fname in os.listdir(folder_path):
            if not fname.endswith(".csv"):
                continue
            file_path = os.path.join(folder_path, fname)
            data = np.loadtxt(file_path, delimiter=",")
            if data.ndim != 2 or data.shape[1] != 6:
                continue
            X.append(extract_features(data))
            y.append(label)
    return np.array(X, dtype=np.float32), np.array(y)


# ─── DNN 模型构建 ─────────────────────────────────────
def build_dnn(input_size=N_FEATURES, hidden_size=HIDDEN_SIZE, num_classes=N_CLASSES):
    """构建一个小型全连接 DNN（不用显式 Input 层，避免 CubeAI 反序列化问题）"""
    model = keras.Sequential([
        keras.layers.Dense(hidden_size, activation="relu", input_shape=(input_size,), name="hidden"),
        keras.layers.Dense(num_classes, activation="softmax", name="output"),
    ])
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


# ─── 主流程 ───────────────────────────────────────────
def main():
    print("=" * 55)
    print("  方向识别 DNN 训练 — 适用于 STM32CubeAI")
    print("=" * 55)

    # 1. 加载数据
    X, y = load_data("csv_output")
    print(f"\n数据: {X.shape[0]} 样本, {X.shape[1]} 特征, {len(np.unique(y))} 类")
    for label in sorted(np.unique(y)):
        cnt = sum(1 for v in y if v == label)
        print(f"  {LABEL_NAMES[label]}: {cnt} 样本")

    # 2. 划分训练/测试 (80/20)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # 3. 标准化 (CubeAI 部署时需要将 scaler 的 mean/scale 写入 MCU)
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    print(f"\n训练集: {X_train_s.shape[0]} 样本")
    print(f"测试集: {X_test_s.shape[0]} 样本")

    # 4. 构建并训练 DNN
    model = build_dnn()
    model.summary()

    print("\n训练中...")
    history = model.fit(
        X_train_s, y_train,
        validation_split=0.1,
        epochs=200,
        batch_size=8,
        verbose=1,
        callbacks=[
            keras.callbacks.EarlyStopping(
                monitor="val_accuracy", patience=20, restore_best_weights=True
            ),
        ],
    )

    # 5. 评估
    train_loss, train_acc = model.evaluate(X_train_s, y_train, verbose=0)
    test_loss,  test_acc  = model.evaluate(X_test_s, y_test, verbose=0)

    print(f"\n训练集准确率: {train_acc:.4f} ({train_acc*100:.2f}%)")
    print(f"测试集准确率: {test_acc:.4f} ({test_acc*100:.2f}%)")

    # 6. 分类报告
    y_pred = np.argmax(model.predict(X_test_s, verbose=0), axis=1)
    print("\n分类报告:")
    print(classification_report(y_test, y_pred, target_names=LABEL_NAMES))
    print("混淆矩阵:")
    print(confusion_matrix(y_test, y_pred))

    # 7. 模型大小统计
    total_params = model.count_params()
    print(f"\n总参数量: {total_params}")
    print(f"模型参数大小 (float32): {total_params * 4} bytes ({total_params * 4 / 1024:.2f} KB)")

    # 8. 保存模型 ─── Keras 2 格式 .h5，CubeAI 可直接导入
    # include_optimizer=False 去掉优化器状态，CubeAI 只需推理权重
    h5_path = "direction_dnn.h5"
    model.save(h5_path, include_optimizer=False)
    print(f"\nKeras 2 模型已保存: {h5_path} ({os.path.getsize(h5_path) / 1024:.1f} KB)")
    print("  → 使用 tf_keras (Keras 2.x) 格式，CubeAI 可直接导入")

    # 9. 同时保存 TFLite (CubeAI 也支持)
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    tflite_model = converter.convert()
    tflite_path = "direction_dnn.tflite"
    with open(tflite_path, "wb") as f:
        f.write(tflite_model)
    print(f"TFLite 模型已保存: {tflite_path} ({len(tflite_model) / 1024:.1f} KB)")
    print("  → CubeAI 或 TensorFlow Lite for MCU 均可使用")

    # 10. 保存 ONNX (需要 tf2onnx 库)
    try:
        import tf2onnx
        onnx_model, _ = tf2onnx.convert.from_keras(model)
        onnx_path = "direction_dnn.onnx"
        with open(onnx_path, "wb") as f:
            f.write(onnx_model.SerializeToString())
        print(f"ONNX 模型已保存: {onnx_path} ({os.path.getsize(onnx_path) / 1024:.1f} KB)")
    except ImportError:
        print("(tf2onnx 未安装，跳过 ONNX 导出)")

    # 11. 保存标准化参数 (部署用)
    np.savez("scaler_params.npz", mean=scaler.mean_, scale=scaler.scale_)
    print(f"标准化参数已保存: scaler_params.npz")

    print("\n" + "=" * 55)
    print("  训练完成! 部署步骤:")
    print("   1. 打开 STM32CubeMX → Pinout & Configuration → Software Packs")
    print("   2. 选择 X-CUBE-AI → Add network → 导入 direction_dnn.h5")
    print("   3. 分析 (Analyze) → 验证通过后生成代码")
    print("   4. 在生成的代码中调用 AI 推理函数")
    print("=" * 55)

    # ─── 展示 MCU 端完整流程 ─────────────────────────
    print("\nMCU 端数据处理流程:")
    print("  1. MPU6050 采集数据 (AX, AY, AZ, GX, GY, GZ) × 20 次")
    print("  2. 计算 7 个统计量 per channel = 42 个特征:")
    print("     mean, var, std, max, min, norm, ptp")
    print("  3. 标准化: X_scaled = (X - mean) / scale")
    print("  4. DNN 推理 → 输出 4 类概率 → argmax = 方向")
    print("  5. 串口输出: 'up' / 'down' / 'left' / 'right'\n")

    # 打印标准化参数 (方便 MCU 编码)
    print("标准化参数 (mean / scale):")
    print("  Feature    mean      scale")
    print("  " + "-" * 32)
    for i in range(N_FEATURES):
        print(f"  feat[{i:2d}]  {scaler.mean_[i]:8.4f}  {scaler.scale_[i]:8.4f}")


if __name__ == "__main__":
    main()
