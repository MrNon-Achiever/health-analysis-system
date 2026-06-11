# 部署指南

## 部署方式

本项目支持多种部署方式，可根据实际需求选择：

1. **直接运行** - 适合开发和测试环境
2. **Docker部署** - 适合生产环境
3. **云平台部署** - 适合云环境

## 一、直接运行部署

### 1. 环境准备

```bash
# 安装Python 3.8+
sudo apt update
sudo apt install python3 python3-pip python3-venv

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量示例
cp .env.example .env

# 编辑配置文件
nano .env
```

### 3. 启动服务

```bash
# 直接启动
python main.py

# 或使用启动脚本
python run.py
```

### 4. 后台运行（生产环境）

```bash
# 使用nohup后台运行
nohup python main.py > logs/app.log 2>&1 &

# 或使用screen
screen -S health-system
python main.py
# Ctrl+A+D 退出screen
```

## 二、Docker部署

### 1. 构建镜像

```bash
# 构建Docker镜像
docker build -t health-analysis-system .

# 或使用docker-compose
docker-compose build
```

### 2. 启动容器

```bash
# 单容器启动
docker run -d \
  --name health-system \
  -p 5000:5000 \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  health-analysis-system

# 使用docker-compose
docker-compose up -d
```

### 3. 管理容器

```bash
# 查看容器状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止容器
docker-compose down

# 重启容器
docker-compose restart
```

## 三、云平台部署

### 1. 阿里云ECS部署

```bash
# 1. 创建ECS实例
# 2. 安装Docker
sudo apt update
sudo apt install docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker

# 3. 上传项目文件
scp -r ./* user@your-server:/opt/health-system/

# 4. 部署应用
cd /opt/health-system
docker-compose up -d
```

### 2. 腾讯云CVM部署

```bash
# 1. 创建CVM实例
# 2. 配置安全组（开放5000、8501端口）
# 3. 安装依赖
sudo yum update
sudo yum install python3 python3-pip docker docker-compose

# 4. 部署应用
cd /opt/health-system
docker-compose up -d
```

### 3. 华为云ECS部署

```bash
# 1. 创建ECS实例
# 2. 安装Docker
sudo apt update
sudo apt install docker.io docker-compose
sudo systemctl start docker

# 3. 部署应用
cd /opt/health-system
docker-compose up -d
```

## 四、Nginx反向代理配置

### 1. 安装Nginx

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install nginx

# CentOS/RHEL
sudo yum update
sudo yum install nginx
```

### 2. 配置Nginx

```bash
# 复制配置文件
sudo cp nginx.conf /etc/nginx/nginx.conf

# 或创建新的配置
sudo nano /etc/nginx/sites-available/health-system
```

配置内容：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # API代理
    location /api/ {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Streamlit前端代理
    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # WebSocket支持
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 3. 启用配置

```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/health-system /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启Nginx
sudo systemctl restart nginx
```

## 五、HTTPS配置

### 1. 使用Let's Encrypt

```bash
# 安装Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo crontab -e
# 添加: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 2. Nginx HTTPS配置

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    # ... 其他配置
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## 六、监控与日志

### 1. 应用监控

```bash
# 使用systemd服务
sudo nano /etc/systemd/system/health-system.service
```

服务配置：

```ini
[Unit]
Description=Health Analysis System
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/health-system
ExecStart=/opt/health-system/venv/bin/python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl start health-system
sudo systemctl enable health-system
```

### 2. 日志管理

```bash
# 配置日志轮转
sudo nano /etc/logrotate.d/health-system
```

配置内容：

```
/opt/health-system/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload health-system
    endscript
}
```

## 七、备份策略

### 1. 数据库备份

```bash
# 创建备份脚本
sudo nano /opt/health-system/backup.sh
```

备份脚本：

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/opt/backups/health-system"
mkdir -p $BACKUP_DIR

# 备份数据库
cp /opt/health-system/data/health_data.db $BACKUP_DIR/health_data_$DATE.db

# 压缩备份
tar -czf $BACKUP_DIR/health-system_$DATE.tar.gz -C /opt/health-system data logs

# 保留最近30天备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

### 2. 自动备份

```bash
# 添加到crontab
sudo crontab -e

# 每天凌晨2点备份
0 2 * * * /opt/health-system/backup.sh
```

## 八、性能优化

### 1. 数据库优化

```bash
# 添加索引
sqlite3 health_data.db "CREATE INDEX idx_user_id ON health_data(user_id);"
sqlite3 health_data.db "CREATE INDEX idx_record_time ON health_data(record_time);"
```

### 2. 应用优化

```python
# 使用Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 main:app
```

### 3. 缓存配置

```python
# 使用Redis缓存
pip install redis flask-caching
```

## 九、安全加固

### 1. 防火墙配置

```bash
# UFW防火墙
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# iptables
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
sudo iptables -A INPUT -j DROP
```

### 2. 安全头配置

```nginx
# Nginx安全头
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
```

## 十、故障排查

### 1. 常见问题

```bash
# 查看日志
tail -f /opt/health-system/logs/app.log

# 检查端口
netstat -tlnp | grep :5000
netstat -tlnp | grep :8501

# 检查进程
ps aux | grep python
```

### 2. 性能问题

```bash
# 监控资源使用
top
htop
iostat

# 检查数据库大小
ls -lh /opt/health-system/data/health_data.db
```

## 十一、扩展部署

### 1. 负载均衡

```nginx
upstream health_backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    location /api/ {
        proxy_pass http://health_backend;
    }
}
```

### 2. 微服务架构

```yaml
# docker-compose.yml
version: '3.8'
services:
  api-gateway:
    image: nginx
    ports:
      - "80:80"
    depends_on:
      - health-api
      - health-frontend

  health-api:
    build: ./api
    environment:
      - DB_HOST=database

  health-frontend:
    build: ./frontend
    ports:
      - "8501:8501"

  database:
    image: postgres:13
    volumes:
      - db-data:/var/lib/postgresql/data
```

## 总结

本部署指南涵盖了从开发环境到生产环境的多种部署方式。根据实际需求选择合适的部署方案，并注意安全加固和性能优化。