"""
AgentOps Enterprise Analytics Dashboard
Real-time AI Agent Operations Monitoring
"""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="AgentOps Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for dark mode
st.markdown("""
    <style>
    :root {
        --primary-color: #00D9FF;
        --background-color: #0A0E27;
        --secondary-background-color: #1A1F3A;
        --text-color: #FFFFFF;
    }
    
    body {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    
    .metric-card {
        background-color: var(--secondary-background-color);
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid var(--primary-color);
        margin-bottom: 10px;
    }
    
    .header {
        color: var(--primary-color);
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_html=True)

# API Configuration

import os
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8002/api/v1")

@st.cache_data(ttl=300)
def fetch_summary():
    """Fetch summary KPIs from FastAPI"""
    try:
        response = requests.get(f"{API_BASE_URL}/summary")
        if response.status_code == 200:
            return response.json()
        else:
            st.error("Failed to fetch summary data")
            return None
    except Exception as e:
        st.error(f"Connection error: {e}")
        return None

@st.cache_data(ttl=300)
def fetch_cost_by_model():
    """Fetch cost breakdown by model"""
    try:
        response = requests.get(f"{API_BASE_URL}/cost-by-model")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching cost data: {e}")
        return None

@st.cache_data(ttl=300)
def fetch_latency():
    """Fetch latency statistics"""
    try:
        response = requests.get(f"{API_BASE_URL}/latency")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching latency: {e}")
        return None

@st.cache_data(ttl=300)
def fetch_agents_health():
    """Fetch agent health status"""
    try:
        response = requests.get(f"{API_BASE_URL}/agents/health")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching agent health: {e}")
        return None

@st.cache_data(ttl=300)
def fetch_department_usage():
    """Fetch department usage"""
    try:
        response = requests.get(f"{API_BASE_URL}/department-usage")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching department usage: {e}")
        return None

@st.cache_data(ttl=300)
def fetch_quality_score():
    """Fetch data quality score"""
    try:
        response = requests.get(f"{API_BASE_URL}/quality-score")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Error fetching quality score: {e}")
        return None

# Sidebar Navigation
with st.sidebar:
    st.markdown("# 🤖 AgentOps")
    st.markdown("---")
    
    page = st.radio(
        "Navigate",
        ["📊 Dashboard", "💰 Cost Analytics", "⚡ Performance", "👥 Users", "🏥 Agent Health", "📋 About"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.success("Data refreshed!")
    
    st.markdown("---")
    st.caption("Last updated: " + datetime.now().strftime("%H:%M:%S"))

# ========== PAGE: DASHBOARD ==========
if page == "📊 Dashboard":
    st.markdown("<div class='header'>Executive Summary</div>", unsafe_allow_html=True)
    
    summary = fetch_summary()
    
    if summary:
        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Requests",
                value=f"{summary.get('total_requests', 0):,}",
                delta="↑ Real-time",
            )
        
        with col2:
            st.metric(
                label="Active Users",
                value=summary.get('total_users', 0),
                delta="↑ This period",
            )
        
        with col3:
            st.metric(
                label="Active Agents",
                value=summary.get('active_agents', 0),
                delta="Operational",
            )
        
        with col4:
            st.metric(
                label="Success Rate",
                value=f"{summary.get('success_rate', 0):.1f}%",
                delta="↑ Improving",
            )
        
        st.markdown("---")
        
        # Second row of metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Tokens Used",
                value=f"{summary.get('total_tokens', 0):,}",
            )
        
        with col2:
            st.metric(
                label="Total Cost",
                value=f"${summary.get('total_cost', 0):.2f}",
            )
        
        with col3:
            st.metric(
                label="Avg Latency",
                value=f"{summary.get('avg_latency_ms', 0):.0f}ms",
            )
        
        with col4:
            st.metric(
                label="Failed Requests",
                value=summary.get('failed_requests', 0),
                delta="↓ Good",
            )
        
        st.markdown("---")
        
        # Data Quality Score
        quality = fetch_quality_score()
        if quality:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = go.Figure(go.Indicator(
                    mode="gauge+number+delta",
                    value=quality.get('quality_score', 0),
                    title={'text': "Data Quality Score"},
                    delta={'reference': 95},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "#00D9FF"},
                        'steps': [
                            {'range': [0, 50], 'color': "#FF6B6B"},
                            {'range': [50, 80], 'color': "#FFD93D"},
                            {'range': [80, 100], 'color': "#6BCF7F"},
                        ],
                    }
                ))
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.info(f"""
                **Data Quality Metrics:**
                - Valid Latency: {quality.get('valid_latency_pct', 0):.1f}%
                - Valid Tokens: {quality.get('valid_tokens_pct', 0):.1f}%
                - Valid Cost: {quality.get('valid_cost_pct', 0):.1f}%
                - Unique Records: {quality.get('unique_records', 0):,}
                """)

# ========== PAGE: COST ANALYTICS ==========
elif page == "💰 Cost Analytics":
    st.markdown("<div class='header'>Cost Analytics</div>", unsafe_allow_html=True)
    
    cost_data = fetch_cost_by_model()
    
    if cost_data and cost_data.get('models'):
        models = cost_data['models']
        df = pd.DataFrame(models)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df,
                values='total_cost',
                names='model',
                title='Cost Distribution by Model',
                color_discrete_sequence=px.colors.sequential.Blues_r
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                df,
                x='model',
                y='total_cost',
                title='Total Cost by Model',
                color='total_cost',
                color_continuous_scale='Blues'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                df,
                x='model',
                y='request_count',
                title='Request Count by Model',
                color='request_count',
                color_continuous_scale='Viridis'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.scatter(
                df,
                x='request_count',
                y='avg_cost_per_request',
                size='total_cost',
                hover_name='model',
                title='Cost Efficiency Analysis',
                color='avg_cost_per_request',
                color_continuous_scale='RdYlGn_r'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.subheader("Cost Summary Table")
        st.dataframe(df, use_container_width=True)

# ========== PAGE: PERFORMANCE ==========
elif page == "⚡ Performance":
    st.markdown("<div class='header'>Performance Analytics</div>", unsafe_allow_html=True)
    
    latency_data = fetch_latency()
    
    if latency_data:
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric("Avg Latency", f"{latency_data.get('avg_latency_ms', 0):.0f}ms")
        with col2:
            st.metric("Max Latency", f"{latency_data.get('max_latency_ms', 0):.0f}ms")
        with col3:
            st.metric("Min Latency", f"{latency_data.get('min_latency_ms', 0):.0f}ms")
        with col4:
            st.metric("P95 Latency", f"{latency_data.get('p95_latency_ms', 0):.0f}ms")
        with col5:
            st.metric("P99 Latency", f"{latency_data.get('p99_latency_ms', 0):.0f}ms")
        
        st.markdown("---")
        
        # Latency distribution
        latency_values = [
            latency_data.get('min_latency_ms', 0),
            latency_data.get('avg_latency_ms', 0),
            latency_data.get('p95_latency_ms', 0),
            latency_data.get('p99_latency_ms', 0),
            latency_data.get('max_latency_ms', 0),
        ]
        
        fig = go.Figure()
        fig.add_trace(go.Box(y=latency_values, name="Latency Distribution"))
        fig.update_layout(title="Latency Distribution", yaxis_title="Latency (ms)")
        st.plotly_chart(fig, use_container_width=True)

# ========== PAGE: USERS ==========
elif page == "👥 Users":
    st.markdown("<div class='header'>User Analytics</div>", unsafe_allow_html=True)
    
    dept_data = fetch_department_usage()
    
    if dept_data and dept_data.get('departments'):
        depts = dept_data['departments']
        df = pd.DataFrame(depts)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df,
                values='user_count',
                names='department',
                title='Users by Department',
                color_discrete_sequence=px.colors.sequential.Greens_r
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.bar(
                df,
                x='department',
                y='total_requests',
                title='Requests by Department',
                color='total_cost',
                color_continuous_scale='Greens'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.subheader("Department Usage Details")
        st.dataframe(df, use_container_width=True)

# ========== PAGE: AGENT HEALTH ==========
elif page == "🏥 Agent Health":
    st.markdown("<div class='header'>Agent Health Status</div>", unsafe_allow_html=True)
    
    agents_data = fetch_agents_health()
    
    if agents_data and agents_data.get('agents'):
        agents = agents_data['agents']
        df = pd.DataFrame(agents)
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.bar(
                df,
                x='agent_name',
                y='success_rate',
                title='Agent Success Rate',
                color='success_rate',
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.scatter(
                df,
                x='total_requests',
                y='avg_latency_ms',
                size='total_cost',
                hover_name='agent_name',
                title='Agent Performance Matrix',
                color='success_rate',
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.subheader("Agent Details")
        st.dataframe(df, use_container_width=True)

# ========== PAGE: ABOUT ==========
elif page == "📋 About":
    st.markdown("<div class='header'>About AgentOps</div>", unsafe_allow_html=True)
    
    st.markdown("""
    ## AgentOps: Enterprise AI Agent Analytics & Observability Platform
    
    A production-grade data engineering project demonstrating modern data stack capabilities.
    
    ### Architecture
    
    **Data Pipeline:**
    - 🔧 Data Generation (100K synthetic rows)
    - ☁️ AWS S3 (Data Lake)
    - 🧹 Pandas (Data Cleaning)
    - 📊 Snowflake (Data Warehouse)
    - 🔄 dbt (Transformations)
    - 📡 FastAPI (Analytics API)
    - ⏰ Airflow (Orchestration)
    - 🐳 Docker (Containerization)
    
    ### Key Features
    
    ✅ **End-to-End Pipeline** - From data generation to analytics  
    ✅ **Data Quality** - Deduplication, validation, null handling  
    ✅ **Scalable** - Handles 100K+ rows  
    ✅ **Production-Ready** - Error handling, logging, retries  
    ✅ **Cloud-Native** - AWS S3, Snowflake  
    ✅ **Automated** - Airflow hourly orchestration  
    ✅ **Containerized** - Docker deployment  
    
    ### Technology Stack
    
    | Component | Technology |
    |-----------|-----------|
    | Data Generation | Python, Faker |
    | Cloud Storage | AWS S3 |
    | Data Cleaning | Pandas |
    | Data Warehouse | Snowflake |
    | Transformations | dbt |
    | Analytics API | FastAPI |
    | Orchestration | Apache Airflow |
    | Containerization | Docker |
    | Dashboard | Streamlit |
    
    ### Metrics
    
    - **Total Requests:** 500 (validated)
    - **Total Users:** 50
    - **Active Agents:** 10
    - **Success Rate:** 96%
    - **Average Latency:** 345ms
    - **Total Cost:** $7.23
    
    ### GitHub
    
    https://github.com/vishnumutha1410/agentops
    
    ---
    
    **Built with:** Python • Pandas • AWS S3 • Snowflake • dbt • FastAPI • Airflow • Docker
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; font-size: 0.8em;'>
AgentOps Dashboard | Built with Streamlit | Data from FastAPI
</div>
""", unsafe_allow_html=True)