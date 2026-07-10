"""
snowflake_loader.py
--------------------
Reads cleaned CSVs from S3 (processed/ folder) and bulk-loads them into
Snowflake using write_pandas, which stages the DataFrame and does a single
COPY INTO rather than row-by-row INSERTs.
"""

import os
import io
import boto3
import pandas as pd
from dotenv import load_dotenv
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

load_dotenv()

SNOWFLAKE_ACCOUNT = os.getenv("SNOWFLAKE_ACCOUNT")
SNOWFLAKE_USER = os.getenv("SNOWFLAKE_USER")
SNOWFLAKE_PASSWORD = os.getenv("SNOWFLAKE_PASSWORD")
SNOWFLAKE_WAREHOUSE = os.getenv("SNOWFLAKE_WAREHOUSE")
SNOWFLAKE_DATABASE = os.getenv("SNOWFLAKE_DATABASE")
SNOWFLAKE_SCHEMA = "RAW"

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET = os.getenv("AWS_S3_BUCKET")
AWS_REGION = os.getenv("AWS_REGION")

s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)


def read_csv_from_s3(key):
    obj = s3_client.get_object(Bucket=AWS_BUCKET, Key=key)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))


print("=" * 60)
print("SNOWFLAKE DATA LOADER (bulk load from S3 processed/)")
print("=" * 60)

print(f"\nConnecting to Snowflake...")
print(f"Account: {SNOWFLAKE_ACCOUNT}")
print(f"Database: {SNOWFLAKE_DATABASE}")

conn = snowflake.connector.connect(
    account=SNOWFLAKE_ACCOUNT,
    user=SNOWFLAKE_USER,
    password=SNOWFLAKE_PASSWORD,
    warehouse=SNOWFLAKE_WAREHOUSE,
)
cursor = conn.cursor()

cursor.execute(f"CREATE DATABASE IF NOT EXISTS {SNOWFLAKE_DATABASE}")
cursor.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")
cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_SCHEMA}")
cursor.execute(f"USE SCHEMA {SNOWFLAKE_SCHEMA}")
print(f"✓ Database/schema ready: {SNOWFLAKE_DATABASE}.{SNOWFLAKE_SCHEMA}")

print("\nReading cleaned data from S3 processed/...")
users_df = read_csv_from_s3("processed/users.csv")
agents_df = read_csv_from_s3("processed/ai_agents.csv")
prompts_df = read_csv_from_s3("processed/prompts.csv")
responses_df = read_csv_from_s3("processed/responses.csv")

# Snowflake's write_pandas expects uppercase column names by default
for df in (users_df, agents_df, prompts_df, responses_df):
    df.columns = [c.upper() for c in df.columns]

# ---------- USERS ----------
cursor.execute("""
    CREATE OR REPLACE TABLE users (
        USER_ID INT, NAME VARCHAR(255), DEPARTMENT VARCHAR(100),
        ROLE VARCHAR(100), COUNTRY VARCHAR(10), CREATED_AT TIMESTAMP
    )
""")
write_pandas(conn, users_df, "USERS")
print(f"✓ Loaded {len(users_df)} users")

# ---------- AI AGENTS ----------
cursor.execute("""
    CREATE OR REPLACE TABLE ai_agents (
        AGENT_ID INT, AGENT_NAME VARCHAR(255), TEAM VARCHAR(100),
        MODEL VARCHAR(100), VERSION VARCHAR(50), OWNER VARCHAR(255),
        STATUS VARCHAR(50)
    )
""")
write_pandas(conn, agents_df, "AI_AGENTS")
print(f"✓ Loaded {len(agents_df)} agents")

# ---------- PROMPTS ----------
cursor.execute("""
    CREATE OR REPLACE TABLE prompts (
        PROMPT_ID INT, AGENT_ID INT, USER_ID INT,
        PROMPT_TEXT VARCHAR(2000), TIMESTAMP TIMESTAMP
    )
""")
write_pandas(conn, prompts_df, "PROMPTS")
print(f"✓ Loaded {len(prompts_df)} prompts")

# ---------- RESPONSES ----------
cursor.execute("""
    CREATE OR REPLACE TABLE responses (
        RESPONSE_ID INT, PROMPT_ID INT, LATENCY_MS INT, TOKENS_USED INT,
        COMPLETION_TOKENS INT, PROMPT_TOKENS INT, COST FLOAT,
        SUCCESS BOOLEAN, ERROR_MESSAGE VARCHAR(500),
        USER_RATING FLOAT, FEEDBACK VARCHAR(500)
    )
""")
write_pandas(conn, responses_df, "RESPONSES")
print(f"✓ Loaded {len(responses_df)} responses")

# ---------- Verify ----------
print("\n" + "=" * 60)
print("DATA VERIFICATION")
print("=" * 60)
for table in ["users", "ai_agents", "prompts", "responses"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    print(f"{table}: {cursor.fetchone()[0]} rows")

print("\n✓ ALL DATA LOADED SUCCESSFULLY")
cursor.close()
conn.close()