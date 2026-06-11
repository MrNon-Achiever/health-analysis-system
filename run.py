#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗健康数据分析系统 - 启动脚本
"""

import sys
import os
import subprocess
import time
import signal
import atexit

# 设置环境变量
os.environ['PYTHONPATH'] = os.path.dirname(os.path.abspath(__file__))

# 配置
FLASK_PORT = 5000
STREAMLIT_PORT = 8501

def check_port(port):
    """检查端口是否被占用"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    return result == 0

def kill_process_on_port(port):
    """杀死占用端口的进程"""
    try:
        if sys.platform == 'win32':
            # Windows
            result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if f':{port}' in line and 'LISTENING' in line:
                    pid = line.strip().split()[-1]
                    subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True)
        else:
            # Unix/Linux/Mac
            result = subprocess.run(['lsof', '-ti', f':{port}'], capture_output=True, text=True)
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    if pid:
                        os.kill(int(pid), signal.SIGKILL)
        print(f"已清理端口 {port}")
    except Exception as e:
        print(f"清理端口时出错: {e}")

def install_dependencies():
    """安装依赖"""
    print("正在检查并安装依赖...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("依赖安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"依赖安装失败: {e}")
        return False

def start_flask():
    """启动Flask后端"""
    print(f"正在启动Flask后端 (端口: {FLASK_PORT})...")
    
    # 清理端口
    if check_port(FLASK_PORT):
        print(f"端口 {FLASK_PORT} 已被占用，正在清理...")
        kill_process_on_port(FLASK_PORT)
        time.sleep(1)
    
    # 启动Flask
    flask_cmd = [
        sys.executable, '-c',
        f'''
import sys
sys.path.insert(0, "{os.path.dirname(os.path.abspath(__file__))}")
from main import app, init_db, insert_demo_data
from flask import Flask
import threading

# 初始化数据库
with app.app_context():
    init_db()
    insert_demo_data()

# 启动Flask
app.run(host="0.0.0.0", port={FLASK_PORT}, debug=False)
'''
    ]
    
    flask_process = subprocess.Popen(
        flask_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    
    # 等待Flask启动
    time.sleep(3)
    
    if flask_process.poll() is None:
        print(f"Flask后端已启动，端口: {FLASK_PORT}")
        return flask_process
    else:
        stdout, stderr = flask_process.communicate()
        print(f"Flask启动失败: {stderr}")
        return None

def start_streamlit():
    """启动Streamlit前端"""
    print(f"正在启动Streamlit前端 (端口: {STREAMLIT_PORT})...")
    
    # 清理端口
    if check_port(STREAMLIT_PORT):
        print(f"端口 {STREAMLIT_PORT} 已被占用，正在清理...")
        kill_process_on_port(STREAMLIT_PORT)
        time.sleep(1)
    
    # 启动Streamlit
    streamlit_cmd = [
        sys.executable, '-m', 'streamlit', 'run', 'main.py',
        '--server.port', str(STREAMLIT_PORT),
        '--server.headless', 'true',
        '--server.runOnSave', 'true',
        '--browser.gatherUsageStats', 'false'
    ]
    
    streamlit_process = subprocess.Popen(
        streamlit_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True
    )
    
    # 等待Streamlit启动
    time.sleep(5)
    
    if streamlit_process.poll() is None:
        print(f"Streamlit前端已启动，端口: {STREAMLIT_PORT}")
        return streamlit_process
    else:
        stdout, stderr = streamlit_process.communicate()
        print(f"Streamlit启动失败: {stderr}")
        return None

def cleanup_processes():
    """清理进程"""
    print("正在停止服务...")
    # 这里可以添加清理逻辑
    pass

def main():
    """主函数"""
    print("=" * 50)
    print("医疗健康数据分析系统 - 简化版")
    print("=" * 50)
    
    # 注册清理函数
    atexit.register(cleanup_processes)
    
    # 安装依赖
    if not install_dependencies():
        print("依赖安装失败，请手动安装: pip install -r requirements.txt")
        return
    
    # 启动Flask
    flask_process = start_flask()
    if not flask_process:
        print("Flask启动失败")
        return
    
    # 启动Streamlit
    streamlit_process = start_streamlit()
    if not streamlit_process:
        print("Streamlit启动失败")
        flask_process.terminate()
        return
    
    print("\n" + "=" * 50)
    print("系统启动成功！")
    print("=" * 50)
    print(f"前端界面: http://localhost:{STREAMLIT_PORT}")
    print(f"后端API: http://localhost:{FLASK_PORT}/api/")
    print("\n演示账号:")
    print("管理员: admin / admin123")
    print("用户: zhangsan / 123456")
    print("医生: doctor1 / 123456")
    print("\n按 Ctrl+C 停止服务")
    print("=" * 50)
    
    try:
        # 保持主进程运行
        while True:
            time.sleep(1)
            
            # 检查进程状态
            if flask_process.poll() is not None:
                print("Flask进程已停止")
                break
            
            if streamlit_process.poll() is not None:
                print("Streamlit进程已停止")
                break
                
    except KeyboardInterrupt:
        print("\n正在停止服务...")
    finally:
        # 清理进程
        if flask_process:
            flask_process.terminate()
        if streamlit_process:
            streamlit_process.terminate()
        
        # 等待进程结束
        if flask_process:
            flask_process.wait(timeout=5)
        if streamlit_process:
            streamlit_process.wait(timeout=5)
        
        print("服务已停止")

if __name__ == '__main__':
    main()