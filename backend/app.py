#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
类器官分析应用后端服务器
支持图像上传和ImageJ脚本处理
"""

import os
import uuid
import subprocess
import json
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from PIL import Image
import tempfile
import shutil
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# 配置
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff', 'bmp', 'gif'}
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 创建必要的文件夹
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

class ImageJProcessor:
    """ImageJ脚本处理器类"""
    
    def __init__(self):
        self.imagej_path = self._find_imagej()
        
    def _find_imagej(self):
        """查找ImageJ安装路径"""
        # 常见的ImageJ安装路径
        possible_paths = [
            "C:/ImageJ/ImageJ.exe",
            "C:/Program Files/ImageJ/ImageJ.exe",
            "C:/Fiji.app/ImageJ-win64.exe",
            "/Applications/ImageJ.app/Contents/MacOS/ImageJ",
            "/usr/local/bin/imagej",
            "imagej"  # 如果在PATH中
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # 如果没找到，返回None，会使用备用的纯Python实现
        logger.warning("ImageJ not found, will use Python implementation")
        return None
    
    def process_brightfield(self, input_folder, output_folder):
        """处理明场图像"""
        try:
            if self.imagej_path:
                return self._run_imagej_script('brightfield', input_folder, output_folder)
            else:
                return self._python_brightfield_analysis(input_folder, output_folder)
        except Exception as e:
            logger.error(f"Error processing brightfield images: {e}")
            raise
    
    def process_fluorescence(self, input_folder, output_folder):
        """处理荧光图像"""
        try:
            if self.imagej_path:
                return self._run_imagej_script('fluorescence', input_folder, output_folder)
            else:
                return self._python_fluorescence_analysis(input_folder, output_folder)
        except Exception as e:
            logger.error(f"Error processing fluorescence images: {e}")
            raise
    
    def _run_imagej_script(self, script_type, input_folder, output_folder):
        """运行ImageJ脚本"""
        script_file = f"../organoid-profiler_{script_type}_removed_commented_code.py" if script_type == 'brightfield' else f"../organoid-profiler_{script_type}_no_commented_code.py"
        
        # 创建临时脚本文件，修改输入输出路径
        temp_script = self._create_temp_script(script_file, input_folder, output_folder)
        
        try:
            # 运行ImageJ
            cmd = [self.imagej_path, "--headless", "--console", "-macro", temp_script]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                return self._collect_results(output_folder)
            else:
                raise Exception(f"ImageJ script failed: {result.stderr}")
                
        finally:
            # 清理临时文件
            if os.path.exists(temp_script):
                os.remove(temp_script)
    
    def _create_temp_script(self, original_script, input_folder, output_folder):
        """创建临时脚本文件，替换输入输出路径"""
        with open(original_script, 'r', encoding='utf-8') as f:
            script_content = f.read()
        
        # 替换GUI选择器为直接路径
        script_content = script_content.replace(
            'dc = DirectoryChooser("Choose an input directory")\ninputDirectory = dc.getDirectory()',
            f'inputDirectory = "{input_folder}"'
        )
        script_content = script_content.replace(
            'dc = DirectoryChooser("Choose an output directory")\noutputDirectory = dc.getDirectory()',
            f'outputDirectory = "{output_folder}"'
        )
        
        # 创建临时文件
        temp_script = tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8')
        temp_script.write(script_content)
        temp_script.close()
        
        return temp_script.name
    
    def _python_brightfield_analysis(self, input_folder, output_folder):
        """纯Python实现的明场分析（简化版本）"""
        logger.info("Using Python implementation for brightfield analysis")
        
        results = []
        roi_folder = os.path.join(output_folder, "ROI")
        masks_folder = os.path.join(output_folder, "masks")
        os.makedirs(roi_folder, exist_ok=True)
        os.makedirs(masks_folder, exist_ok=True)
        
        for filename in os.listdir(input_folder):
            if allowed_file(filename):
                try:
                    result = self._analyze_single_brightfield_image(
                        os.path.join(input_folder, filename),
                        filename,
                        roi_folder,
                        masks_folder
                    )
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error analyzing {filename}: {e}")
                    continue
        
        # 保存结果
        results_file = os.path.join(output_folder, "analysis_results.json")
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        return results
    
    def _analyze_single_brightfield_image(self, image_path, filename, roi_folder, masks_folder):
        """分析单个明场图像"""
        # 读取图像
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(f"Cannot read image: {image_path}")
        
        # 图像预处理
        # 应用高斯模糊
        blurred = cv2.GaussianBlur(image, (5, 5), 0)
        
        # 自适应阈值
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2
        )
        
        # 形态学操作
        kernel = np.ones((3, 3), np.uint8)
        opened = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # 填充孔洞
        closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=3)
        
        # 查找轮廓
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 过滤轮廓（面积和圆度）
        min_area = 60000
        max_area = 20000000
        min_circularity = 0.28
        
        valid_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if min_area <= area <= max_area:
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * np.pi * area / (perimeter * perimeter)
                    if circularity >= min_circularity:
                        valid_contours.append(contour)
        
        # 选择最大的轮廓
        if not valid_contours:
            return {
                'filename': filename,
                'status': 'no_organoid_detected',
                'area': 0,
                'perimeter': 0,
                'circularity': 0
            }
        
        main_contour = max(valid_contours, key=cv2.contourArea)
        
        # 计算特征
        area = cv2.contourArea(main_contour)
        perimeter = cv2.arcLength(main_contour, True)
        circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
        
        # 保存掩码
        mask = np.zeros_like(image)
        cv2.drawContours(mask, [main_contour], -1, 255, -1)
        mask_filename = os.path.splitext(filename)[0] + "_mask.png"
        cv2.imwrite(os.path.join(masks_folder, mask_filename), mask)
        
        # 保存ROI图像
        roi_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        cv2.drawContours(roi_image, [main_contour], -1, (255, 0, 255), 3)
        roi_filename = os.path.splitext(filename)[0] + "_roi.png"
        cv2.imwrite(os.path.join(roi_folder, roi_filename), roi_image)
        
        return {
            'filename': filename,
            'status': 'success',
            'area': float(area),
            'perimeter': float(perimeter),
            'circularity': float(circularity),
            'mask_file': mask_filename,
            'roi_file': roi_filename
        }
    
    def _python_fluorescence_analysis(self, input_folder, output_folder):
        """纯Python实现的荧光分析（简化版本）"""
        logger.info("Using Python implementation for fluorescence analysis")
        # 实现类似的荧光分析逻辑
        # 这里暂时返回基本结果
        return self._python_brightfield_analysis(input_folder, output_folder)
    
    def _collect_results(self, output_folder):
        """收集ImageJ脚本的结果"""
        results = []
        
        # 查找CSV结果文件
        for filename in os.listdir(output_folder):
            if filename.endswith('_raw.csv'):
                csv_path = os.path.join(output_folder, filename)
                # 这里可以解析CSV文件并转换为JSON格式
                results.append({
                    'csv_file': filename,
                    'path': csv_path
                })
        
        return results

# 创建ImageJ处理器实例
imagej_processor = ImageJProcessor()

@app.route('/')
def index():
    """主页"""
    return jsonify({
        'message': '类器官分析服务器',
        'version': '1.0.0',
        'imagej_available': imagej_processor.imagej_path is not None
    })

@app.route('/upload', methods=['POST'])
def upload_files():
    """上传图像文件"""
    if 'files' not in request.files:
        return jsonify({'error': '没有文件被上传'}), 400
    
    files = request.files.getlist('files')
    analysis_type = request.form.get('analysis_type', 'brightfield')
    
    if not files or all(file.filename == '' for file in files):
        return jsonify({'error': '没有选择文件'}), 400
    
    # 创建唯一的处理ID
    process_id = str(uuid.uuid4())
    upload_folder = os.path.join(app.config['UPLOAD_FOLDER'], process_id)
    results_folder = os.path.join(app.config['RESULTS_FOLDER'], process_id)
    
    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(results_folder, exist_ok=True)
    
    uploaded_files = []
    
    try:
        # 保存上传的文件
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_path = os.path.join(upload_folder, filename)
                file.save(file_path)
                uploaded_files.append(filename)
        
        if not uploaded_files:
            return jsonify({'error': '没有有效的图像文件'}), 400
        
        # 处理图像
        if analysis_type == 'fluorescence':
            results = imagej_processor.process_fluorescence(upload_folder, results_folder)
        else:
            results = imagej_processor.process_brightfield(upload_folder, results_folder)
        
        return jsonify({
            'process_id': process_id,
            'uploaded_files': uploaded_files,
            'analysis_type': analysis_type,
            'results': results,
            'status': 'completed'
        })
    
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        return jsonify({
            'error': f'处理失败: {str(e)}',
            'process_id': process_id
        }), 500

@app.route('/results/<process_id>')
def get_results(process_id):
    """获取处理结果"""
    results_folder = os.path.join(app.config['RESULTS_FOLDER'], process_id)
    
    if not os.path.exists(results_folder):
        return jsonify({'error': '结果不存在'}), 404
    
    # 列出结果文件
    files = []
    for root, dirs, filenames in os.walk(results_folder):
        for filename in filenames:
            rel_path = os.path.relpath(os.path.join(root, filename), results_folder)
            files.append(rel_path)
    
    return jsonify({
        'process_id': process_id,
        'files': files
    })

@app.route('/download/<process_id>/<path:filename>')
def download_file(process_id, filename):
    """下载结果文件"""
    file_path = os.path.join(app.config['RESULTS_FOLDER'], process_id, filename)
    
    if not os.path.exists(file_path):
        return jsonify({'error': '文件不存在'}), 404
    
    return send_file(file_path)

@app.route('/status')
def status():
    """服务器状态"""
    return jsonify({
        'status': 'running',
        'imagej_available': imagej_processor.imagej_path is not None,
        'imagej_path': imagej_processor.imagej_path
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

