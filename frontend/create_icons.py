#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建PWA应用图标
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, filename):
    """创建指定尺寸的图标"""
    # 创建图像
    img = Image.new('RGB', (size, size), color='#667eea')
    draw = ImageDraw.Draw(img)
    
    # 绘制白色圆圈背景
    margin = size // 8
    draw.ellipse([margin, margin, size-margin, size-margin], fill='white')
    
    # 绘制显微镜emoji（使用Unicode字符）
    try:
        # 尝试使用系统字体
        font_size = size // 3
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        # 如果没有找到字体，使用默认字体
        font = ImageFont.load_default()
    
    # 绘制文本
    text = "🔬"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    
    try:
        draw.text((x, y), text, fill='#667eea', font=font)
    except:
        # 如果emoji不支持，绘制简单的圆形
        circle_size = size // 4
        circle_margin = (size - circle_size) // 2
        draw.ellipse([circle_margin, circle_margin, 
                     circle_margin + circle_size, circle_margin + circle_size], 
                    fill='#667eea')
    
    # 保存图像
    img.save(filename, 'PNG')
    print(f"Created {filename} ({size}x{size})")

def main():
    """主函数"""
    print("创建PWA应用图标...")
    
    # 创建不同尺寸的图标
    create_icon(192, 'frontend/icon-192.png')
    create_icon(512, 'frontend/icon-512.png')
    
    print("图标创建完成！")

if __name__ == "__main__":
    main()

