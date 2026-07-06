import os
import numpy as np

def load_first_20_lines(filename):
    """
    输入: 文件路径
    输出: 前20行数据的二维数组 (每行6个数)
    """
    data = []
    with open(filename, 'r') as f:
        for i, line in enumerate(f):
            if i >= 20:  # 只取前20行
                break
            values = line.strip().split(',')
            if len(values) == 6:
                try:
                    row = [float(v) for v in values]
                    data.append(row)
                except ValueError:
                    print("无法转换为数字:", line)
    return np.array(data)

def save_to_newdata(data, filename, mode="csv"):
    """
    保存二维数组到 newdata 文件夹
    mode="csv" → 无中括号 (推荐用于训练)
    mode="list" → 有中括号 (方便人工检查)
    """
    os.makedirs("newdata", exist_ok=True)
    save_path = os.path.join("newdata", filename)

    with open(save_path, 'w') as f:
        for row in data:
            if mode == "csv":
                f.write(",".join(map(str, row)) + "\n")
            elif mode == "list":
                f.write(str(row.tolist()) + "\n")
            else:
                raise ValueError("mode 必须是 'csv' 或 'list'")
    print(f"已保存到: {save_path} (模式: {mode})")

# 数据集路径
data_dir = r"D:\File\Anaconda\envs\DL\data"

# 遍历 l1-l10 和 r1-r10
for prefix, label in [("l", 0), ("r", 1)]:
    for i in range(1, 11):
        file_path = os.path.join(data_dir, f"{prefix}{i}.txt")
        if os.path.exists(file_path):
            data_array = load_first_20_lines(file_path)
            if data_array.shape[0] == 20 and data_array.shape[1] == 6:
                # 保存为 CSV 格式
                save_to_newdata(data_array, f"{prefix}{i}_20.csv", mode="csv")
                # 保存为 列表格式
                save_to_newdata(data_array, f"{prefix}{i}_20_list.txt", mode="list")
            else:
                print(f"文件 {file_path} 数据不足或格式错误")
        else:
            print(f"文件不存在: {file_path}")
