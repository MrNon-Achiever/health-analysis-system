#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗健康数据分析系统 - 简化版
主程序入口 - Flask后端 + Streamlit前端
"""

import os
import sys
import logging
from datetime import datetime, timedelta
from functools import wraps

# Flask后端
from flask import Flask, request, jsonify, session, g
from flask_cors import CORS

# 数据处理
import pandas as pd
import numpy as np
import json

# 数据库
import sqlite3

# 数据分析
from scipy import stats
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler

# 工具
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import pickle
import io

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 数据库配置
DB_PATH = "health_data.db"
SECRET_KEY = "your-secret-key-here"

# 初始化Flask应用
app = Flask(__name__)
app.secret_key = SECRET_KEY
CORS(app)

# 数据库连接
def get_db():
    """获取数据库连接"""
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error):
    """关闭数据库连接"""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """初始化数据库"""
    db = get_db()
    
    # 创建用户表
    db.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'user',
            realname VARCHAR(255),
            phone VARCHAR(50),
            email VARCHAR(255),
            avatar TEXT,
            gender VARCHAR(10),
            age INTEGER,
            emergency_contact VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # 创建医生表
    db.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(255) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            realname VARCHAR(255) NOT NULL,
            gender VARCHAR(10),
            phone VARCHAR(50),
            specialty VARCHAR(255),
            license_number VARCHAR(255),
            hospital VARCHAR(255),
            department VARCHAR(255),
            avatar TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # 创建健康数据表
    db.execute('''
        CREATE TABLE IF NOT EXISTS health_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            patient_id VARCHAR(255),
            patient_name VARCHAR(255),
            gender VARCHAR(10),
            age INTEGER,
            height REAL,
            weight REAL,
            blood_pressure_systolic INTEGER,
            blood_pressure_diastolic INTEGER,
            heart_rate INTEGER,
            blood_sugar REAL,
            cholesterol REAL,
            bmi REAL,
            blood_lipid VARCHAR(50),
            pulse INTEGER,
            steps INTEGER,
            sleep_hours REAL,
            smoking_history VARCHAR(50),
            drinking_history VARCHAR(50),
            exercise_frequency VARCHAR(50),
            allergy_history TEXT,
            family_history TEXT,
            medical_cost REAL,
            recovery_score REAL,
            doctor_id INTEGER,
            doctor_name VARCHAR(255),
            visit_department VARCHAR(255),
            visit_type VARCHAR(50),
            disease_type VARCHAR(255),
            record_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建健康报告表
    db.execute('''
        CREATE TABLE IF NOT EXISTS health_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_number VARCHAR(255) UNIQUE,
            user_id INTEGER NOT NULL,
            user_name VARCHAR(255),
            age INTEGER,
            doctor_id INTEGER,
            doctor_name VARCHAR(255),
            risk_level VARCHAR(50),
            health_advice TEXT,
            attachments TEXT,
            report_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建随访计划表
    db.execute('''
        CREATE TABLE IF NOT EXISTS follow_up_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_name VARCHAR(255),
            gender VARCHAR(10),
            age INTEGER,
            doctor_id INTEGER,
            doctor_name VARCHAR(255),
            frequency VARCHAR(50),
            mode VARCHAR(50),
            content TEXT,
            plan_date DATE,
            publish_date DATE,
            status VARCHAR(50) DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建公告表
    db.execute('''
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(255) NOT NULL,
            introduction TEXT,
            content TEXT,
            picture TEXT,
            author VARCHAR(255),
            view_count INTEGER DEFAULT 0,
            is_published INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建论坛帖子表
    db.execute('''
        CREATE TABLE IF NOT EXISTS forum_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(255),
            content TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            username VARCHAR(255),
            avatar TEXT,
            parent_id INTEGER,
            is_top INTEGER DEFAULT 0,
            is_anonymous INTEGER DEFAULT 0,
            category VARCHAR(100),
            view_count INTEGER DEFAULT 0,
            like_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建AI客服表
    db.execute('''
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            username VARCHAR(255),
            user_avatar TEXT,
            message TEXT NOT NULL,
            message_type INTEGER DEFAULT 1,
            reply TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建操作日志表
    db.execute('''
        CREATE TABLE IF NOT EXISTS system_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(255),
            operation VARCHAR(255),
            method VARCHAR(50),
            params TEXT,
            duration INTEGER,
            ip VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建医生分析配置表
    db.execute('''
        CREATE TABLE IF NOT EXISTS doctor_analysis_config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER,
            config_name VARCHAR(255),
            config_type VARCHAR(50),
            is_default VARCHAR(10),
            blood_pressure_systolic_min REAL,
            blood_pressure_systolic_max REAL,
            blood_pressure_diastolic_min REAL,
            blood_pressure_diastolic_max REAL,
            blood_sugar_fasting_min REAL,
            blood_sugar_fasting_max REAL,
            bmi_min REAL,
            bmi_max REAL,
            heart_rate_min REAL,
            heart_rate_max REAL,
            cholesterol_max REAL,
            risk_weight_age REAL,
            risk_weight_bmi REAL,
            risk_weight_blood_pressure REAL,
            risk_weight_blood_sugar REAL,
            risk_weight_cholesterol REAL,
            risk_weight_family_history REAL,
            risk_weight_smoking REAL,
            trend_period_short INTEGER,
            trend_period_medium INTEGER,
            trend_period_long INTEGER,
            anomaly_threshold_mild REAL,
            anomaly_threshold_moderate REAL,
            anomaly_threshold_severe REAL,
            other_config TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    db.commit()
    logger.info("数据库初始化完成")

# Pydantic模型
class UserCreate(BaseModel):
    username: str
    password: str
    realname: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None

class UserLogin(BaseModel):
    username: str
    password: str

class HealthDataCreate(BaseModel):
    user_id: int
    patient_id: Optional[str] = None
    patient_name: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    blood_pressure_systolic: Optional[int] = None
    blood_pressure_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    blood_sugar: Optional[float] = None
    cholesterol: Optional[float] = None
    bmi: Optional[float] = None
    blood_lipid: Optional[str] = None
    pulse: Optional[int] = None
    steps: Optional[int] = None
    sleep_hours: Optional[float] = None
    smoking_history: Optional[str] = None
    drinking_history: Optional[str] = None
    exercise_frequency: Optional[str] = None
    allergy_history: Optional[str] = None
    family_history: Optional[str] = None
    medical_cost: Optional[float] = None
    recovery_score: Optional[float] = None
    doctor_id: Optional[int] = None
    doctor_name: Optional[str] = None
    visit_department: Optional[str] = None
    visit_type: Optional[str] = None
    disease_type: Optional[str] = None

class HealthReportCreate(BaseModel):
    user_id: int
    user_name: Optional[str] = None
    age: Optional[int] = None
    doctor_id: Optional[int] = None
    doctor_name: Optional[str] = None
    risk_level: Optional[str] = None
    health_advice: Optional[str] = None
    attachments: Optional[str] = None

class FollowUpPlanCreate(BaseModel):
    user_id: int
    user_name: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    doctor_id: Optional[int] = None
    doctor_name: Optional[str] = None
    frequency: Optional[str] = None
    mode: Optional[str] = None
    content: Optional[str] = None
    plan_date: Optional[str] = None

# 辅助函数
def hash_password(password: str) -> str:
    """简单密码哈希"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()

def generate_report_number():
    """生成报告编号"""
    now = datetime.now()
    return f"HR{now.strftime('%Y%m%d%H%M%S')}{np.random.randint(1000, 9999)}"

def calculate_bmi(height: float, weight: float) -> float:
    """计算BMI"""
    if height and weight and height > 0:
        height_m = height / 100
        return round(weight / (height_m ** 2), 2)
    return None

def assess_health_risk(data: Dict) -> str:
    """评估健康风险等级"""
    risk_score = 0
    
    # 血压风险
    if data.get('blood_pressure_systolic'):
        if data['blood_pressure_systolic'] > 140 or data.get('blood_pressure_diastolic', 0) > 90:
            risk_score += 30
        elif data['blood_pressure_systolic'] > 130 or data.get('blood_pressure_diastolic', 0) > 85:
            risk_score += 20
    
    # 血糖风险
    if data.get('blood_sugar'):
        if data['blood_sugar'] > 7.0:
            risk_score += 30
        elif data['blood_sugar'] > 6.1:
            risk_score += 20
    
    # BMI风险
    if data.get('bmi'):
        if data['bmi'] > 30:
            risk_score += 25
        elif data['bmi'] > 25:
            risk_score += 15
    
    # 胆固醇风险
    if data.get('cholesterol'):
        if data['cholesterol'] > 240:
            risk_score += 25
        elif data['cholesterol'] > 200:
            risk_score += 15
    
    # 年龄风险
    if data.get('age'):
        if data['age'] > 60:
            risk_score += 20
        elif data['age'] > 45:
            risk_score += 10
    
    # 吸烟风险
    if data.get('smoking_history') == '是':
        risk_score += 20
    
    # 饮酒风险
    if data.get('drinking_history') == '是':
        risk_score += 10
    
    # 家族病史
    if data.get('family_history') and data['family_history'] != '无':
        risk_score += 15
    
    # 确定风险等级
    if risk_score >= 80:
        return "高风险"
    elif risk_score >= 50:
        return "中风险"
    elif risk_score >= 20:
        return "低风险"
    else:
        return "正常"

def generate_health_advice(data: Dict) -> str:
    """生成健康建议"""
    advice = []
    
    # 血压建议
    if data.get('blood_pressure_systolic'):
        if data['blood_pressure_systolic'] > 140:
            advice.append("血压偏高，建议低盐饮食，定期监测血压，必要时就医。")
        elif data['blood_pressure_systolic'] < 90:
            advice.append("血压偏低，注意休息，避免突然起立。")
    
    # 血糖建议
    if data.get('blood_sugar'):
        if data['blood_sugar'] > 7.0:
            advice.append("血糖偏高，建议控制糖分摄入，增加运动，定期复查。")
        elif data['blood_sugar'] < 3.9:
            advice.append("血糖偏低，注意规律饮食，随身携带糖果。")
    
    # BMI建议
    if data.get('bmi'):
        if data['bmi'] > 25:
            advice.append("体重超标，建议控制饮食，增加有氧运动。")
        elif data['bmi'] < 18.5:
            advice.append("体重偏轻，建议均衡饮食，适当增加营养摄入。")
    
    # 运动建议
    if data.get('exercise_frequency') == '从不' or data.get('exercise_frequency') == '偶尔':
        advice.append("运动不足，建议每周至少进行150分钟中等强度有氧运动。")
    
    # 睡眠建议
    if data.get('sleep_hours'):
        if data['sleep_hours'] < 6:
            advice.append("睡眠不足，建议保持每晚7-8小时睡眠。")
        elif data['sleep_hours'] > 9:
            advice.append("睡眠时间过长，建议调整作息，保持规律睡眠。")
    
    # 吸烟建议
    if data.get('smoking_history') == '是':
        advice.append("吸烟有害健康，建议尽快戒烟。")
    
    # 饮酒建议
    if data.get('drinking_history') == '是':
        advice.append("过量饮酒伤肝，建议限制饮酒量或戒酒。")
    
    if not advice:
        advice.append("各项指标正常，请继续保持健康的生活方式。")
    
    return " ".join(advice)

# Flask API路由

# 用户认证
@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
        
        db = get_db()
        
        # 检查用户名是否存在
        existing = db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        if existing:
            return jsonify({'code': 400, 'message': '用户名已存在'})
        
        # 创建用户
        db.execute('''
            INSERT INTO users (username, password, realname, phone, email, gender, age)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            username,
            hash_password(password),
            data.get('realname'),
            data.get('phone'),
            data.get('email'),
            data.get('gender'),
            data.get('age')
        ))
        db.commit()
        
        user_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
        
        return jsonify({
            'code': 200,
            'message': '注册成功',
            'data': {'user_id': user_id, 'username': username}
        })
        
    except Exception as e:
        logger.error(f"注册失败: {e}")
        return jsonify({'code': 500, 'message': f'注册失败: {str(e)}'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
        
        db = get_db()
        
        # 查找用户
        user = db.execute('''
            SELECT id, username, password, role, realname, avatar, is_active
            FROM users WHERE username = ?
        ''', (username,)).fetchone()
        
        if not user:
            return jsonify({'code': 401, 'message': '用户名或密码错误'})
        
        if user['password'] != hash_password(password):
            return jsonify({'code': 401, 'message': '用户名或密码错误'})
        
        if not user['is_active']:
            return jsonify({'code': 403, 'message': '账户已被禁用'})
        
        # 创建会话
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        
        return jsonify({
            'code': 200,
            'message': '登录成功',
            'data': {
                'user_id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'realname': user['realname'],
                'avatar': user['avatar']
            }
        })
        
    except Exception as e:
        logger.error(f"登录失败: {e}")
        return jsonify({'code': 500, 'message': f'登录失败: {str(e)}'})

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """用户登出"""
    session.clear()
    return jsonify({'code': 200, 'message': '登出成功'})

@app.route('/api/auth/user', methods=['GET'])
def get_user_info():
    """获取当前用户信息"""
    if 'user_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    db = get_db()
    user = db.execute('''
        SELECT id, username, role, realname, phone, email, avatar, gender, age, emergency_contact, created_at
        FROM users WHERE id = ?
    ''', (session['user_id'],)).fetchone()
    
    if not user:
        return jsonify({'code': 404, 'message': '用户不存在'})
    
    return jsonify({
        'code': 200,
        'data': dict(user)
    })

# 医生认证
@app.route('/api/doctor/login', methods=['POST'])
def doctor_login():
    """医生登录"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'})
        
        db = get_db()
        
        # 查找医生
        doctor = db.execute('''
            SELECT id, username, password, realname, avatar, specialty, is_active
            FROM doctors WHERE username = ?
        ''', (username,)).fetchone()
        
        if not doctor:
            return jsonify({'code': 401, 'message': '用户名或密码错误'})
        
        if doctor['password'] != hash_password(password):
            return jsonify({'code': 401, 'message': '用户名或密码错误'})
        
        if not doctor['is_active']:
            return jsonify({'code': 403, 'message': '账户已被禁用'})
        
        # 创建会话
        session['doctor_id'] = doctor['id']
        session['doctor_username'] = doctor['username']
        session['role'] = 'doctor'
        
        return jsonify({
            'code': 200,
            'message': '登录成功',
            'data': {
                'doctor_id': doctor['id'],
                'username': doctor['username'],
                'realname': doctor['realname'],
                'avatar': doctor['avatar'],
                'specialty': doctor['specialty']
            }
        })
        
    except Exception as e:
        logger.error(f"医生登录失败: {e}")
        return jsonify({'code': 500, 'message': f'登录失败: {str(e)}'})

# 健康数据管理
@app.route('/api/health-data', methods=['POST'])
def create_health_data():
    """创建健康数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        
        # 计算BMI
        if data.get('height') and data.get('weight'):
            data['bmi'] = calculate_bmi(data['height'], data['weight'])
        
        db = get_db()
        
        # 插入数据
        columns = []
        values = []
        for key, value in data.items():
            if value is not None:
                columns.append(key)
                values.append(value)
        
        if columns:
            placeholders = ', '.join(['?' for _ in columns])
            columns_str = ', '.join(columns)
            
            db.execute(f'''
                INSERT INTO health_data ({columns_str})
                VALUES ({placeholders})
            ''', values)
            db.commit()
            
            return jsonify({'code': 200, 'message': '健康数据创建成功'})
        
        return jsonify({'code': 400, 'message': '缺少数据'})
        
    except Exception as e:
        logger.error(f"创建健康数据失败: {e}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'})

@app.route('/api/health-data', methods=['GET'])
def get_health_data():
    """获取健康数据列表"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        
        # 分页参数
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        offset = (page - 1) * page_size
        
        # 查询条件
        user_id = request.args.get('user_id')
        patient_id = request.args.get('patient_id')
        
        query = 'SELECT * FROM health_data WHERE 1=1'
        params = []
        
        if user_id:
            query += ' AND user_id = ?'
            params.append(user_id)
        
        if patient_id:
            query += ' AND patient_id = ?'
            params.append(patient_id)
        
        # 如果是普通用户，只能查看自己的数据
        if 'user_id' in session and session.get('role') != 'admin':
            query += ' AND user_id = ?'
            params.append(session['user_id'])
        
        # 获取总数
        count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
        total = db.execute(count_query, params).fetchone()[0]
        
        # 获取分页数据
        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([page_size, offset])
        
        rows = db.execute(query, params).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for row in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取健康数据失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

@app.route('/api/health-data/<int:id>', methods=['GET'])
def get_health_data_by_id(id):
    """获取单条健康数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        row = db.execute('SELECT * FROM health_data WHERE id = ?', (id,)).fetchone()
        
        if not row:
            return jsonify({'code': 404, 'message': '数据不存在'})
        
        return jsonify({
            'code': 200,
            'data': dict(row)
        })
        
    except Exception as e:
        logger.error(f"获取健康数据失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

@app.route('/api/health-data/<int:id>', methods=['PUT'])
def update_health_data(id):
    """更新健康数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        
        # 计算BMI
        if data.get('height') and data.get('weight'):
            data['bmi'] = calculate_bmi(data['height'], data['weight'])
        
        db = get_db()
        
        # 检查数据是否存在
        existing = db.execute('SELECT id FROM health_data WHERE id = ?', (id,)).fetchone()
        if not existing:
            return jsonify({'code': 404, 'message': '数据不存在'})
        
        # 构建更新语句
        set_clauses = []
        values = []
        for key, value in data.items():
            if value is not None:
                set_clauses.append(f'{key} = ?')
                values.append(value)
        
        if set_clauses:
            values.append(id)
            db.execute(f'''
                UPDATE health_data SET {', '.join(set_clauses)} WHERE id = ?
            ''', values)
            db.commit()
            
            return jsonify({'code': 200, 'message': '更新成功'})
        
        return jsonify({'code': 400, 'message': '缺少数据'})
        
    except Exception as e:
        logger.error(f"更新健康数据失败: {e}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'})

@app.route('/api/health-data/<int:id>', methods=['DELETE'])
def delete_health_data(id):
    """删除健康数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        
        # 检查数据是否存在
        existing = db.execute('SELECT id FROM health_data WHERE id = ?', (id,)).fetchone()
        if not existing:
            return jsonify({'code': 404, 'message': '数据不存在'})
        
        db.execute('DELETE FROM health_data WHERE id = ?', (id,))
        db.commit()
        
        return jsonify({'code': 200, 'message': '删除成功'})
        
    except Exception as e:
        logger.error(f"删除健康数据失败: {e}")
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'})

# 健康报告
@app.route('/api/health-reports', methods=['POST'])
def create_health_report():
    """创建健康报告"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        
        db = get_db()
        
        # 获取用户健康数据进行风险评估
        health_data = None
        if data.get('user_id'):
            health_data = db.execute('''
                SELECT * FROM health_data WHERE user_id = ?
                ORDER BY created_at DESC LIMIT 1
            ''', (data['user_id'],)).fetchone()
        
        # 如果有健康数据，自动评估风险
        if health_data:
            risk_level = assess_health_risk(dict(health_data))
            health_advice = generate_health_advice(dict(health_data))
            data['risk_level'] = risk_level
            data['health_advice'] = health_advice
        
        # 生成报告编号
        report_number = generate_report_number()
        
        db.execute('''
            INSERT INTO health_reports (report_number, user_id, user_name, age, doctor_id, doctor_name, risk_level, health_advice, attachments)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            report_number,
            data.get('user_id'),
            data.get('user_name'),
            data.get('age'),
            data.get('doctor_id'),
            data.get('doctor_name'),
            data.get('risk_level'),
            data.get('health_advice'),
            data.get('attachments')
        ))
        db.commit()
        
        return jsonify({
            'code': 200,
            'message': '报告创建成功',
            'data': {'report_number': report_number}
        })
        
    except Exception as e:
        logger.error(f"创建健康报告失败: {e}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'})

@app.route('/api/health-reports', methods=['GET'])
def get_health_reports():
    """获取健康报告列表"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        offset = (page - 1) * page_size
        
        user_id = request.args.get('user_id')
        
        query = 'SELECT * FROM health_reports WHERE 1=1'
        params = []
        
        if user_id:
            query += ' AND user_id = ?'
            params.append(user_id)
        
        # 如果是普通用户，只能查看自己的报告
        if 'user_id' in session and session.get('role') != 'admin':
            query += ' AND user_id = ?'
            params.append(session['user_id'])
        
        count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
        total = db.execute(count_query, params).fetchone()[0]
        
        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([page_size, offset])
        
        rows = db.execute(query, params).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for row in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取健康报告失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 随访计划
@app.route('/api/follow-up-plans', methods=['POST'])
def create_follow_up_plan():
    """创建随访计划"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        
        db = get_db()
        
        db.execute('''
            INSERT INTO follow_up_plans (user_id, user_name, gender, age, doctor_id, doctor_name, frequency, mode, content, plan_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('user_id'),
            data.get('user_name'),
            data.get('gender'),
            data.get('age'),
            data.get('doctor_id'),
            data.get('doctor_name'),
            data.get('frequency'),
            data.get('mode'),
            data.get('content'),
            data.get('plan_date')
        ))
        db.commit()
        
        return jsonify({'code': 200, 'message': '随访计划创建成功'})
        
    except Exception as e:
        logger.error(f"创建随访计划失败: {e}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'})

@app.route('/api/follow-up-plans', methods=['GET'])
def get_follow_up_plans():
    """获取随访计划列表"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        offset = (page - 1) * page_size
        
        user_id = request.args.get('user_id')
        
        query = 'SELECT * FROM follow_up_plans WHERE 1=1'
        params = []
        
        if user_id:
            query += ' AND user_id = ?'
            params.append(user_id)
        
        if 'user_id' in session and session.get('role') != 'admin':
            query += ' AND user_id = ?'
            params.append(session['user_id'])
        
        count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
        total = db.execute(count_query, params).fetchone()[0]
        
        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([page_size, offset])
        
        rows = db.execute(query, params).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for row in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取随访计划失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 公告管理
@app.route('/api/news', methods=['POST'])
def create_news():
    """创建公告"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'})
    
    try:
        data = request.get_json()
        
        db = get_db()
        
        db.execute('''
            INSERT INTO news (title, introduction, content, picture, author)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data.get('title'),
            data.get('introduction'),
            data.get('content'),
            data.get('picture'),
            data.get('author', '管理员')
        ))
        db.commit()
        
        return jsonify({'code': 200, 'message': '公告创建成功'})
        
    except Exception as e:
        logger.error(f"创建公告失败: {e}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'})

@app.route('/api/news', methods=['GET'])
def get_news_list():
    """获取公告列表"""
    try:
        db = get_db()
        
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        offset = (page - 1) * page_size
        
        query = 'SELECT * FROM news WHERE is_published = 1'
        params = []
        
        count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
        total = db.execute(count_query, params).fetchone()[0]
        
        query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
        params.extend([page_size, offset])
        
        rows = db.execute(query, params).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for row in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取公告失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

@app.route('/api/news/<int:id>', methods=['GET'])
def get_news_detail(id):
    """获取公告详情"""
    try:
        db = get_db()
        
        # 增加浏览量
        db.execute('UPDATE news SET view_count = view_count + 1 WHERE id = ?', (id,))
        db.commit()
        
        row = db.execute('SELECT * FROM news WHERE id = ?', (id,)).fetchone()
        
        if not row:
            return jsonify({'code': 404, 'message': '公告不存在'})
        
        return jsonify({
            'code': 200,
            'data': dict(row)
        })
        
    except Exception as e:
        logger.error(f"获取公告详情失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 论坛帖子
@app.route('/api/forum/posts', methods=['POST'])
def create_forum_post():
    """创建论坛帖子"""
    if 'user_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        
        db = get_db()
        
        # 获取用户信息
        user = db.execute('SELECT username, avatar FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        
        db.execute('''
            INSERT INTO forum_posts (title, content, user_id, username, avatar, parent_id, is_anonymous, category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('title'),
            data.get('content'),
            session['user_id'],
            user['username'] if not data.get('is_anonymous') else '匿名用户',
            user['avatar'] if not data.get('is_anonymous') else None,
            data.get('parent_id'),
            data.get('is_anonymous', 0),
            data.get('category')
        ))
        db.commit()
        
        return jsonify({'code': 200, 'message': '帖子发布成功'})
        
    except Exception as e:
        logger.error(f"创建帖子失败: {e}")
        return jsonify({'code': 500, 'message': f'发布失败: {str(e)}'})

@app.route('/api/forum/posts', methods=['GET'])
def get_forum_posts():
    """获取论坛帖子列表"""
    try:
        db = get_db()
        
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        offset = (page - 1) * page_size
        category = request.args.get('category')
        
        query = 'SELECT * FROM forum_posts WHERE parent_id IS NULL'
        params = []
        
        if category:
            query += ' AND category = ?'
            params.append(category)
        
        count_query = query.replace('SELECT *', 'SELECT COUNT(*)')
        total = db.execute(count_query, params).fetchone()[0]
        
        query += ' ORDER BY is_top DESC, created_at DESC LIMIT ? OFFSET ?'
        params.extend([page_size, offset])
        
        rows = db.execute(query, params).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for row in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取帖子失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

@app.route('/api/forum/posts/<int:id>', methods=['GET'])
def get_forum_post_detail(id):
    """获取帖子详情"""
    try:
        db = get_db()
        
        # 增加浏览量
        db.execute('UPDATE forum_posts SET view_count = view_count + 1 WHERE id = ?', (id,))
        db.commit()
        
        # 获取帖子
        post = db.execute('SELECT * FROM forum_posts WHERE id = ?', (id,)).fetchone()
        
        if not post:
            return jsonify({'code': 404, 'message': '帖子不存在'})
        
        # 获取回复
        replies = db.execute('''
            SELECT * FROM forum_posts WHERE parent_id = ?
            ORDER BY created_at ASC
        ''', (id,)).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'post': dict(post),
                'replies': [dict(r) for r in replies]
            }
        })
        
    except Exception as e:
        logger.error(f"获取帖子详情失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# AI客服
@app.route('/api/chat/send', methods=['POST'])
def send_chat_message():
    """发送聊天消息"""
    if 'user_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        data = request.get_json()
        message = data.get('message')
        
        if not message:
            return jsonify({'code': 400, 'message': '消息不能为空'})
        
        db = get_db()
        
        # 获取用户信息
        user = db.execute('SELECT username, avatar FROM users WHERE id = ?', (session['user_id'],)).fetchone()
        
        # 简单的AI回复逻辑
        ai_reply = generate_ai_reply(message)
        
        db.execute('''
            INSERT INTO chat_messages (user_id, username, user_avatar, message, message_type, reply)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            session['user_id'],
            user['username'],
            user['avatar'],
            message,
            data.get('message_type', 1),
            ai_reply
        ))
        db.commit()
        
        return jsonify({
            'code': 200,
            'data': {
                'message': message,
                'reply': ai_reply
            }
        })
        
    except Exception as e:
        logger.error(f"发送消息失败: {e}")
        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'})

def generate_ai_reply(message: str) -> str:
    """生成AI回复"""
    message = message.lower()
    
    if '血压' in message:
        return "正常血压范围是收缩压90-140mmHg，舒张压60-90mmHg。如果您的血压偏高，建议低盐饮食，定期监测。"
    elif '血糖' in message:
        return "空腹血糖正常范围是3.9-6.1mmol/L。血糖偏高可能与饮食、运动有关，建议控制糖分摄入。"
    elif 'bmi' in message or '体重' in message:
        return "BMI正常范围是18.5-24.9。计算公式：体重(kg)/身高(m)²。保持健康体重对预防多种疾病很重要。"
    elif '运动' in message:
        return "建议每周至少进行150分钟中等强度有氧运动，如快走、游泳、骑自行车等。运动可以增强心肺功能，改善新陈代谢。"
    elif '饮食' in message:
        return "健康饮食建议：多吃蔬菜水果，适量摄入蛋白质，减少盐糖油的摄入，保持饮食均衡。"
    elif '睡眠' in message:
        return "成年人建议每晚睡眠7-9小时。良好的睡眠习惯包括：固定作息时间，睡前避免使用电子设备，保持卧室安静黑暗。"
    elif '压力' in message or '焦虑' in message:
        return "压力管理建议：适当运动、冥想、与朋友交流、培养兴趣爱好。如果压力过大影响生活，建议寻求专业心理咨询。"
    elif '感冒' in message or '发烧' in message:
        return "感冒发烧建议多休息、多喝水。如果体温超过38.5°C或症状持续，建议及时就医。"
    else:
        return "感谢您的咨询！我是健康助手，可以为您提供健康相关的建议。您可以问我关于血压、血糖、运动、饮食等方面的问题。"

# 数据分析
@app.route('/api/analytics/health-trends', methods=['GET'])
def get_health_trends():
    """获取健康趋势数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        user_id = request.args.get('user_id', session.get('user_id'))
        days = request.args.get('days', 30, type=int)
        
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        rows = db.execute('''
            SELECT 
                DATE(record_time) as date,
                AVG(blood_pressure_systolic) as avg_systolic,
                AVG(blood_pressure_diastolic) as avg_diastolic,
                AVG(blood_sugar) as avg_blood_sugar,
                AVG(heart_rate) as avg_heart_rate,
                AVG(bmi) as avg_bmi
            FROM health_data
            WHERE user_id = ? AND record_time >= ?
            GROUP BY DATE(record_time)
            ORDER BY date
        ''', (user_id, start_date)).fetchall()
        
        return jsonify({
            'code': 200,
            'data': [dict(row) for row in rows]
        })
        
    except Exception as e:
        logger.error(f"获取健康趋势失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

@app.route('/api/analytics/statistics', methods=['GET'])
def get_health_statistics():
    """获取健康统计数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        
        # 用户统计
        total_users = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        active_users = db.execute('SELECT COUNT(*) FROM users WHERE is_active = 1').fetchone()[0]
        
        # 医生统计
        total_doctors = db.execute('SELECT COUNT(*) FROM doctors').fetchone()[0]
        
        # 健康数据统计
        total_records = db.execute('SELECT COUNT(*) FROM health_data').fetchone()[0]
        
        # 报告统计
        total_reports = db.execute('SELECT COUNT(*) FROM health_reports').fetchone()[0]
        
        # 风险分布
        risk_distribution = db.execute('''
            SELECT risk_level, COUNT(*) as count
            FROM health_reports
            GROUP BY risk_level
        ''').fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'total_users': total_users,
                'active_users': active_users,
                'total_doctors': total_doctors,
                'total_records': total_records,
                'total_reports': total_reports,
                'risk_distribution': [dict(r) for r in risk_distribution]
            }
        })
        
    except Exception as e:
        logger.error(f"获取统计数据失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 数据可视化API
@app.route('/api/visualization/health-overview', methods=['GET'])
def get_health_overview():
    """获取健康概览数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        user_id = request.args.get('user_id', session.get('user_id'))
        
        # 获取最新健康数据
        latest = db.execute('''
            SELECT * FROM health_data
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 1
        ''', (user_id,)).fetchone()
        
        # 获取历史数据（最近30条）
        history = db.execute('''
            SELECT 
                DATE(record_time) as date,
                blood_pressure_systolic,
                blood_pressure_diastolic,
                blood_sugar,
                heart_rate,
                bmi
            FROM health_data
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 30
        ''', (user_id,)).fetchall()
        
        # 计算平均值
        averages = db.execute('''
            SELECT 
                AVG(blood_pressure_systolic) as avg_systolic,
                AVG(blood_pressure_diastolic) as avg_diastolic,
                AVG(blood_sugar) as avg_blood_sugar,
                AVG(heart_rate) as avg_heart_rate,
                AVG(bmi) as avg_bmi
            FROM health_data
            WHERE user_id = ?
        ''', (user_id,)).fetchone()
        
        return jsonify({
            'code': 200,
            'data': {
                'latest': dict(latest) if latest else None,
                'history': [dict(r) for r in history],
                'averages': dict(averages) if averages else None
            }
        })
        
    except Exception as e:
        logger.error(f"获取健康概览失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 数据导出
@app.route('/api/export/health-data', methods=['GET'])
def export_health_data():
    """导出健康数据"""
    if 'user_id' not in session and 'doctor_id' not in session:
        return jsonify({'code': 401, 'message': '未登录'})
    
    try:
        db = get_db()
        user_id = request.args.get('user_id', session.get('user_id'))
        format_type = request.args.get('format', 'csv')
        
        rows = db.execute('''
            SELECT * FROM health_data
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,)).fetchall()
        
        if not rows:
            return jsonify({'code': 404, 'message': '没有数据可导出'})
        
        # 转换为DataFrame
        df = pd.DataFrame([dict(r) for r in rows])
        
        if format_type == 'csv':
            output = df.to_csv(index=False, encoding='utf-8-sig')
            return jsonify({
                'code': 200,
                'data': output,
                'filename': f'health_data_{user_id}_{datetime.now().strftime("%Y%m%d")}.csv'
            })
        elif format_type == 'json':
            output = df.to_json(orient='records', force_ascii=False, indent=2)
            return jsonify({
                'code': 200,
                'data': output,
                'filename': f'health_data_{user_id}_{datetime.now().strftime("%Y%m%d")}.json'
            })
        else:
            return jsonify({'code': 400, 'message': '不支持的格式'})
        
    except Exception as e:
        logger.error(f"导出数据失败: {e}")
        return jsonify({'code': 500, 'message': f'导出失败: {str(e)}'})

# 系统日志
@app.route('/api/logs', methods=['GET'])
def get_system_logs():
    """获取系统日志"""
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'code': 403, 'message': '权限不足'})
    
    try:
        db = get_db()
        
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        offset = (page - 1) * page_size
        
        count_query = 'SELECT COUNT(*) FROM system_logs'
        total = db.execute(count_query).fetchone()[0]
        
        rows = db.execute('''
            SELECT * FROM system_logs
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        ''', (page_size, offset)).fetchall()
        
        return jsonify({
            'code': 200,
            'data': {
                'list': [dict(row) for r in rows],
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
        
    except Exception as e:
        logger.error(f"获取日志失败: {e}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'})

# 插入演示数据
def insert_demo_data():
    """插入演示数据"""
    db = get_db()
    
    # 检查是否已有数据
    user_count = db.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    if user_count > 0:
        return
    
    logger.info("插入演示数据...")
    
    # 管理员用户
    db.execute('''
        INSERT INTO users (username, password, role, realname, phone, email, gender, age)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', hash_password('admin123'), 'admin', '系统管理员', '13800138000', 'admin@example.com', '男', 35))
    
    # 普通用户
    demo_users = [
        ('zhangsan', hash_password('123456'), 'user', '张三', '13900139001', 'zhangsan@example.com', '男', 45),
        ('lisi', hash_password('123456'), 'user', '李四', '13900139002', 'lisi@example.com', '女', 32),
        ('wangwu', hash_password('123456'), 'user', '王五', '13900139003', 'wangwu@example.com', '男', 58),
        ('zhaoliu', hash_password('123456'), 'user', '赵六', '13900139004', 'zhaoliu@example.com', '女', 28),
    ]
    
    for user in demo_users:
        db.execute('''
            INSERT INTO users (username, password, role, realname, phone, email, gender, age)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', user)
    
    # 医生
    demo_doctors = [
        ('doctor1', hash_password('123456'), '王医生', '男', '13800138001', '心内科', 'A001', '北京协和医院', '心内科'),
        ('doctor2', hash_password('123456'), '李医生', '女', '13800138002', '内分泌科', 'A002', '北京大学第一医院', '内分泌科'),
        ('doctor3', hash_password('123456'), '张医生', '男', '13800138003', '神经内科', 'A003', '首都医科大学宣武医院', '神经内科'),
    ]
    
    for doctor in demo_doctors:
        db.execute('''
            INSERT INTO doctors (username, password, realname, gender, phone, specialty, license_number, hospital, department)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', doctor)
    
    # 健康数据
    import random
    demo_health_data = []
    for i in range(1, 5):  # 用户ID 1-4
        for j in range(10):  # 每个用户10条数据
            days_ago = random.randint(0, 90)
            record_time = datetime.now() - timedelta(days=days_ago)
            
            demo_health_data.append((
                i,  # user_id
                f'P{i:04d}',  # patient_id
                f'用户{i}',  # patient_name
                random.choice(['男', '女']),  # gender
                random.randint(25, 65),  # age
                round(random.uniform(155, 185), 1),  # height
                round(random.uniform(50, 90), 1),  # weight
                random.randint(100, 160),  # blood_pressure_systolic
                random.randint(60, 100),  # blood_pressure_diastolic
                random.randint(60, 100),  # heart_rate
                round(random.uniform(4.0, 8.0), 1),  # blood_sugar
                round(random.uniform(150, 280), 1),  # cholesterol
                None,  # bmi (will be calculated)
                random.choice(['正常', '偏高', '偏低']),  # blood_lipid
                random.randint(60, 100),  # pulse
                random.randint(2000, 12000),  # steps
                round(random.uniform(5.0, 9.0), 1),  # sleep_hours
                random.choice(['是', '否']),  # smoking_history
                random.choice(['是', '否']),  # drinking_history
                random.choice(['从不', '偶尔', '经常', '每天']),  # exercise_frequency
                random.choice(['无', '花粉过敏', '海鲜过敏', '药物过敏']),  # allergy_history
                random.choice(['无', '高血压', '糖尿病', '心脏病']),  # family_history
                round(random.uniform(1000, 10000), 2),  # medical_cost
                round(random.uniform(60, 95), 1),  # recovery_score
                random.choice([None, 1, 2, 3]),  # doctor_id
                random.choice([None, '王医生', '李医生', '张医生']),  # doctor_name
                random.choice([None, '心内科', '内分泌科', '神经内科']),  # visit_department
                random.choice([None, '初诊', '复诊']),  # visit_type
                random.choice([None, '高血压', '糖尿病', '冠心病', '脑梗塞']),  # disease_type
                record_time.strftime('%Y-%m-%d %H:%M:%S'),  # record_time
            ))
    
    for data in demo_health_data:
        # Calculate BMI
        height, weight = data[5], data[6]
        bmi = None
        if height and weight and height > 0:
            height_m = height / 100
            bmi = round(weight / (height_m ** 2), 2)
        
        db.execute('''
            INSERT INTO health_data (
                user_id, patient_id, patient_name, gender, age, height, weight,
                blood_pressure_systolic, blood_pressure_diastolic, heart_rate,
                blood_sugar, cholesterol, bmi, blood_lipid, pulse, steps,
                sleep_hours, smoking_history, drinking_history, exercise_frequency,
                allergy_history, family_history, medical_cost, recovery_score,
                doctor_id, doctor_name, visit_department, visit_type, disease_type,
                record_time
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (*data[:12], bmi, *data[13:]))
    
    # 健康报告
    demo_reports = [
        (generate_report_number(), 1, '张三', 45, 1, '王医生', '中风险', '建议低盐饮食，定期监测血压，适当运动。'),
        (generate_report_number(), 2, '李四', 32, 2, '李医生', '低风险', '各项指标基本正常，建议保持健康生活方式。'),
        (generate_report_number(), 3, '王五', 58, 1, '王医生', '高风险', '血压、血糖偏高，建议立即就医，严格控制饮食。'),
        (generate_report_number(), 4, '赵六', 28, 3, '张医生', '正常', '身体健康，各项指标正常。'),
    ]
    
    for report in demo_reports:
        db.execute('''
            INSERT INTO health_reports (report_number, user_id, user_name, age, doctor_id, doctor_name, risk_level, health_advice)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', report)
    
    # 随访计划
    demo_plans = [
        (1, '张三', '男', 45, 1, '王医生', '每周一次', '电话随访', '监测血压变化，调整用药方案。', '2024-02-01'),
        (2, '李四', '女', 32, 2, '李医生', '每月一次', '门诊随访', '复查血糖指标，评估治疗效果。', '2024-02-15'),
        (3, '王五', '男', 58, 1, '王医生', '每周两次', '电话随访', '密切监测血压血糖，及时调整药物。', '2024-01-20'),
    ]
    
    for plan in demo_plans:
        db.execute('''
            INSERT INTO follow_up_plans (user_id, user_name, gender, age, doctor_id, doctor_name, frequency, mode, content, plan_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', plan)
    
    # 公告
    demo_news = [
        ('高血压患者饮食指南', '高血压患者应该如何合理安排饮食...', '高血压患者应该遵循低盐、低脂、高钾的饮食原则...\n\n1. 每日食盐摄入量不超过6克\n2. 多吃新鲜蔬菜和水果\n3. 减少饱和脂肪酸摄入\n4. 适量摄入优质蛋白质\n5. 限制饮酒', '/newsPicture1.jpg', '健康编辑'),
        ('糖尿病日常管理要点', '糖尿病患者日常需要注意的事项...', '糖尿病患者日常管理要点：\n\n1. 定期监测血糖\n2. 按时服药\n3. 合理饮食\n4. 适量运动\n5. 定期复查\n6. 注意足部护理', '/newsPicture2.jpg', '健康编辑'),
        ('冬季心脑血管疾病预防', '冬季如何预防心脑血管疾病...', '冬季是心脑血管疾病高发期，预防措施包括：\n\n1. 注意保暖，避免受寒\n2. 控制血压，按时服药\n3. 合理饮食，低盐低脂\n4. 适量运动，避免剧烈运动\n5. 保持情绪稳定\n6. 定期体检', '/newsPicture3.jpg', '健康编辑'),
    ]
    
    for news in demo_news:
        db.execute('''
            INSERT INTO news (title, introduction, content, picture, author)
            VALUES (?, ?, ?, ?, ?)
        ''', news)
    
    # 论坛帖子
    demo_posts = [
        ('高血压患者交流群', '大家好，我是高血压患者，想和大家交流一下日常管理经验。', 1, '张三', None, None, 0, 0, '疾病交流'),
        ('糖尿病饮食分享', '分享一下我的糖尿病饮食食谱，希望对大家有帮助。', 2, '李四', None, None, 0, 0, '饮食营养'),
        ('运动降血压心得', '坚持运动3个月，血压明显下降，分享一下我的运动计划。', 3, '王五', None, None, 0, 0, '运动健身'),
    ]
    
    for post in demo_posts:
        db.execute('''
            INSERT INTO forum_posts (title, content, user_id, username, avatar, parent_id, is_top, is_anonymous, category)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', post)
    
    db.commit()
    logger.info("演示数据插入完成")

# 主函数
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='医疗健康数据分析系统')
    parser.add_argument('--mode', choices=['flask', 'streamlit', 'all'], default='all',
                       help='运行模式: flask(仅后端), streamlit(仅前端), all(全部)')
    parser.add_argument('--flask-port', type=int, default=5000, help='Flask端口')
    parser.add_argument('--streamlit-port', type=int, default=8501, help='Streamlit端口')
    
    args = parser.parse_args()
    
    if args.mode == 'flask' or args.mode == 'all':
        # 初始化数据库
        with app.app_context():
            init_db()
            insert_demo_data()
        
        logger.info(f"Flask后端启动中，端口: {args.flask_port}")
        
        if args.mode == 'all':
            # 在后台线程启动Flask
            import threading
            flask_thread = threading.Thread(target=lambda: app.run(host='0.0.0.0', port=args.flask_port, debug=False, use_reloader=False), daemon=True)
            flask_thread.start()
            logger.info(f"Flask后端已在后台启动，端口: {args.flask_port}")
        else:
            app.run(host='0.0.0.0', port=args.flask_port, debug=True)
    
    if args.mode == 'streamlit' or args.mode == 'all':
        import time
        
        if args.mode == 'all':
            time.sleep(2)  # 等待Flask启动
        
        logger.info(f"Streamlit前端启动中，端口: {args.streamlit_port}")
        
        import subprocess
        streamlit_cmd = [
            sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py',
            '--server.port', str(args.streamlit_port),
            '--server.headless', 'true',
            '--server.runOnSave', 'true',
            '--browser.gatherUsageStats', 'false'
        ]
        
        try:
            subprocess.run(streamlit_cmd)
        except KeyboardInterrupt:
            logger.info("程序已停止")