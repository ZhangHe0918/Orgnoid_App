# 🔬 类器官分析系统

一个集成的类器官图像分析系统，支持明场和荧光成像的自动化分析。

## ✨ 功能特点

- 🖼️ **多种成像模式支持**：明场成像和荧光成像
- 🤖 **智能图像处理**：基于ImageJ脚本和Python的双重实现
- 📊 **详细形态分析**：面积、周长、圆度等多种参数
- 🌐 **Web界面**：友好的图形用户界面
- 📱 **跨平台支持**：Windows、macOS、Linux
- ⚡ **批量处理**：支持多个图像文件同时分析

## 🚀 快速开始

### 方法1：使用启动脚本（推荐）

**Windows用户：**
```bash
# 双击运行 start_server.bat
start_server.bat
```

**macOS/Linux用户：**
```bash
# 在终端中运行
./start_server.sh
```

### 方法2：手动启动

1. **创建虚拟环境**
```bash
python -m venv organoid_app
```

2. **激活虚拟环境**

首先解压orgnoid_app.zip到根目录下
```bash
# Windows
organoid_app\Scripts\activate

# macOS/Linux
source organoid_app/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **启动服务器**
```bash
cd backend
python app.py
```

5. **打开Web界面**
   - 在浏览器中打开 `frontend/index.html`
   - 或访问 `http://localhost:5000`

## 📖 使用说明

### Web界面操作

1. **选择分析类型**：明场成像或荧光成像
2. **上传图像**：拖拽或选择图像文件
3. **开始分析**：点击"开始分析"按钮
4. **查看结果**：分析完成后查看详细报告

### 支持的文件格式

- PNG (.png)
- JPEG (.jpg, .jpeg)
- TIFF (.tif, .tiff)
- BMP (.bmp)
- GIF (.gif)

### 分析参数

**明场成像：**
- 最小面积：60,000 像素²
- 最大面积：20,000,000 像素²
- 最小圆度：0.28
- 边缘边距：20%

**荧光成像：**
- 最小面积：1,000 像素²
- 最大面积：10,000,000 像素²
- 最小圆度：0（允许所有形状）
- 区域阈值：33,000 像素²

## 🏗️ 项目结构

```
Orgnoid_App/
├── backend/                 # 后端服务器
│   └── app.py              # Flask应用主文件
├── frontend/               # 前端界面
│   └── index.html          # Web用户界面
├── organoid-profiler_*.py  # 原始ImageJ脚本
├── requirements.txt        # Python依赖
├── start_server.bat       # Windows启动脚本
├── start_server.sh        # Linux/macOS启动脚本
└── README.md              # 项目文档
```

## 🔧 技术栈

**后端：**
- Python 3.9+
- Flask 2.3.3
- OpenCV 4.8.1
- scikit-image 0.21.0
- NumPy 1.24.3

**前端：**
- HTML5
- CSS3
- Vanilla JavaScript

**图像处理：**
- ImageJ/FIJI（可选）
- Python实现备用方案

## 📊 分析输出

系统会生成以下输出文件：

1. **ROI图像**：标注了感兴趣区域的原始图像
2. **掩码图像**：二值化的掩码文件
3. **分析结果**：JSON格式的详细测量数据
4. **CSV报告**：表格格式的统计结果（仅ImageJ模式）

## ⚙️ 配置选项

### ImageJ集成

系统会自动检测以下ImageJ安装路径：
- `C:/ImageJ/ImageJ.exe`
- `C:/Program Files/ImageJ/ImageJ.exe`
- `C:/Fiji.app/ImageJ-win64.exe`
- `/Applications/ImageJ.app/Contents/MacOS/ImageJ`
- `/usr/local/bin/imagej`

如果未找到ImageJ，系统将使用Python实现。

### 自定义配置

在 `backend/app.py` 中可以修改：
- 上传文件大小限制
- 支持的文件格式
- 图像处理参数

## 🐛 故障排除

### 常见问题

1. **服务器无法启动**
   - 检查Python版本（需要3.9+）
   - 确保端口5000未被占用
   - 检查依赖是否正确安装

2. **图像上传失败**
   - 检查文件格式是否支持
   - 确认文件大小小于100MB
   - 检查网络连接

3. **分析结果异常**
   - 确保图像质量良好
   - 检查图像中是否包含类器官
   - 尝试调整分析参数

### 日志查看

服务器日志会显示在终端中，包括：
- 请求处理状态
- 错误信息
- ImageJ可用性检测

## 🤝 贡献

欢迎提交问题报告和功能请求！

## 📄 许可证

MIT License

Copyright (c) 2024 Edgar A. Galan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE

SOFTWARE.
