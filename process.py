import csv
import glob
import os

input_pattern = r"D:\File\Anaconda\envs\DL\DNN\y\*.txt"
output_dir = r"D:\File\Anaconda\envs\DL\DNN\csv_output\y"
os.makedirs(output_dir, exist_ok=True)

for txt_file in glob.glob(input_pattern):
    rows = []

    with open(txt_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    lines = lines[:21]

    for line in lines:
        line = line.strip()
        if not line:
            continue

        parts = line.split()
        data = {}

        try:
            for p in parts:
                key, value = p.split(":")
                data[key] = float(value)

            # 检查是否所有字段都存在
            if not all(k in data for k in ["AX", "AY", "AZ", "GX", "GY", "GZ"]):
                print("跳过格式错误行：", line)
                continue

            rows.append([
                data["AX"], data["AY"], data["AZ"],
                data["GX"], data["GY"], data["GZ"]
            ])

        except Exception as e:
            print("跳过异常行：", line, "错误：", e)
            continue

    base = os.path.basename(txt_file).replace(".txt", ".csv")
    output_file = os.path.join(output_dir, base)

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        '''writer.writerow(["AX", "AY", "AZ", "GX", "GY", "GZ"])'''
        writer.writerows(rows)

    print(f"已处理：{txt_file} → {output_file}")

print("全部文件已转换完成")
