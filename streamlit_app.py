#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医疗健康数据分析系统 - Streamlit前端
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import json

# 配置
API_BASE_URL = "http://localhost:5000/api"

# 页面配置
st.set_page_config(
    page_title="医疗健康数据分析系统",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
    .warning-message {
        color: #ffc107;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# 初始化session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'role' not in st.session_state:
    st.session_state.role = None
if 'token' not in st.session_state:
    st.session_state.token = None

def make_api_request(endpoint, method="GET", data=None, params=None):
    """发送API请求"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        
        if method == "GET":
            response = requests.get(url, params=params, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        elif method == "PUT":
            response = requests.put(url, json=data, timeout=10)
        elif method == "DELETE":
            response = requests.delete(url, timeout=10)
        else:
            return None
        
        return response.json()
    except requests.exceptions.ConnectionError:
        st.error("无法连接到后端服务，请确保Flask后端正在运行")
        return None
    except Exception as e:
        st.error(f"请求失败: {str(e)}")
        return None

def login_page():
    """登录页面"""
    st.markdown('<h1 class="main-header">🏥 医疗健康数据分析系统</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### 用户登录")
        
        login_type = st.radio("登录类型", ["用户登录", "医生登录"], horizontal=True)
        
        with st.form("login_form"):
            username = st.text_input("用户名", placeholder="请输入用户名")
            password = st.text_input("密码", type="password", placeholder="请输入密码")
            
            submitted = st.form_submit_button("登录", use_container_width=True)
            
            if submitted:
                if not username or not password:
                    st.error("请输入用户名和密码")
                    return
                
                if login_type == "用户登录":
                    endpoint = "/auth/login"
                else:
                    endpoint = "/doctor/login"
                
                data = {"username": username, "password": password}
                response = make_api_request(endpoint, method="POST", data=data)
                
                if response and response.get('code') == 200:
                    user_data = response.get('data', {})
                    st.session_state.user_id = user_data.get('user_id') or user_data.get('doctor_id')
                    st.session_state.username = user_data.get('username')
                    st.session_state.role = 'doctor' if login_type == "医生登录" else user_data.get('role', 'user')
                    st.success("登录成功！")
                    st.rerun()
                else:
                    error_msg = response.get('message', '登录失败') if response else '请求失败'
                    st.error(error_msg)
        
        st.markdown("---")
        st.markdown("### 演示账号")
        st.markdown("""
        - **管理员**: admin / admin123
        - **用户**: zhangsan / 123456
        - **医生**: doctor1 / 123456
        """)

def register_page():
    """注册页面"""
    st.markdown('<h1 class="main-header">🏥 用户注册</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("register_form"):
            st.markdown("### 填写注册信息")
            
            username = st.text_input("用户名*", placeholder="请输入用户名")
            password = st.text_input("密码*", type="password", placeholder="请输入密码")
            confirm_password = st.text_input("确认密码*", type="password", placeholder="请再次输入密码")
            
            realname = st.text_input("真实姓名", placeholder="请输入真实姓名")
            phone = st.text_input("手机号码", placeholder="请输入手机号码")
            email = st.text_input("邮箱", placeholder="请输入邮箱")
            
            col_left, col_right = st.columns(2)
            with col_left:
                gender = st.selectbox("性别", ["男", "女"])
            with col_right:
                age = st.number_input("年龄", min_value=1, max_value=120, value=30)
            
            submitted = st.form_submit_button("注册", use_container_width=True)
            
            if submitted:
                if not username or not password:
                    st.error("用户名和密码为必填项")
                    return
                
                if password != confirm_password:
                    st.error("两次输入的密码不一致")
                    return
                
                data = {
                    "username": username,
                    "password": password,
                    "realname": realname,
                    "phone": phone,
                    "email": email,
                    "gender": gender,
                    "age": age
                }
                
                response = make_api_request("/auth/register", method="POST", data=data)
                
                if response and response.get('code') == 200:
                    st.success("注册成功！请登录")
                    st.balloons()
                else:
                    error_msg = response.get('message', '注册失败') if response else '请求失败'
                    st.error(error_msg)

def dashboard_page():
    """仪表板页面"""
    st.markdown('<h1 class="main-header">📊 健康数据仪表板</h1>', unsafe_allow_html=True)
    
    # 获取统计数据
    stats_response = make_api_request("/analytics/statistics")
    
    if stats_response and stats_response.get('code') == 200:
        stats = stats_response.get('data', {})
        
        # 显示统计卡片
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("总用户数", stats.get('total_users', 0))
        
        with col2:
            st.metric("活跃用户", stats.get('active_users', 0))
        
        with col3:
            st.metric("医生数量", stats.get('total_doctors', 0))
        
        with col4:
            st.metric("健康记录", stats.get('total_records', 0))
        
        st.markdown("---")
        
        # 风险分布图表
        st.markdown("### 风险等级分布")
        risk_data = stats.get('risk_distribution', [])
        
        if risk_data:
            df_risk = pd.DataFrame(risk_data)
            
            col_left, col_right = st.columns(2)
            
            with col_left:
                fig_pie = px.pie(df_risk, values='count', names='risk_level', 
                               title='健康风险分布',
                               color_discrete_map={'正常': '#28a745', '低风险': '#17a2b8', 
                                                  '中风险': '#ffc107', '高风险': '#dc3545'})
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col_right:
                fig_bar = px.bar(df_risk, x='risk_level', y='count',
                               title='各风险等级人数',
                               color='risk_level',
                               color_discrete_map={'正常': '#28a745', '低风险': '#17a2b8', 
                                                  '中风险': '#ffc107', '高风险': '#dc3545'})
                st.plotly_chart(fig_bar, use_container_width=True)
    
    # 获取用户健康概览
    if st.session_state.user_id:
        st.markdown("### 个人健康概览")
        
        overview_response = make_api_request("/visualization/health-overview", 
                                           params={"user_id": st.session_state.user_id})
        
        if overview_response and overview_response.get('code') == 200:
            overview = overview_response.get('data', {})
            
            latest = overview.get('latest')
            averages = overview.get('averages')
            
            if latest:
                col1, col2, col3, col4, col5 = st.columns(5)
                
                with col1:
                    st.metric("收缩压", f"{latest.get('blood_pressure_systolic', 'N/A')} mmHg")
                
                with col2:
                    st.metric("舒张压", f"{latest.get('blood_pressure_diastolic', 'N/A')} mmHg")
                
                with col3:
                    st.metric("血糖", f"{latest.get('blood_sugar', 'N/A')} mmol/L")
                
                with col4:
                    st.metric("心率", f"{latest.get('heart_rate', 'N/A')} 次/分")
                
                with col5:
                    bmi = latest.get('bmi')
                    bmi_status = ""
                    if bmi:
                        if bmi < 18.5:
                            bmi_status = " (偏瘦)"
                        elif bmi < 25:
                            bmi_status = " (正常)"
                        elif bmi < 30:
                            bmi_status = " (超重)"
                        else:
                            bmi_status = " (肥胖)"
                    st.metric("BMI", f"{bmi}{bmi_status}" if bmi else "N/A")
            
            # 健康趋势图
            history = overview.get('history', [])
            if history:
                st.markdown("### 健康趋势")
                df_history = pd.DataFrame(history)
                
                if not df_history.empty:
                    # 血压趋势
                    fig_bp = make_subplots(specs=[[{"secondary_y": True}]])
                    
                    fig_bp.add_trace(
                        go.Scatter(x=df_history['date'], y=df_history['blood_pressure_systolic'],
                                 name='收缩压', line=dict(color='red')),
                        secondary_y=False
                    )
                    
                    fig_bp.add_trace(
                        go.Scatter(x=df_history['date'], y=df_history['blood_pressure_diastolic'],
                                 name='舒张压', line=dict(color='blue')),
                        secondary_y=True
                    )
                    
                    fig_bp.update_layout(title='血压趋势', xaxis_title='日期', yaxis_title='收缩压 (mmHg)')
                    fig_bp.update_yaxes(title_text='舒张压 (mmHg)', secondary_y=True)
                    
                    st.plotly_chart(fig_bp, use_container_width=True)
                    
                    # 其他指标趋势
                    col_left, col_right = st.columns(2)
                    
                    with col_left:
                        fig_sugar = px.line(df_history, x='date', y='blood_sugar',
                                          title='血糖趋势', labels={'blood_sugar': '血糖 (mmol/L)'})
                        st.plotly_chart(fig_sugar, use_container_width=True)
                    
                    with col_right:
                        fig_hr = px.line(df_history, x='date', y='heart_rate',
                                       title='心率趋势', labels={'heart_rate': '心率 (次/分)'})
                        st.plotly_chart(fig_hr, use_container_width=True)

def health_data_page():
    """健康数据页面"""
    st.markdown('<h1 class="main-header">📋 健康数据管理</h1>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["数据列表", "添加数据", "数据分析"])
    
    with tab1:
        st.markdown("### 健康数据列表")
        
        # 获取数据
        params = {"page": 1, "page_size": 50}
        if st.session_state.role != 'admin':
            params["user_id"] = st.session_state.user_id
        
        response = make_api_request("/health-data", params=params)
        
        if response and response.get('code') == 200:
            data = response.get('data', {})
            records = data.get('list', [])
            
            if records:
                df = pd.DataFrame(records)
                
                # 显示数据表格
                st.dataframe(df[['id', 'patient_name', 'gender', 'age', 'blood_pressure_systolic', 
                               'blood_pressure_diastolic', 'blood_sugar', 'heart_rate', 'bmi', 'record_time']],
                            use_container_width=True)
                
                # 数据统计
                st.markdown("### 数据统计")
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("记录总数", len(records))
                
                with col2:
                    avg_bp = df['blood_pressure_systolic'].mean()
                    st.metric("平均收缩压", f"{avg_bp:.1f} mmHg" if pd.notna(avg_bp) else "N/A")
                
                with col3:
                    avg_sugar = df['blood_sugar'].mean()
                    st.metric("平均血糖", f"{avg_sugar:.1f} mmol/L" if pd.notna(avg_sugar) else "N/A")
                
                with col4:
                    avg_hr = df['heart_rate'].mean()
                    st.metric("平均心率", f"{avg_hr:.1f} 次/分" if pd.notna(avg_hr) else "N/A")
            else:
                st.info("暂无健康数据")
        else:
            st.error("获取数据失败")
    
    with tab2:
        st.markdown("### 添加健康数据")
        
        with st.form("health_data_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                patient_name = st.text_input("患者姓名")
                gender = st.selectbox("性别", ["男", "女"])
                age = st.number_input("年龄", min_value=1, max_value=120, value=30)
                height = st.number_input("身高 (cm)", min_value=100.0, max_value=250.0, value=170.0)
                weight = st.number_input("体重 (kg)", min_value=30.0, max_value=200.0, value=70.0)
                blood_pressure_systolic = st.number_input("收缩压 (mmHg)", min_value=50, max_value=300, value=120)
                blood_pressure_diastolic = st.number_input("舒张压 (mmHg)", min_value=30, max_value=200, value=80)
            
            with col2:
                heart_rate = st.number_input("心率 (次/分)", min_value=30, max_value=200, value=75)
                blood_sugar = st.number_input("血糖 (mmol/L)", min_value=1.0, max_value=30.0, value=5.5)
                cholesterol = st.number_input("胆固醇 (mg/dL)", min_value=50, max_value=500, value=200)
                sleep_hours = st.number_input("睡眠时长 (小时)", min_value=0.0, max_value=24.0, value=7.0)
                steps = st.number_input("步数", min_value=0, max_value=100000, value=8000)
                smoking_history = st.selectbox("吸烟史", ["否", "是"])
                drinking_history = st.selectbox("饮酒史", ["否", "是"])
            
            col3, col4 = st.columns(2)
            
            with col3:
                exercise_frequency = st.selectbox("运动频率", ["从不", "偶尔", "经常", "每天"])
                allergy_history = st.text_input("过敏史", value="无")
                family_history = st.text_input("家族病史", value="无")
            
            with col4:
                visit_department = st.text_input("就诊科室")
                visit_type = st.selectbox("就诊类型", ["初诊", "复诊"])
                disease_type = st.text_input("疾病类型")
            
            submitted = st.form_submit_button("保存数据", use_container_width=True)
            
            if submitted:
                # 计算BMI
                if height and weight and height > 0:
                    height_m = height / 100
                    bmi = round(weight / (height_m ** 2), 2)
                else:
                    bmi = None
                
                data = {
                    "user_id": st.session_state.user_id,
                    "patient_name": patient_name,
                    "gender": gender,
                    "age": age,
                    "height": height,
                    "weight": weight,
                    "blood_pressure_systolic": blood_pressure_systolic,
                    "blood_pressure_diastolic": blood_pressure_diastolic,
                    "heart_rate": heart_rate,
                    "blood_sugar": blood_sugar,
                    "cholesterol": cholesterol,
                    "bmi": bmi,
                    "sleep_hours": sleep_hours,
                    "steps": steps,
                    "smoking_history": smoking_history,
                    "drinking_history": drinking_history,
                    "exercise_frequency": exercise_frequency,
                    "allergy_history": allergy_history,
                    "family_history": family_history,
                    "visit_department": visit_department,
                    "visit_type": visit_type,
                    "disease_type": disease_type
                }
                
                response = make_api_request("/health-data", method="POST", data=data)
                
                if response and response.get('code') == 200:
                    st.success("数据保存成功！")
                    st.balloons()
                else:
                    error_msg = response.get('message', '保存失败') if response else '请求失败'
                    st.error(error_msg)
    
    with tab3:
        st.markdown("### 健康数据分析")
        
        # 获取用户健康趋势
        if st.session_state.user_id:
            days = st.slider("分析天数", 7, 90, 30)
            
            response = make_api_request("/analytics/health-trends", 
                                       params={"user_id": st.session_state.user_id, "days": days})
            
            if response and response.get('code') == 200:
                trends = response.get('data', [])
                
                if trends:
                    df_trends = pd.DataFrame(trends)
                    
                    # 血压趋势
                    st.markdown("#### 血压趋势分析")
                    fig_bp = go.Figure()
                    fig_bp.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['avg_systolic'],
                                              name='平均收缩压', line=dict(color='red', width=2)))
                    fig_bp.add_trace(go.Scatter(x=df_trends['date'], y=df_trends['avg_diastolic'],
                                              name='平均舒张压', line=dict(color='blue', width=2)))
                    
                    # 添加正常范围
                    fig_bp.add_hline(y=140, line_dash="dash", line_color="red", 
                                    annotation_text="收缩压上限", opacity=0.5)
                    fig_bp.add_hline(y=90, line_dash="dash", line_color="blue", 
                                    annotation_text="舒张压上限", opacity=0.5)
                    
                    fig_bp.update_layout(title=f'最近{days}天血压趋势',
                                       xaxis_title='日期',
                                       yaxis_title='血压 (mmHg)')
                    st.plotly_chart(fig_bp, use_container_width=True)
                    
                    # 其他指标趋势
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        fig_sugar = px.line(df_trends, x='date', y='avg_blood_sugar',
                                          title='血糖趋势', labels={'avg_blood_sugar': '血糖 (mmol/L)'})
                        fig_sugar.add_hline(y=6.1, line_dash="dash", line_color="red",
                                           annotation_text="空腹血糖上限", opacity=0.5)
                        st.plotly_chart(fig_sugar, use_container_width=True)
                    
                    with col2:
                        fig_hr = px.line(df_trends, x='date', y='avg_heart_rate',
                                       title='心率趋势', labels={'avg_heart_rate': '心率 (次/分)'})
                        fig_hr.add_hline(y=100, line_dash="dash", line_color="red",
                                        annotation_text="心率上限", opacity=0.5)
                        fig_hr.add_hline(y=60, line_dash="dash", line_color="blue",
                                        annotation_text="心率下限", opacity=0.5)
                        st.plotly_chart(fig_hr, use_container_width=True)
                    
                    # 数据统计
                    st.markdown("#### 数据统计")
                    stats_data = {
                        '指标': ['收缩压', '舒张压', '血糖', '心率', 'BMI'],
                        '平均值': [
                            df_trends['avg_systolic'].mean(),
                            df_trends['avg_diastolic'].mean(),
                            df_trends['avg_blood_sugar'].mean(),
                            df_trends['avg_heart_rate'].mean(),
                            df_trends['avg_bmi'].mean()
                        ],
                        '最大值': [
                            df_trends['avg_systolic'].max(),
                            df_trends['avg_diastolic'].max(),
                            df_trends['avg_blood_sugar'].max(),
                            df_trends['avg_heart_rate'].max(),
                            df_trends['avg_bmi'].max()
                        ],
                        '最小值': [
                            df_trends['avg_systolic'].min(),
                            df_trends['avg_diastolic'].min(),
                            df_trends['avg_blood_sugar'].min(),
                            df_trends['avg_heart_rate'].min(),
                            df_trends['avg_bmi'].min()
                        ]
                    }
                    
                    df_stats = pd.DataFrame(stats_data)
                    st.dataframe(df_stats.round(2), use_container_width=True)
                else:
                    st.info("暂无历史数据")
            else:
                st.error("获取趋势数据失败")

def health_reports_page():
    """健康报告页面"""
    st.markdown('<h1 class="main-header">📄 健康报告</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["报告列表", "生成报告"])
    
    with tab1:
        st.markdown("### 健康报告列表")
        
        params = {"page": 1, "page_size": 50}
        if st.session_state.role != 'admin':
            params["user_id"] = st.session_state.user_id
        
        response = make_api_request("/health-reports", params=params)
        
        if response and response.get('code') == 200:
            data = response.get('data', {})
            reports = data.get('list', [])
            
            if reports:
                for report in reports:
                    with st.expander(f"报告编号: {report.get('report_number', 'N/A')} - {report.get('risk_level', 'N/A')}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**患者**: {report.get('user_name', 'N/A')}")
                            st.write(f"**年龄**: {report.get('age', 'N/A')}")
                            st.write(f"**医生**: {report.get('doctor_name', 'N/A')}")
                            st.write(f"**报告时间**: {report.get('created_at', 'N/A')}")
                        
                        with col2:
                            risk_level = report.get('risk_level', 'N/A')
                            if risk_level == '高风险':
                                st.error(f"风险等级: {risk_level}")
                            elif risk_level == '中风险':
                                st.warning(f"风险等级: {risk_level}")
                            elif risk_level == '低风险':
                                st.info(f"风险等级: {risk_level}")
                            else:
                                st.success(f"风险等级: {risk_level}")
                        
                        st.markdown("**健康建议**:")
                        st.write(report.get('health_advice', 'N/A'))
            else:
                st.info("暂无健康报告")
        else:
            st.error("获取报告失败")
    
    with tab2:
        st.markdown("### 生成健康报告")
        
        if st.session_state.user_id:
            with st.form("generate_report"):
                st.markdown("系统将根据您的健康数据自动生成报告")
                
                # 获取用户信息
                user_info_response = make_api_request("/auth/user")
                user_info = user_info_response.get('data', {}) if user_info_response else {}
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**用户**: {user_info.get('realname', st.session_state.username)}")
                    st.write(f"**年龄**: {user_info.get('age', 'N/A')}")
                
                with col2:
                    st.write(f"**用户ID**: {st.session_state.user_id}")
                
                submitted = st.form_submit_button("生成报告", use_container_width=True)
                
                if submitted:
                    data = {
                        "user_id": st.session_state.user_id,
                        "user_name": user_info.get('realname', st.session_state.username),
                        "age": user_info.get('age')
                    }
                    
                    response = make_api_request("/health-reports", method="POST", data=data)
                    
                    if response and response.get('code') == 200:
                        st.success(f"报告生成成功！报告编号: {response.get('data', {}).get('report_number', 'N/A')}")
                        st.balloons()
                    else:
                        error_msg = response.get('message', '生成失败') if response else '请求失败'
                        st.error(error_msg)

def follow_up_plans_page():
    """随访计划页面"""
    st.markdown('<h1 class="main-header">📅 随访计划</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["计划列表", "创建计划"])
    
    with tab1:
        st.markdown("### 随访计划列表")
        
        params = {"page": 1, "page_size": 50}
        if st.session_state.role != 'admin':
            params["user_id"] = st.session_state.user_id
        
        response = make_api_request("/follow-up-plans", params=params)
        
        if response and response.get('code') == 200:
            data = response.get('data', {})
            plans = data.get('list', [])
            
            if plans:
                for plan in plans:
                    with st.expander(f"计划: {plan.get('user_name', 'N/A')} - {plan.get('plan_date', 'N/A')}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**患者**: {plan.get('user_name', 'N/A')}")
                            st.write(f"**性别**: {plan.get('gender', 'N/A')}")
                            st.write(f"**年龄**: {plan.get('age', 'N/A')}")
                            st.write(f"**医生**: {plan.get('doctor_name', 'N/A')}")
                        
                        with col2:
                            st.write(f"**随访频次**: {plan.get('frequency', 'N/A')}")
                            st.write(f"**随访模式**: {plan.get('mode', 'N/A')}")
                            st.write(f"**计划时间**: {plan.get('plan_date', 'N/A')}")
                            st.write(f"**状态**: {plan.get('status', 'N/A')}")
                        
                        st.markdown("**随访内容**:")
                        st.write(plan.get('content', 'N/A'))
            else:
                st.info("暂无随访计划")
        else:
            st.error("获取计划失败")
    
    with tab2:
        st.markdown("### 创建随访计划")
        
        with st.form("create_plan"):
            col1, col2 = st.columns(2)
            
            with col1:
                user_id = st.number_input("用户ID", min_value=1, value=st.session_state.user_id or 1)
                user_name = st.text_input("用户姓名")
                gender = st.selectbox("性别", ["男", "女"])
                age = st.number_input("年龄", min_value=1, max_value=120, value=30)
            
            with col2:
                doctor_id = st.number_input("医生ID", min_value=1, value=1)
                doctor_name = st.text_input("医生姓名")
                frequency = st.selectbox("随访频次", ["每日", "每周一次", "每周两次", "每月一次", "每月两次"])
                mode = st.selectbox("随访模式", ["电话随访", "门诊随访", "视频随访", "上门随访"])
            
            content = st.text_area("随访内容", placeholder="请输入随访内容")
            plan_date = st.date_input("计划时间")
            
            submitted = st.form_submit_button("创建计划", use_container_width=True)
            
            if submitted:
                data = {
                    "user_id": user_id,
                    "user_name": user_name,
                    "gender": gender,
                    "age": age,
                    "doctor_id": doctor_id,
                    "doctor_name": doctor_name,
                    "frequency": frequency,
                    "mode": mode,
                    "content": content,
                    "plan_date": plan_date.strftime('%Y-%m-%d')
                }
                
                response = make_api_request("/follow-up-plans", method="POST", data=data)
                
                if response and response.get('code') == 200:
                    st.success("随访计划创建成功！")
                    st.balloons()
                else:
                    error_msg = response.get('message', '创建失败') if response else '请求失败'
                    st.error(error_msg)

def news_page():
    """公告页面"""
    st.markdown('<h1 class="main-header">📢 公告中心</h1>', unsafe_allow_html=True)
    
    response = make_api_request("/news", params={"page": 1, "page_size": 20})
    
    if response and response.get('code') == 200:
        data = response.get('data', {})
        news_list = data.get('list', [])
        
        if news_list:
            for news in news_list:
                with st.expander(f"{news.get('title', 'N/A')} - {news.get('created_at', 'N/A')[:10]}"):
                    st.markdown(f"**作者**: {news.get('author', '管理员')}")
                    st.markdown(f"**浏览量**: {news.get('view_count', 0)}")
                    st.markdown("---")
                    st.markdown(news.get('content', 'N/A'))
        else:
            st.info("暂无公告")
    else:
        st.error("获取公告失败")

def forum_page():
    """论坛页面"""
    st.markdown('<h1 class="main-header">💬 健康论坛</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["帖子列表", "发布帖子"])
    
    with tab1:
        st.markdown("### 帖子列表")
        
        response = make_api_request("/forum/posts", params={"page": 1, "page_size": 20})
        
        if response and response.get('code') == 200:
            data = response.get('data', {})
            posts = data.get('list', [])
            
            if posts:
                for post in posts:
                    with st.expander(f"{post.get('title', 'N/A')} - {post.get('username', '匿名')}"):
                        st.markdown(f"**分类**: {post.get('category', 'N/A')}")
                        st.markdown(f"**发布时间**: {post.get('created_at', 'N/A')}")
                        st.markdown(f"**浏览**: {post.get('view_count', 0)} | **点赞**: {post.get('like_count', 0)}")
                        st.markdown("---")
                        st.markdown(post.get('content', 'N/A'))
            else:
                st.info("暂无帖子")
        else:
            st.error("获取帖子失败")
    
    with tab2:
        st.markdown("### 发布帖子")
        
        if not st.session_state.user_id:
            st.warning("请先登录")
        else:
            with st.form("create_post"):
                title = st.text_input("帖子标题", placeholder="请输入标题")
                content = st.text_area("帖子内容", placeholder="请输入内容")
                category = st.selectbox("分类", ["疾病交流", "饮食营养", "运动健身", "心理健康", "其他"])
                is_anonymous = st.checkbox("匿名发布")
                
                submitted = st.form_submit_button("发布", use_container_width=True)
                
                if submitted:
                    if not title or not content:
                        st.error("标题和内容不能为空")
                    else:
                        data = {
                            "title": title,
                            "content": content,
                            "category": category,
                            "is_anonymous": 1 if is_anonymous else 0
                        }
                        
                        response = make_api_request("/forum/posts", method="POST", data=data)
                        
                        if response and response.get('code') == 200:
                            st.success("帖子发布成功！")
                            st.balloons()
                        else:
                            error_msg = response.get('message', '发布失败') if response else '请求失败'
                            st.error(error_msg)

def ai_assistant_page():
    """AI助手页面"""
    st.markdown('<h1 class="main-header">🤖 AI健康助手</h1>', unsafe_allow_html=True)
    
    # 初始化聊天历史
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # 显示聊天历史
    for message in st.session_state.chat_history:
        if message['role'] == 'user':
            st.markdown(f"**你**: {message['content']}")
        else:
            st.markdown(f"**AI助手**: {message['content']}")
        st.markdown("---")
    
    # 输入框
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input("请输入您的健康问题:", placeholder="例如：高血压患者应该注意什么？")
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submitted = st.form_submit_button("发送", use_container_width=True)
        with col2:
            if st.form_submit_button("清空聊天", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
        
        if submitted and user_input:
            # 添加用户消息到历史
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            
            # 发送到API
            if st.session_state.user_id:
                response = make_api_request("/chat/send", method="POST", 
                                          data={"message": user_input})
                
                if response and response.get('code') == 200:
                    reply = response.get('data', {}).get('reply', '抱歉，我暂时无法回答这个问题。')
                    st.session_state.chat_history.append({"role": "assistant", "content": reply})
                else:
                    st.session_state.chat_history.append({"role": "assistant", "content": "抱歉，服务暂时不可用。"})
            else:
                # 离线模式
                ai_reply = generate_offline_reply(user_input)
                st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})
            
            st.rerun()
    
    # 常见问题
    st.markdown("---")
    st.markdown("### 💡 常见问题")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("高血压患者饮食建议"):
            st.session_state.chat_history.append({"role": "user", "content": "高血压患者饮食建议"})
            st.session_state.chat_history.append({"role": "assistant", "content": "高血压患者饮食建议：\n1. 低盐饮食，每日食盐不超过6克\n2. 多吃新鲜蔬菜水果\n3. 减少饱和脂肪摄入\n4. 适量摄入优质蛋白质\n5. 限制饮酒"})
            st.rerun()
    
    with col2:
        if st.button("糖尿病日常管理"):
            st.session_state.chat_history.append({"role": "user", "content": "糖尿病日常管理"})
            st.session_state.chat_history.append({"role": "assistant", "content": "糖尿病日常管理：\n1. 定期监测血糖\n2. 按时服药\n3. 合理饮食，控制糖分摄入\n4. 适量运动\n5. 定期复查\n6. 注意足部护理"})
            st.rerun()
    
    with col3:
        if st.button("健康运动建议"):
            st.session_state.chat_history.append({"role": "user", "content": "健康运动建议"})
            st.session_state.chat_history.append({"role": "assistant", "content": "健康运动建议：\n1. 每周至少150分钟中等强度有氧运动\n2. 运动前热身，运动后拉伸\n3. 选择适合自己的运动方式\n4. 循序渐进，避免过度运动\n5. 运动时注意补充水分"})
            st.rerun()

def generate_offline_reply(message: str) -> str:
    """离线AI回复"""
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

def data_export_page():
    """数据导出页面"""
    st.markdown('<h1 class="main-header">📤 数据导出</h1>', unsafe_allow_html=True)
    
    st.markdown("### 导出健康数据")
    
    col1, col2 = st.columns(2)
    
    with col1:
        export_format = st.selectbox("导出格式", ["CSV", "JSON"])
    
    with col2:
        if st.button("导出数据", use_container_width=True):
            if not st.session_state.user_id:
                st.warning("请先登录")
            else:
                format_type = export_format.lower()
                
                response = make_api_request("/export/health-data", 
                                          params={"user_id": st.session_state.user_id, "format": format_type})
                
                if response and response.get('code') == 200:
                    data = response.get('data', '')
                    filename = response.get('filename', 'health_data.csv')
                    
                    st.download_button(
                        label=f"下载{export_format}文件",
                        data=data,
                        file_name=filename,
                        mime='text/csv' if format_type == 'csv' else 'application/json'
                    )
                    st.success("数据导出成功！")
                else:
                    error_msg = response.get('message', '导出失败') if response else '请求失败'
                    st.error(error_msg)
    
    st.markdown("---")
    st.markdown("### 数据说明")
    st.markdown("""
    **导出内容包括**:
    - 患者基本信息（姓名、性别、年龄等）
    - 健康指标（血压、血糖、心率、BMI等）
    - 生活习惯（吸烟、饮酒、运动、睡眠等）
    - 医疗信息（就诊科室、疾病类型等）
    - 记录时间
    
    **注意**:
    - 只能导出自己的健康数据
    - CSV格式可用Excel打开
    - JSON格式可用于数据分析
    """)

def settings_page():
    """设置页面"""
    st.markdown('<h1 class="main-header">⚙️ 系统设置</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["个人信息", "系统信息"])
    
    with tab1:
        st.markdown("### 个人信息")
        
        if st.session_state.user_id:
            response = make_api_request("/auth/user")
            
            if response and response.get('code') == 200:
                user_info = response.get('data', {})
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**用户名**: {user_info.get('username', 'N/A')}")
                    st.write(f"**角色**: {user_info.get('role', 'N/A')}")
                    st.write(f"**注册时间**: {user_info.get('created_at', 'N/A')}")
                
                with col2:
                    st.write(f"**真实姓名**: {user_info.get('realname', 'N/A')}")
                    st.write(f"**手机号码**: {user_info.get('phone', 'N/A')}")
                    st.write(f"**邮箱**: {user_info.get('email', 'N/A')}")
        else:
            st.warning("请先登录")
    
    with tab2:
        st.markdown("### 系统信息")
        
        st.write(f"**系统版本**: 1.0.0")
        st.write(f"**数据库**: SQLite")
        st.write(f"**后端框架**: Flask")
        st.write(f"**前端框架**: Streamlit")
        st.write(f"**当前时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        st.markdown("---")
        st.markdown("### 系统统计")
        
        stats_response = make_api_request("/analytics/statistics")
        
        if stats_response and stats_response.get('code') == 200:
            stats = stats_response.get('data', {})
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("用户总数", stats.get('total_users', 0))
                st.metric("医生总数", stats.get('total_doctors', 0))
            
            with col2:
                st.metric("健康记录", stats.get('total_records', 0))
                st.metric("健康报告", stats.get('total_reports', 0))
            
            with col3:
                st.metric("活跃用户", stats.get('active_users', 0))

def main():
    """主函数"""
    # 侧边栏导航
    with st.sidebar:
        st.markdown("## 🏥 医疗健康数据分析系统")
        st.markdown("---")
        
        if st.session_state.user_id:
            st.markdown(f"### 👤 {st.session_state.username}")
            st.markdown(f"**角色**: {st.session_state.role}")
            st.markdown("---")
            
            # 导航菜单
            page = st.radio("导航", [
                "📊 仪表板",
                "📋 健康数据",
                "📄 健康报告",
                "📅 随访计划",
                "📢 公告中心",
                "💬 健康论坛",
                "🤖 AI助手",
                "📤 数据导出",
                "⚙️ 设置"
            ])
            
            st.markdown("---")
            
            if st.button("退出登录", use_container_width=True):
                st.session_state.user_id = None
                st.session_state.username = None
                st.session_state.role = None
                st.session_state.token = None
                st.session_state.chat_history = []
                st.rerun()
        else:
            page = st.radio("导航", ["🔑 登录", "📝 注册"])
    
    # 页面路由
    if st.session_state.user_id is None:
        if page == "📝 注册":
            register_page()
        else:
            login_page()
    else:
        if page == "📊 仪表板":
            dashboard_page()
        elif page == "📋 健康数据":
            health_data_page()
        elif page == "📄 健康报告":
            health_reports_page()
        elif page == "📅 随访计划":
            follow_up_plans_page()
        elif page == "📢 公告中心":
            news_page()
        elif page == "💬 健康论坛":
            forum_page()
        elif page == "🤖 AI助手":
            ai_assistant_page()
        elif page == "📤 数据导出":
            data_export_page()
        elif page == "⚙️ 设置":
            settings_page()

if __name__ == "__main__":
    main()