#!/bin/bash

echo "启动类器官分析服务器..."
echo

# 检查虚拟环境是否存在
if [ ! -d "organoid_app" ]; then
    echo "创建虚拟环境..."
    python3 -m venv organoid_app
fi

# 激活虚拟环境
source organoid_app/bin/activate

# 安装依赖
echo "安装/更新依赖..."
pip install -r requirements.txt

# 启动服务器
echo
echo "🚀 启动后端服务器..."
echo "服务器地址: http://localhost:5000"
echo "按 Ctrl+C 停止服务器"
echo
cd backend
python app.py

