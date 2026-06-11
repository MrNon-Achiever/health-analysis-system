# 项目目录结构

```
simplified_project/
├── main.py                    # 主程序入口（Flask后端）
├── streamlit_app.py          # Streamlit前端应用
├── run.py                     # 启动脚本
├── test_system.py            # 测试文件
├── requirements.txt          # Python依赖
├── README.md                 # 项目说明
├── QUICK_START.md            # 快速启动指南
├── PROJECT_SUMMARY.md        # 项目总结
├── STRUCTURE.md              # 本文件
├── .env.example              # 环境变量示例
├── .gitignore                # Git忽略文件
├── Dockerfile                # Docker配置
├── docker-compose.yml        # Docker编排配置
├── nginx.conf                # Nginx配置
├── install.bat               # Windows安装脚本
└── install.sh                # Linux/Mac安装脚本
```

## 文件说明

### 核心文件

| 文件 | 说明 |
|------|------|
| `main.py` | 主程序入口，包含Flask后端所有API接口和数据库操作 |
| `streamlit_app.py` | Streamlit前端应用，包含所有前端界面和交互逻辑 |
| `run.py` | 启动脚本，自动启动Flask后端和Streamlit前端 |
| `test_system.py` | 测试文件，包含单元测试和集成测试 |

### 配置文件

| 文件 | 说明 |
|------|------|
| `requirements.txt` | Python依赖包列表 |
| `.env.example` | 环境变量配置示例 |
| `.gitignore` | Git忽略文件配置 |
| `Dockerfile` | Docker镜像构建配置 |
| `docker-compose.yml` | Docker编排配置 |
| `nginx.conf` | Nginx反向代理配置 |

### 文档文件

| 文件 | 说明 |
|------|------|
| `README.md` | 项目详细说明文档 |
| `QUICK_START.md` | 快速启动指南 |
| `PROJECT_SUMMARY.md` | 项目总结文档 |
| `STRUCTURE.md` | 本文件，目录结构说明 |

### 安装脚本

| 文件 | 说明 |
|------|------|
| `install.bat` | Windows安装脚本 |
| `install.sh` | Linux/Mac安装脚本 |

## 自动生成的文件

运行系统后会自动生成以下文件：

```
simplified_project/
├── health_data.db            # SQLite数据库文件
└── logs/                     # 日志目录（如果启用）
```

## 代码组织

### main.py 结构

```python
# 1. 导入模块
# 2. 配置设置
# 3. Flask应用初始化
# 4. 数据库操作函数
# 5. 数据模型定义
# 6. 辅助函数
# 7. API路由定义
#   - 认证接口
#   - 健康数据接口
#   - 健康报告接口
#   - 随访计划接口
#   - 公告接口
#   - 论坛接口
#   - AI客服接口
#   - 数据分析接口
#   - 数据导出接口
# 8. 演示数据插入
# 9. 主函数
```

### streamlit_app.py 结构

```python
# 1. 导入模块
# 2. 页面配置
# 3. 自定义样式
# 4. 会话状态管理
# 5. API请求函数
# 6. 页面组件
#   - 登录页面
#   - 注册页面
#   - 仪表板
#   - 健康数据管理
#   - 健康报告
#   - 随访计划
#   - 公告中心
#   - 健康论坛
#   - AI助手
#   - 数据导出
#   - 系统设置
# 7. 主函数
```

## 数据库结构

### 主要数据表

1. **users** - 用户表
2. **doctors** - 医生表
3. **health_data** - 健康数据表
4. **health_reports** - 健康报告表
5. **follow_up_plans** - 随访计划表
6. **news** - 公告表
7. **forum_posts** - 论坛帖子表
8. **chat_messages** - 聊天消息表
9. **system_logs** - 系统日志表
10. **doctor_analysis_config** - 医生分析配置表

## API接口结构

```
/api/
├── auth/                    # 认证接口
│   ├── register            # 注册
│   ├── login               # 登录
│   ├── logout              # 登出
│   └── user                # 用户信息
├── doctor/                  # 医生接口
│   └── login               # 医生登录
├── health-data/             # 健康数据接口
├── health-reports/          # 健康报告接口
├── follow-up-plans/         # 随访计划接口
├── news/                    # 公告接口
├── forum/                   # 论坛接口
│   └── posts               # 帖子接口
├── chat/                    # AI客服接口
│   └── send                # 发送消息
├── analytics/               # 数据分析接口
│   ├── health-trends       # 健康趋势
│   └── statistics          # 统计数据
├── visualization/           # 数据可视化接口
│   └── health-overview     # 健康概览
├── export/                  # 数据导出接口
│   └── health-data         # 导出健康数据
└── logs/                    # 系统日志接口
```

## 测试结构

```
test_system.py
├── TestHealthSystem         # 健康系统测试
│   ├── test_register       # 注册测试
│   ├── test_login          # 登录测试
│   ├── test_health_data    # 健康数据测试
│   ├── test_health_report  # 健康报告测试
│   ├── test_follow_up_plan # 随访计划测试
│   ├── test_news           # 公告测试
│   ├── test_forum          # 论坛测试
│   ├── test_ai_chat        # AI客服测试
│   ├── test_analytics      # 数据分析测试
│   └── test_export_data    # 数据导出测试
├── TestBMICalculation       # BMI计算测试
├── TestRiskAssessment       # 风险评估测试
└── TestHealthAdvice         # 健康建议测试
```

## 部署结构

### 开发环境
```
simplified_project/
├── main.py (Flask后端)
└── streamlit_app.py (Streamlit前端)
```

### 生产环境
```
simplified_project/
├── main.py (Flask后端)
├── streamlit_app.py (Streamlit前端)
├── nginx.conf (Nginx配置)
├── docker-compose.yml (Docker编排)
└── Dockerfile (Docker镜像)
```