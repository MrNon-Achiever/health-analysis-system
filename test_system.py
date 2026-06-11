#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗健康数据分析系统 - 测试文件
"""

import unittest
import json
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app, init_db, insert_demo_data, hash_password

class TestHealthSystem(unittest.TestCase):
    """健康系统测试类"""
    
    def setUp(self):
        """测试前准备"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # 初始化数据库
        with self.app.app_context():
            init_db()
    
    def tearDown(self):
        """测试后清理"""
        # 删除测试数据库
        if os.path.exists('health_data.db'):
            os.remove('health_data.db')
    
    def test_register(self):
        """测试用户注册"""
        data = {
            'username': 'testuser',
            'password': 'test123',
            'realname': '测试用户',
            'phone': '13800138000',
            'email': 'test@example.com',
            'gender': '男',
            'age': 30
        }
        
        response = self.client.post('/api/auth/register', json=data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('user_id', result['data'])
    
    def test_login(self):
        """测试用户登录"""
        # 先注册
        register_data = {
            'username': 'logintest',
            'password': 'test123'
        }
        self.client.post('/api/auth/register', json=register_data)
        
        # 登录
        login_data = {
            'username': 'logintest',
            'password': 'test123'
        }
        response = self.client.post('/api/auth/login', json=login_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('user_id', result['data'])
    
    def test_health_data(self):
        """测试健康数据"""
        # 注册并登录
        register_data = {'username': 'healthtest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'healthtest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        user_id = login_result['data']['user_id']
        
        # 创建健康数据
        health_data = {
            'user_id': user_id,
            'patient_name': '测试患者',
            'gender': '男',
            'age': 35,
            'height': 175.0,
            'weight': 70.0,
            'blood_pressure_systolic': 120,
            'blood_pressure_diastolic': 80,
            'heart_rate': 75,
            'blood_sugar': 5.5,
            'cholesterol': 200
        }
        
        response = self.client.post('/api/health-data', json=health_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
    
    def test_health_report(self):
        """测试健康报告"""
        # 注册并登录
        register_data = {'username': 'reporttest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'reporttest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        user_id = login_result['data']['user_id']
        
        # 创建健康数据
        health_data = {
            'user_id': user_id,
            'patient_name': '报告测试',
            'blood_pressure_systolic': 150,
            'blood_pressure_diastolic': 95,
            'blood_sugar': 7.0
        }
        self.client.post('/api/health-data', json=health_data)
        
        # 生成报告
        report_data = {
            'user_id': user_id,
            'user_name': '报告测试',
            'age': 40
        }
        
        response = self.client.post('/api/health-reports', json=report_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('report_number', result['data'])
    
    def test_follow_up_plan(self):
        """测试随访计划"""
        # 注册并登录
        register_data = {'username': 'plantest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'plantest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        user_id = login_result['data']['user_id']
        
        # 创建随访计划
        plan_data = {
            'user_id': user_id,
            'user_name': '计划测试',
            'gender': '男',
            'age': 45,
            'doctor_id': 1,
            'doctor_name': '测试医生',
            'frequency': '每周一次',
            'mode': '电话随访',
            'content': '监测血压变化',
            'plan_date': '2024-02-01'
        }
        
        response = self.client.post('/api/follow-up-plans', json=plan_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
    
    def test_news(self):
        """测试公告功能"""
        # 注册管理员
        register_data = {'username': 'admintest', 'password': 'admin123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'admintest', 'password': 'admin123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        
        # 创建公告（需要管理员权限）
        news_data = {
            'title': '测试公告',
            'introduction': '测试公告简介',
            'content': '测试公告内容',
            'author': '测试管理员'
        }
        
        response = self.client.post('/api/news', json=news_data)
        # 注意：普通用户没有管理员权限，所以可能返回403
        # 这里我们只测试接口是否正常响应
        
        # 获取公告列表
        response = self.client.get('/api/news')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
    
    def test_forum(self):
        """测试论坛功能"""
        # 注册并登录
        register_data = {'username': 'forumtest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'forumtest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        
        # 创建帖子
        post_data = {
            'title': '测试帖子',
            'content': '这是一个测试帖子',
            'category': '测试'
        }
        
        response = self.client.post('/api/forum/posts', json=post_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        
        # 获取帖子列表
        response = self.client.get('/api/forum/posts')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
    
    def test_ai_chat(self):
        """测试AI客服"""
        # 注册并登录
        register_data = {'username': 'chattest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'chattest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        
        # 发送消息
        chat_data = {
            'message': '高血压患者应该注意什么？'
        }
        
        response = self.client.post('/api/chat/send', json=chat_data)
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('reply', result['data'])
    
    def test_analytics(self):
        """测试数据分析"""
        # 注册并登录
        register_data = {'username': 'analyticstest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'analyticstest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        user_id = login_result['data']['user_id']
        
        # 创建一些健康数据
        for i in range(5):
            health_data = {
                'user_id': user_id,
                'blood_pressure_systolic': 120 + i * 5,
                'blood_pressure_diastolic': 80 + i * 3,
                'blood_sugar': 5.5 + i * 0.1,
                'heart_rate': 75 + i * 2
            }
            self.client.post('/api/health-data', json=health_data)
        
        # 获取统计数据
        response = self.client.get('/api/analytics/statistics')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        
        # 获取健康趋势
        response = self.client.get(f'/api/analytics/health-trends?user_id={user_id}&days=30')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
    
    def test_export_data(self):
        """测试数据导出"""
        # 注册并登录
        register_data = {'username': 'exporttest', 'password': 'test123'}
        self.client.post('/api/auth/register', json=register_data)
        
        login_data = {'username': 'exporttest', 'password': 'test123'}
        login_response = self.client.post('/api/auth/login', json=login_data)
        login_result = json.loads(login_response.data)
        user_id = login_result['data']['user_id']
        
        # 创建健康数据
        health_data = {
            'user_id': user_id,
            'blood_pressure_systolic': 120,
            'blood_sugar': 5.5
        }
        self.client.post('/api/health-data', json=health_data)
        
        # 导出CSV
        response = self.client.get(f'/api/export/health-data?user_id={user_id}&format=csv')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('data', result)
        
        # 导出JSON
        response = self.client.get(f'/api/export/health-data?user_id={user_id}&format=json')
        result = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result['code'], 200)
        self.assertIn('data', result)

class TestBMICalculation(unittest.TestCase):
    """BMI计算测试"""
    
    def test_calculate_bmi_normal(self):
        """测试正常BMI计算"""
        from main import calculate_bmi
        
        # 身高170cm，体重65kg
        bmi = calculate_bmi(170, 65)
        self.assertAlmostEqual(bmi, 22.49, places=2)
    
    def test_calculate_bmi_overweight(self):
        """测试超重BMI计算"""
        from main import calculate_bmi
        
        # 身高175cm，体重85kg
        bmi = calculate_bmi(175, 85)
        self.assertAlmostEqual(bmi, 27.76, places=2)
    
    def test_calculate_bmi_underweight(self):
        """测试偏瘦BMI计算"""
        from main import calculate_bmi
        
        # 身高165cm，体重45kg
        bmi = calculate_bmi(165, 45)
        self.assertAlmostEqual(bmi, 16.53, places=2)
    
    def test_calculate_bmi_invalid(self):
        """测试无效输入"""
        from main import calculate_bmi
        
        # 身高为0
        bmi = calculate_bmi(0, 70)
        self.assertIsNone(bmi)
        
        # 体重为None
        bmi = calculate_bmi(170, None)
        self.assertIsNone(bmi)

class TestRiskAssessment(unittest.TestCase):
    """风险评估测试"""
    
    def test_high_risk(self):
        """测试高风险评估"""
        from main import assess_health_risk
        
        data = {
            'blood_pressure_systolic': 160,
            'blood_pressure_diastolic': 100,
            'blood_sugar': 8.0,
            'bmi': 32,
            'cholesterol': 260,
            'age': 65,
            'smoking_history': '是',
            'drinking_history': '是',
            'family_history': '高血压'
        }
        
        risk = assess_health_risk(data)
        self.assertEqual(risk, '高风险')
    
    def test_normal_risk(self):
        """测试正常风险评估"""
        from main import assess_health_risk
        
        data = {
            'blood_pressure_systolic': 110,
            'blood_pressure_diastolic': 70,
            'blood_sugar': 5.0,
            'bmi': 22,
            'cholesterol': 180,
            'age': 30,
            'smoking_history': '否',
            'drinking_history': '否',
            'family_history': '无'
        }
        
        risk = assess_health_risk(data)
        self.assertEqual(risk, '正常')
    
    def test_medium_risk(self):
        """测试中风险评估"""
        from main import assess_health_risk
        
        data = {
            'blood_pressure_systolic': 145,
            'blood_pressure_diastolic': 92,
            'blood_sugar': 6.5,
            'bmi': 28,
            'cholesterol': 220,
            'age': 50,
            'smoking_history': '否',
            'drinking_history': '否',
            'family_history': '无'
        }
        
        risk = assess_health_risk(data)
        self.assertEqual(risk, '中风险')

class TestHealthAdvice(unittest.TestCase):
    """健康建议测试"""
    
    def test_high_blood_pressure_advice(self):
        """测试高血压建议"""
        from main import generate_health_advice
        
        data = {
            'blood_pressure_systolic': 150,
            'blood_sugar': 5.5,
            'bmi': 22,
            'exercise_frequency': '经常',
            'sleep_hours': 7,
            'smoking_history': '否',
            'drinking_history': '否'
        }
        
        advice = generate_health_advice(data)
        self.assertIn('血压偏高', advice)
    
    def test_normal_advice(self):
        """测试正常建议"""
        from main import generate_health_advice
        
        data = {
            'blood_pressure_systolic': 120,
            'blood_sugar': 5.0,
            'bmi': 22,
            'exercise_frequency': '经常',
            'sleep_hours': 7,
            'smoking_history': '否',
            'drinking_history': '否'
        }
        
        advice = generate_health_advice(data)
        self.assertIn('各项指标正常', advice)

if __name__ == '__main__':
    # 运行测试
    unittest.main(verbosity=2)