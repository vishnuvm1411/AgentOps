"""
AgentOps FastAPI Analytics Server
Main application entry point
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import snowflake.connector
import os
import logging

# Load environment variables manually from .env file
def load_env():
    if os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    key, value = line.strip().split("=", 1)
                    os.environ[key] = value
    print(f"✓ .env loaded. Account: {os.getenv('SNOWFLAKE_ACCOUNT')}")

load_env()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="AgentOps Analytics API",
    description="Enterprise AI Agent Analytics & Observability Platform",
    version="1.0.0"
)

# Add CORS middleware (allow Streamlit to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== DATABASE CONNECTION ==========
def get_snowflake_connection():
    """Create Snowflake connection"""
    try:
        conn = snowflake.connector.connect(
            account=os.getenv("SNOWFLAKE_ACCOUNT"),
            user=os.getenv("SNOWFLAKE_USER"),
            password=os.getenv("SNOWFLAKE_PASSWORD"),
            warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
            database=os.getenv("SNOWFLAKE_DATABASE"),
            schema="ANALYTICS"
        )
        return conn
    except Exception as e:
        logger.error(f"Snowflake connection failed: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed")

# ========== HEALTH CHECK ==========
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AgentOps Analytics API",
        "version": "1.0.0"
    }

# ========== SUMMARY ANALYTICS ==========
@app.get("/api/v1/summary")
async def get_summary():
    """
    Get executive summary KPIs
    Returns: total requests, users, agents, tokens, cost, latency, success rate
    """
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        # Query Snowflake fact tables
        cursor.execute("""
            SELECT
                COUNT(DISTINCT request_id) as total_requests,
                COUNT(DISTINCT user_id) as total_users,
                COUNT(DISTINCT agent_id) as active_agents,
                SUM(tokens_used) as total_tokens,
                SUM(cost) as total_cost,
                ROUND(AVG(latency_ms), 2) as avg_latency,
                ROUND(SUM(CASE WHEN success = TRUE THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate,
                COUNT(CASE WHEN success = FALSE THEN 1 END) as failed_requests
            FROM fact_requests
        """)
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return {
            "total_requests": result[0] or 0,
            "total_users": result[1] or 0,
            "active_agents": result[2] or 0,
            "total_tokens": result[3] or 0,
            "total_cost": round(result[4] or 0, 2),
            "avg_latency_ms": result[5] or 0,
            "success_rate": result[6] or 0,
            "failed_requests": result[7] or 0
        }
    except Exception as e:
        logger.error(f"Error fetching summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== COST ANALYTICS ==========
@app.get("/api/v1/cost-by-model")
async def get_cost_by_model():
    """Cost breakdown by AI model"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT
                da.model,
                ROUND(SUM(fc.cost), 2) as total_cost,
                COUNT(*) as request_count,
                ROUND(AVG(fc.cost), 2) as avg_cost_per_request
            FROM fact_cost fc
            JOIN dim_agents da ON fc.agent_id = da.agent_id
            GROUP BY da.model
            ORDER BY total_cost DESC
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "models": [
                {
                    "model": row[0],
                    "total_cost": row[1],
                    "request_count": row[2],
                    "avg_cost_per_request": row[3]
                }
                for row in results
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching cost by model: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/cost-by-department")
async def get_cost_by_department():
    """Cost breakdown by department"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT
                du.department,
                ROUND(SUM(fc.cost), 2) as total_cost,
                COUNT(*) as request_count,
                ROUND(AVG(fc.cost), 2) as avg_cost_per_request
            FROM fact_cost fc
            JOIN dim_users du ON fc.user_id = du.user_id
            GROUP BY du.department
            ORDER BY total_cost DESC
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "departments": [
                {
                    "department": row[0],
                    "total_cost": row[1],
                    "request_count": row[2],
                    "avg_cost_per_request": row[3]
                }
                for row in results
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching cost by department: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== PERFORMANCE ANALYTICS ==========
@app.get("/api/v1/latency")
async def get_latency_stats():
    """Latency and performance metrics"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT
                ROUND(AVG(latency_ms), 2) as avg_latency,
                ROUND(MAX(latency_ms), 2) as max_latency,
                ROUND(MIN(latency_ms), 2) as min_latency,
                ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latency_ms), 2) as p95_latency,
                ROUND(PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY latency_ms), 2) as p99_latency
            FROM fact_requests
        """)
        
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return {
            "avg_latency_ms": result[0] or 0,
            "max_latency_ms": result[1] or 0,
            "min_latency_ms": result[2] or 0,
            "p95_latency_ms": result[3] or 0,
            "p99_latency_ms": result[4] or 0
        }
    except Exception as e:
        logger.error(f"Error fetching latency stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/agents/health")
async def get_agent_health():
    """Agent health status and metrics"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT
                da.agent_id,
                da.agent_name,
                da.model,
                COUNT(*) as total_requests,
                ROUND(SUM(CASE WHEN fr.success = TRUE THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate,
                ROUND(AVG(fr.latency_ms), 2) as avg_latency,
                ROUND(SUM(fr.cost), 2) as total_cost,
                da.status
            FROM dim_agents da
            LEFT JOIN fact_requests fr ON da.agent_id = fr.agent_id
            GROUP BY da.agent_id, da.agent_name, da.model, da.status
            ORDER BY total_requests DESC
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "agents": [
                {
                    "agent_id": row[0],
                    "agent_name": row[1],
                    "model": row[2],
                    "total_requests": row[3],
                    "success_rate": row[4],
                    "avg_latency_ms": row[5],
                    "total_cost": row[6],
                    "status": row[7]
                }
                for row in results
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching agent health: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== USER ANALYTICS ==========
@app.get("/api/v1/department-usage")
async def get_department_usage():
    """Department usage analytics"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT
                du.department,
                COUNT(DISTINCT du.user_id) as user_count,
                COUNT(*) as total_requests,
                ROUND(SUM(fr.cost), 2) as total_cost,
                ROUND(AVG(fr.latency_ms), 2) as avg_latency
            FROM dim_users du
            LEFT JOIN fact_requests fr ON du.user_id = fr.user_id
            GROUP BY du.department
            ORDER BY total_requests DESC
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "departments": [
                {
                    "department": row[0],
                    "user_count": row[1],
                    "total_requests": row[2],
                    "total_cost": row[3],
                    "avg_latency_ms": row[4]
                }
                for row in results
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching department usage: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== DATA QUALITY ==========
@app.get("/api/v1/quality-score")
async def get_quality_score():
    """Data quality metrics"""
    try:
        conn = get_snowflake_connection()
        cursor = conn.cursor()
        
        # Calculate quality metrics
        cursor.execute("""
            SELECT
                COUNT(*) as total_records,
                COUNT(CASE WHEN latency_ms > 0 THEN 1 END) as valid_latency,
                COUNT(CASE WHEN tokens_used > 0 THEN 1 END) as valid_tokens,
                COUNT(CASE WHEN cost >= 0 THEN 1 END) as valid_cost,
                COUNT(DISTINCT request_id) as unique_records
            FROM fact_requests
        """)
        
        result = cursor.fetchone()
        total = result[0] or 1
        
        quality_score = round(
            ((result[1] + result[2] + result[3] + result[4]) / (4 * total)) * 100,
            2
        )
        
        cursor.close()
        conn.close()
        
        return {
            "quality_score": quality_score,
            "total_records": total,
            "valid_latency_pct": round((result[1] / total) * 100, 2),
            "valid_tokens_pct": round((result[2] / total) * 100, 2),
            "valid_cost_pct": round((result[3] / total) * 100, 2),
            "unique_records": result[4]
        }
    except Exception as e:
        logger.error(f"Error fetching quality score: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== ROOT ENDPOINT ==========
@app.get("/")
async def root():
    """API root endpoint with documentation"""
    return {
        "message": "AgentOps Analytics API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "summary": "/api/v1/summary",
            "cost_by_model": "/api/v1/cost-by-model",
            "cost_by_department": "/api/v1/cost-by-department",
            "latency": "/api/v1/latency",
            "agent_health": "/api/v1/agents/health",
            "department_usage": "/api/v1/department-usage",
            "quality_score": "/api/v1/quality-score"
        }
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8002))
    uvicorn.run(app, host="0.0.0.0", port=port)