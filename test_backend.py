#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试后端服务器的脚本
"""

import requests
import json
import time

def test_server_status():
    """测试服务器状态"""
    try:
        response = requests.get('http://localhost:5000/status', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ 服务器状态正常")
            print(f"   ImageJ 可用: {data.get('imagej_available', False)}")
            print(f"   ImageJ 路径: {data.get('imagej_path', 'N/A')}")
            return True
        else:
            print(f"❌ 服务器响应错误: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保后端服务已启动")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_root_endpoint():
    """测试根路径"""
    try:
        response = requests.get('http://localhost:5000/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ 根路径响应正常")
            print(f"   消息: {data.get('message', 'N/A')}")
            print(f"   版本: {data.get('version', 'N/A')}")
            return True
        else:
            print(f"❌ 根路径响应错误: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 根路径测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 开始测试后端服务器...")
    print("=" * 50)
    
    # 等待服务器启动
    print("⏳ 等待服务器启动...")
    time.sleep(3)
    
    # 测试服务器状态
    print("\n1. 测试服务器状态...")
    status_ok = test_server_status()
    
    # 测试根路径
    print("\n2. 测试根路径...")
    root_ok = test_root_endpoint()
    
    # 总结
    print("\n" + "=" * 50)
    if status_ok and root_ok:
        print("🎉 所有测试通过！后端服务器运行正常")
        print("\n📝 接下来您可以:")
        print("   1. 在浏览器中打开 frontend/index.html")
        print("   2. 或直接访问 http://localhost:5000")
        print("   3. 上传类器官图像进行分析")
    else:
        print("⚠️  某些测试失败，请检查后端服务器")

if __name__ == "__main__":
    main()

