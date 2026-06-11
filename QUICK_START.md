# 快速启动指南

## 方法一：直接运行（推荐）

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 启动系统
```bash
python main.py
```

### 3. 访问系统
- **前端界面**: http://localhost:8501
- **后端API**: http://localhost:5000/api/

## 方法二：使用启动脚本

### Windows
```bash
run.bat
```

### Linux/Mac
```bash
python run.py
```

## 方法三：分别启动

### 仅启动后端
```bash
python main.py --mode flask
```

### 仅启动前端
```bash
python main.py --mode streamlit
```

## 方法四：Docker部署

### 构建并启动
```bash
docker-compose up -d
```

### 访问系统
- **前端**: http://localhost:8501
- **API**: http://localhost:5000/api/
- **Nginx**: http://localhost:80

## 演示账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 普通用户 | zhangsan | 123456 |
| 医生 | doctor1 | 123456 |

## 常见问题

### 1. 端口被占用
```bash
# 查看端口占用
lsof -i:5000
lsof -i:8501

# 杀死进程
kill -9 <PID>
```

### 2. 依赖安装失败
```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 数据库问题
```bash
# 删除数据库文件重新初始化
rm health_data.db
python main.py
```

### 4. Streamlit无法访问
- 检查防火墙设置
- 确保端口8501未被占用
- 尝试使用`0.0.0.0`绑定

## 功能测试

### 运行测试
```bash
python -m pytest test_system.py -v
```

### 测试API
```bash
# 测试登录
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# 测试获取数据
curl http://localhost:5000/api/analytics/statistics
```

## 下一步

1. 阅读 [README.md](README.md) 了解详细功能
2. 查看 [API文档](README.md#api接口说明) 了解接口
3. 运行 [测试](test_system.py) 验证功能
4. 开始开发新功能

## 获取帮助

- 查看日志: `tail -f logs/app.log`
- 检查状态: `curl http://localhost:5000/api/analytics/statistics`
- 重启服务: `python main.py`