import torch
import torch.nn as nn

# 定义模型结构（必须和训练时一致）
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

# 1. 加载模型
model = DNN()
model.load_state_dict(torch.load("dnn.pth"))  # 训练好的模型参数
model.eval()

# 2. 构造一个虚拟输入（dummy input）
# 输入维度是 (batch_size=1, feature_dim=30)
dummy_input = torch.randn(1, 30)

# 3. 导出为 ONNX 格式
torch.onnx.export(
    model,                      # 模型
    dummy_input,                # 输入样例
    "model.onnx",               # 输出文件名
    input_names=["input"],      # 输入节点名称
    output_names=["output"],    # 输出节点名称
    opset_version=11,           # ONNX 版本
    do_constant_folding=True    # 常量折叠优化
)

print("模型已成功转换为 ONNX 格式，保存为 model.onnx")
