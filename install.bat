@echo off
echo ========================================
echo 医疗健康数据分析系统 - 安装脚本
echo ========================================
echo.

echo [1/3] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo.
echo [2/3] 安装依赖包...
pip install -r requirements.txt
if errorlevel 1 (
    echo 警告: 依赖安装失败，尝试使用国内镜像...
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo.
echo [3/3] 创建虚拟环境（可选）...
set /p create_venv="是否创建虚拟环境？(y/n): "
if /i "%create_venv%"=="y" (
    echo 创建虚拟环境...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
    echo 虚拟环境已创建并激活
)

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 运行方式:
echo   1. 直接运行: python main.py
echo   2. 使用脚本: python run.py
echo   3. 仅后端: python main.py --mode flask
echo   4. 仅前端: python main.py --mode streamlit
echo.
echo 演示账号:
echo   管理员: admin / admin123
echo   用户: zhangsan / 123456
echo   医生: doctor1 / 123456
echo.
echo 按任意键退出...
pause > nul