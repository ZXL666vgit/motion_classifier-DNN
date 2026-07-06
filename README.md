# motion_classifier-DNN

基于 MPU6050 六轴传感器数据的运动方向识别系统，使用 DNN/机器学习进行 4 方向（上/下/左/右）分类，支持导出模型到 STM32CubeAI 嵌入式平台部署。

## 项目结构

```
├── process.py              # 数据格式转换：key:value 格式 txt → CSV
├── Processing.py           # 原始数据加载与特征提取（30 维）
├── Pro2.py                 # 批量数据处理：前 20 行截取 + 统计特征
├── train.py                # PyTorch DNN 训练（左右二分类）
├── DNN.py                  # PyTorch DNN 训练完整版（含推理演示）
├── inference.py            # PyTorch 模型推理脚本
├── exonnx.py               # PyTorch .pth → ONNX 格式转换
├── train_direction.py      # sklearn 多模型训练（RF/SVM/MLP，四分类）
├── predict_direction.py    # sklearn 模型预测脚本
├── train_dnn_cubeai.py     # TensorFlow DNN 训练 + 导出 h5/tflite/onnx（STM32CubeAI 部署）
├── s/ x/ z/ y/             # 原始传感器数据（上/下/左/右）
├── csv_output/             # 处理后的 CSV 训练数据
├── 上下左右60组/            # 另一组 60 样本数据集
├── direction_dnn.h5        # Keras 模型（CubeAI 可导入）
├── direction_dnn.tflite    # TFLite 模型
├── model.onnx              # ONNX 模型（PyTorch 导出）
├── dnn.pth                 # PyTorch 模型权重
├── scaler_params.npz       # 标准化参数（MCU 部署用）
└── .gitignore
```

## 数据格式

MPU6050 传感器采集 6 通道数据：**AX, AY, AZ**（加速度计）+ **GX, GY, GZ**（陀螺仪）。

每次采集 20 个时间步（20 行 × 6 列），从时间序列中提取统计特征（均值、方差、标准差、最大值、最小值、范数、峰峰值）作为模型输入。

### 数据目录说明

| 目录 | 标签 | 含义 |
|------|------|------|
| `s/` | 0 | 上 (up) |
| `x/` | 1 | 下 (down) |
| `z/` | 2 | 左 (left) |
| `y/` | 3 | 右 (right) |

## 环境依赖

```bash
pip install numpy scikit-learn joblib torch tensorflow tf-keras tf2onnx onnx
```

## 使用方法

### 1. 数据预处理

将原始 `key:value` 格式的 txt 文件转换为纯数值 CSV：

```bash
python process.py
```

### 2. 模型训练

**sklearn 方案（RF/SVM/MLP 对比）：**

```bash
python train_direction.py
```

输出：`direction_model.pkl` + `direction_scaler.pkl`

**TensorFlow/Keras 方案（STM32CubeAI 部署推荐）：**

```bash
python train_dnn_cubeai.py
```

输出：`direction_dnn.h5` + `direction_dnn.tflite` + `direction_dnn.onnx` + `scaler_params.npz`

**PyTorch 方案（左右二分类）：**

```bash
python train.py        # 或 python DNN.py
```

输出：`dnn.pth`

### 3. 推理预测

```bash
# sklearn 模型预测
python predict_direction.py <csv_file>

# PyTorch 模型预测
python inference.py
```

### 4. 模型导出

```bash
# PyTorch → ONNX
python exonnx.py
```

## STM32CubeAI 部署流程

1. 运行 `train_dnn_cubeai.py` 生成 `direction_dnn.h5`
2. 打开 STM32CubeMX → Pinout & Configuration → Software Packs
3. 选择 X-CUBE-AI → Add network → 导入 `direction_dnn.h5`
4. 分析 (Analyze) → 验证通过后生成代码
5. MCU 端流程：
   - MPU6050 采集 20 次数据
   - 计算 7 个统计量/通道 = 42 维特征
   - 标准化：`X_scaled = (X - mean) / scale`（参数来自 `scaler_params.npz`）
   - DNN 推理 → argmax → 输出方向

## 模型对比

| 方案 | 框架 | 分类数 | 输入特征 | 部署目标 |
|------|------|--------|----------|----------|
| `train.py` | PyTorch | 2 (左右) | 30 维 | PC |
| `train_direction.py` | sklearn | 4 (上下左右) | 42 维 | PC |
| `train_dnn_cubeai.py` | TensorFlow | 4 (上下左右) | 42 维 | STM32 嵌入式 |
