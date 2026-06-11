# 医疗健康数据分析系统 - 简化版

## 项目简介

这是一个医疗健康数据分析系统的简化版本，保留了原始项目的核心功能，包括：
- 用户管理（用户注册、登录、医生管理）
- 健康数据管理（数据录入、查询、分析）
- 健康报告生成（风险评估、健康建议）
- 随访计划管理
- 公告和论坛功能
- AI健康助手
- 数据可视化与分析

## 技术架构

- **后端**: Flask (Python)
- **前端**: Streamlit (Python)
- **数据库**: SQLite (轻量级，无需额外安装)
- **数据分析**: Pandas, NumPy, SciPy, Scikit-learn
- **数据可视化**: Plotly, Matplotlib

## 项目结构

```
simplified_project/
├── main.py                    # 主程序入口（Flask后端 + Streamlit前端）
├── README.md                  # 项目说明
├── requirements.txt           # Python依赖
├── health_data.db            # SQLite数据库文件（自动生成）
└── logs/                     # 日志目录（自动生成）
```

## 核心功能

### 1. 用户管理
- 用户注册与登录
- 医生注册与登录
- 角色权限管理（管理员、医生、普通用户）
- 用户信息管理

### 2. 健康数据管理
- 健康数据录入（血压、血糖、心率、BMI等）
- 历史数据查询
- 数据导出（CSV、JSON格式）
- 数据批量管理

### 3. 健康报告
- 自动生成健康报告
- 风险等级评估（正常、低风险、中风险、高风险）
- 个性化健康建议
- 报告查询与下载

### 4. 随访计划
- 创建随访计划
- 计划频次设置（每日、每周、每月）
- 随访模式选择（电话、门诊、视频）
- 计划状态跟踪

### 5. 数据分析与可视化
- 健康趋势分析
- 指标对比分析
- 风险分布统计
- 图表展示

### 6. AI健康助手
- 健康问题咨询
- 生活方式建议
- 常见疾病指导

### 7. 社区功能
- 公告发布与查看
- 论坛帖子发布
- 帖子回复与讨论

## 安装与运行

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 运行项目

```bash
python main.py
```

程序会自动：
1. 初始化SQLite数据库
2. 插入演示数据
3. 启动Flask后端（端口5000）
4. 启动Streamlit前端（端口8501）

### 3. 访问应用

- **前端界面**: http://localhost:8501
- **API接口**: http://localhost:5000/api/

## 演示账号

### 管理员
- 用户名: `admin`
- 密码: `admin123`

### 普通用户
- 用户名: `zhangsan` / `lisi` / `wangwu` / `zhaoliu`
- 密码: `123456`

### 医生
- 用户名: `doctor1` / `doctor2` / `doctor3`
- 密码: `123456`

## API接口说明

### 认证接口
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出
- `GET /api/auth/user` - 获取用户信息
- `POST /api/doctor/login` - 医生登录

### 健康数据接口
- `POST /api/health-data` - 创建健康数据
- `GET /api/health-data` - 获取健康数据列表
- `GET /api/health-data/:id` - 获取单条数据
- `PUT /api/health-data/:id` - 更新数据
- `DELETE /api/health-data/:id` - 删除数据

### 健康报告接口
- `POST /api/health-reports` - 创建报告
- `GET /api/health-reports` - 获取报告列表

### 随访计划接口
- `POST /api/follow-up-plans` - 创建计划
- `GET /api/follow-up-plans` - 获取计划列表

### 公告接口
- `POST /api/news` - 创建公告（管理员）
- `GET /api/news` - 获取公告列表
- `GET /api/news/:id` - 获取公告详情

### 论坛接口
- `POST /api/forum/posts` - 创建帖子
- `GET /api/forum/posts` - 获取帖子列表
- `GET /api/forum/posts/:id` - 获取帖子详情

### AI客服接口
- `POST /api/chat/send` - 发送消息

### 数据分析接口
- `GET /api/analytics/health-trends` - 健康趋势
- `GET /api/analytics/statistics` - 统计数据
- `GET /api/visualization/health-overview` - 健康概览
- `GET /api/export/health-data` - 数据导出

## 配置说明

### 数据库配置
系统使用SQLite数据库，数据库文件为`health_data.db`，首次运行时会自动创建。

### 端口配置
- Flask后端默认端口: 5000
- Streamlit前端默认端口: 8501

如需修改端口，请在`main.py`中修改相应配置。

### 日志配置
日志级别可在`main.py`中调整：
```python
logging.basicConfig(level=logging.INFO)  # 可改为DEBUG、WARNING等
```

## 开发说明

### 添加新功能
1. 在`main.py`中添加Flask路由
2. 在Streamlit前端添加相应界面
3. 更新数据库模型（如需要）
4. 添加API文档

### 数据库操作
```python
# 获取数据库连接
db = get_db()

# 执行查询
rows = db.execute('SELECT * FROM health_data WHERE user_id = ?', (user_id,)).fetchall()

# 执行插入
db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
db.commit()
```

### 数据分析
```python
# 使用Pandas进行数据分析
import pandas as pd

df = pd.DataFrame([dict(row) for row in rows])
statistics = df.describe()
```

## 部署说明

### 生产环境部署
1. 安装生产环境依赖
```bash
pip install gunicorn
```

2. 使用Gunicorn启动Flask
```bash
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

3. 使用Nginx反向代理
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /api {
        proxy_pass http://127.0.0.1:5000;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8501;
    }
}
```

### Docker部署
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000 8501

CMD ["python", "main.py"]
```

## 常见问题

### 1. 数据库初始化失败
- 检查SQLite是否安装
- 确保有文件写入权限
- 检查磁盘空间

### 2. 端口被占用
```bash
# 查看端口占用
lsof -i:5000
lsof -i:8501

# 杀死占用进程
kill -9 <PID>
```

### 3. 依赖安装失败
```bash
# 升级pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. Streamlit无法访问
- 检查防火墙设置
- 确保端口8501未被占用
- 尝试使用`0.0.0.0`绑定

## 版本历史

### v1.0.0 (2024-01-20)
- 初始版本
- 核心功能实现
- 演示数据集成

## 许可证

本项目仅供学习和研究使用，请遵守相关法律法规。

## 致谢

感谢原始项目作者的贡献，本项目在此基础上进行了简化和优化。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发送邮件至项目维护者

---

**注意**: 本项目为简化版本，部分高级功能可能未完全实现。如需完整功能，请参考原始项目。