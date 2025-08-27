# 🚀 类器官分析系统部署指南

## 📋 部署前准备

### 系统要求

- **操作系统**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Python**: 3.9 或以上版本
- **内存**: 至少 4GB RAM
- **存储**: 至少 2GB 可用空间
- **网络**: 稳定的网络连接（用于依赖下载）

### 可选依赖

- **ImageJ/FIJI**: 用于高级图像分析（推荐但非必需）

## 🛠️ 快速部署

### 方法1：一键启动（推荐）

**Windows用户：**
```cmd
# 下载项目文件后，双击运行
start_server.bat
```

**macOS/Linux用户：**
```bash
# 在终端中运行
chmod +x start_server.sh
./start_server.sh
```

### 方法2：手动部署

1. **下载源代码**
```bash
git clone <repository-url>
cd Orgnoid_App
```

2. **创建虚拟环境**
```bash
# Windows
python -m venv organoid_app
organoid_app\Scripts\activate

# macOS/Linux
python3 -m venv organoid_app
source organoid_app/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **启动服务**
```bash
cd backend
python app.py
```

## 🌐 Web服务器部署

### 使用 Gunicorn (Linux/macOS)

1. **安装 Gunicorn**
```bash
pip install gunicorn
```

2. **启动服务**
```bash
cd backend
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### 使用 Waitress (Windows)

1. **安装 Waitress**
```bash
pip install waitress
```

2. **启动服务**
```bash
cd backend
waitress-serve --port=5000 app:app
```

### 使用 Docker 部署

1. **创建 Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "backend/app.py"]
```

2. **构建和运行**
```bash
docker build -t organoid-analyzer .
docker run -p 5000:5000 organoid-analyzer
```

## 🔧 配置选项

### 环境变量

在启动前可以设置以下环境变量：

```bash
# 服务器端口（默认: 5000）
export PORT=8080

# 调试模式（默认: True）
export DEBUG=False

# 最大文件上传大小（默认: 100MB）
export MAX_CONTENT_LENGTH=52428800

# ImageJ 路径（可选）
export IMAGEJ_PATH="/path/to/ImageJ"
```

### 配置文件修改

在 `backend/app.py` 中可以修改：

```python
# 服务器配置
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULTS_FOLDER'] = 'results'

# 允许的文件格式
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff', 'bmp', 'gif'}
```

## 📱 移动端部署

### PWA 安装

1. **在移动浏览器中访问**
```
http://your-server:5000/mobile.html
```

2. **添加到主屏幕**
   - iOS Safari: 点击分享按钮 → "添加到主屏幕"
   - Android Chrome: 浏览器菜单 → "添加到主屏幕"

### 本地文件服务器

如果只需要前端功能（不连接后端）：

```bash
# 使用 Python 内置服务器
cd frontend
python -m http.server 8000

# 访问 http://localhost:8000/mobile.html
```

## 🔐 安全配置

### HTTPS 配置

生产环境建议使用 HTTPS：

1. **获取 SSL 证书**
```bash
# 使用 Let's Encrypt
certbot certonly --standalone -d yourdomain.com
```

2. **配置 Nginx**
```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 防火墙配置

```bash
# Ubuntu/Debian
sudo ufw allow 5000
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

## 📊 性能优化

### 服务器配置

1. **增加 worker 进程数**
```bash
gunicorn -w 8 -b 0.0.0.0:5000 app:app
```

2. **启用缓存**
```python
# 在 app.py 中添加
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})
```

3. **文件上传限制**
```python
# 限制上传文件数量和大小
MAX_FILES_PER_REQUEST = 10
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
```

### 系统优化

1. **增加文件描述符限制**
```bash
# 临时设置
ulimit -n 65536

# 永久设置 (在 /etc/security/limits.conf 中添加)
* soft nofile 65536
* hard nofile 65536
```

2. **内存优化**
```bash
# 增加虚拟内存
sudo swapon /swapfile
```

## 🔍 监控和日志

### 日志配置

在 `backend/app.py` 中添加：

```python
import logging
from logging.handlers import RotatingFileHandler

# 配置日志
if not app.debug:
    file_handler = RotatingFileHandler('logs/organoid.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
```

### 健康检查

添加健康检查端点：

```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })
```

## 🚨 故障排除

### 常见问题

1. **端口已被占用**
```bash
# 查找占用端口的进程
netstat -tulpn | grep :5000

# 终止进程
kill -9 <PID>
```

2. **权限问题**
```bash
# 给执行权限
chmod +x start_server.sh

# 修改文件所有者
chown -R $USER:$USER .
```

3. **依赖安装失败**
```bash
# 更新 pip
pip install --upgrade pip

# 清除缓存
pip cache purge

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

4. **ImageJ 未找到**
```bash
# 检查 ImageJ 路径
ls -la /Applications/ImageJ.app/Contents/MacOS/ImageJ

# 或安装 FIJI
wget https://downloads.imagej.net/fiji/latest/fiji-linux64.zip
```

### 性能问题

1. **分析速度慢**
   - 减少图像分辨率
   - 限制并发处理数量
   - 增加服务器内存

2. **内存不足**
   - 限制最大文件大小
   - 及时清理临时文件
   - 增加虚拟内存

## 📞 技术支持

如果遇到部署问题，请：

1. 检查系统日志
2. 确认网络连接
3. 验证依赖版本
4. 查看防火墙设置

## 🔄 更新和维护

### 系统更新

```bash
# 停止服务
Ctrl+C

# 拉取最新代码
git pull origin main

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启服务
./start_server.sh
```

### 数据备份

```bash
# 备份结果文件
tar -czf backup_$(date +%Y%m%d).tar.gz results/

# 备份配置文件
cp backend/app.py backend/app.py.backup
```

### 清理临时文件

```bash
# 清理上传文件（7天前）
find uploads/ -type f -mtime +7 -delete

# 清理结果文件（30天前）
find results/ -type f -mtime +30 -delete
```

