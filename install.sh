#!/bin/bash

echo "========================================"
echo "医疗健康数据分析系统 - 安装脚本"
echo "========================================"
echo

# 检查Python
echo "[1/3] 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "错误: 未找到Python，请先安装Python 3.8+"
        exit 1
    else
        PYTHON=python
    fi
else
    PYTHON=python3
fi

$PYTHON --version
echo

# 安装依赖
echo "[2/3] 安装依赖包..."
$PYTHON -m pip install --upgrade pip
$PYTHON -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "警告: 依赖安装失败，尝试使用国内镜像..."
    $PYTHON -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
fi

echo

# 创建虚拟环境
echo "[3/3] 创建虚拟环境（可选）..."
read -p "是否创建虚拟环境？(y/n): " create_venv
if [ "$create_venv" = "y" ] || [ "$create_venv" = "Y" ]; then
    echo "创建虚拟环境..."
    $PYTHON -m venv venv
    source venv/bin/activate
    $PYTHON -m pip install -r requirements.txt
    echo "虚拟环境已创建并激活"
fi

echo
echo "========================================"
echo "安装完成！"
echo "========================================"
echo
echo "运行方式:"
echo "  1. 直接运行: python3 main.py"
echo "  2. 使用脚本: python3 run.py"
echo "  3. 仅后端: python3 main.py --mode flask"
echo "  4. 仅前端: python3 main.py --mode streamlit"
echo
echo "演示账号:"
echo "  管理员: admin / admin123"
echo "  用户: zhangsan / 123456"
echo "  医生: doctor1 / 123456"
echo
echo "按任意键退出..."
read -n 1 -s