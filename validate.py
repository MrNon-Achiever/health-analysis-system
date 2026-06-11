#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目验证脚本 - 检查项目完整性
"""

import os
import sys

def check_file_exists(filepath, description):
    """检查文件是否存在"""
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        print(f"✓ {description}: {filepath} ({size} bytes)")
        return True
    else:
        print(f"✗ {description}: {filepath} - 文件不存在")
        return False

def check_python_imports():
    """检查Python依赖"""
    print("\n检查Python依赖...")
    
    required_packages = [
        'flask',
        'flask_cors',
        'pandas',
        'numpy',
        'sqlite3',
        'scipy',
        'sklearn',
        'streamlit',
        'plotly',
        'matplotlib',
        'pydantic'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'flask_cors':
                __import__('flask_cors')
            elif package == 'sklearn':
                __import__('sklearn')
            else:
                __import__(package)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - 未安装")
            missing_packages.append(package)
    
    return missing_packages

def main():
    """主函数"""
    print("=" * 50)
    print("项目验证脚本")
    print("=" * 50)
    
    # 检查核心文件
    print("\n检查核心文件...")
    
    core_files = [
        ("main.py", "主程序入口"),
        ("streamlit_app.py", "Streamlit前端"),
        ("run.py", "启动脚本"),
        ("test_system.py", "测试文件"),
        ("requirements.txt", "依赖文件"),
        ("README.md", "项目说明"),
        ("QUICK_START.md", "快速启动指南"),
        ("PROJECT_SUMMARY.md", "项目总结"),
        ("STRUCTURE.md", "目录结构说明"),
        (".env.example", "环境变量示例"),
        (".gitignore", "Git忽略文件"),
        ("Dockerfile", "Docker配置"),
        ("docker-compose.yml", "Docker编排配置"),
        ("nginx.conf", "Nginx配置"),
        ("install.bat", "Windows安装脚本"),
        ("install.sh", "Linux/Mac安装脚本"),
    ]
    
    missing_files = []
    for filepath, description in core_files:
        if not check_file_exists(filepath, description):
            missing_files.append(filepath)
    
    # 检查Python依赖
    missing_packages = check_python_imports()
    
    # 总结
    print("\n" + "=" * 50)
    print("验证结果")
    print("=" * 50)
    
    if not missing_files and not missing_packages:
        print("✓ 项目验证通过！")
        print("\n可以运行以下命令启动系统：")
        print("  python main.py")
        print("\n或者使用启动脚本：")
        print("  python run.py")
        return 0
    else:
        if missing_files:
            print(f"\n✗ 缺失文件: {len(missing_files)}个")
            for f in missing_files:
                print(f"  - {f}")
        
        if missing_packages:
            print(f"\n✗ 缺失依赖: {len(missing_packages)}个")
            for p in missing_packages:
                print(f"  - {p}")
            print("\n请运行以下命令安装依赖：")
            print("  pip install -r requirements.txt")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())