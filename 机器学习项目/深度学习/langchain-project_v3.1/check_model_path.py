import os

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 模型文件路径
model_path = os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'lenet-5bt', 'optimized_lenet_best.pkl')

print(f"Project root: {PROJECT_ROOT}")
print(f"Model path: {model_path}")
print(f"Model file exists: {os.path.exists(model_path)}")

# 检查目录结构
print("\nDirectory structure:")
print(f"models dir exists: {os.path.exists(os.path.join(PROJECT_ROOT, 'models'))}")
print(f"pretrained dir exists: {os.path.exists(os.path.join(PROJECT_ROOT, 'models', 'pretrained'))}")
print(f"lenet-5bt dir exists: {os.path.exists(os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'lenet-5bt'))}")

# 列出lenet-5bt目录内容
lenet_dir = os.path.join(PROJECT_ROOT, 'models', 'pretrained', 'lenet-5bt')
if os.path.exists(lenet_dir):
    print(f"Contents of {lenet_dir}: {os.listdir(lenet_dir)}")
else:
    print(f"Directory {lenet_dir} does not exist")