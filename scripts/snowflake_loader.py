import os
import pandas as pd
from dotenv import load_dotenv
import snowflake.connector

# Load credentials from .env file
load_dotenv()

SNOWFLAKE_ACCOUNT = "pwbuivi-sj09851"
SNOWFLAKE_USER = "Vvm"
SNOWFLAKE_PASSWORD = "***REMOVED***$$"
SNOWFLAKE_WAREHOUSE = "COMPUTE_WH"
SNOWFLAKE_DATABASE = "AGENTOPS_DB"
SNOWFLAKE_SCHEMA = "RAW"

print(f"Connecting to Snowflake...")
print(f"Account: {SNOWFLAKE_ACCOUNT}")
print(f"User: {SNOWFLAKE_USER}")
print(f"Database: {SNOWFLAKE_DATABASE}")

# Connection details
try:
    conn = snowflake.connector.connect(
        account=SNOWFLAKE_ACCOUNT,
        user=SNOWFLAKE_USER,
        password=SNOWFLAKE_PASSWORD,
        warehouse=SNOWFLAKE_WAREHOUSE
    )
    print("✓ Connected to Snowflake")
except Exception as e:
    print(f"✗ Connection failed: {e}")
    exit(1)

cursor = conn.cursor()

print("="*60)
print("SNOWFLAKE DATA LOADER")
print("="*60)

# Create database if it doesn't exist
print(f"\nCreating database {SNOWFLAKE_DATABASE}...")
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {SNOWFLAKE_DATABASE}")
cursor.execute(f"USE DATABASE {SNOWFLAKE_DATABASE}")
print(f"✓ Database {SNOWFLAKE_DATABASE} ready")

# Create schema
print(f"\nCreating schema {SNOWFLAKE_SCHEMA}...")
cursor.execute(f"CREATE SCHEMA IF NOT EXISTS {SNOWFLAKE_SCHEMA}")
cursor.execute(f"USE SCHEMA {SNOWFLAKE_SCHEMA}")
print(f"✓ Schema {SNOWFLAKE_SCHEMA} ready")

# ========== Load Users Table ==========
print("\nLoading users.csv...")
users_df = pd.read_csv("data/raw/users.csv")

# Create table
cursor.execute("""
    CREATE OR REPLACE TABLE users (
        user_id INT,
        name VARCHAR(255),
        department VARCHAR(100),
        role VARCHAR(100),
        country VARCHAR(10),
        created_at TIMESTAMP
    )
""")

# Insert data
for idx, row in users_df.iterrows():
    cursor.execute(
        f"""
        INSERT INTO users VALUES (
            {row['user_id']},
            '{row['name']}',
            '{row['department']}',
            '{row['role']}',
            '{row['country']}',
            '{row['created_at']}'
        )
        """
    )

print(f"✓ Loaded {len(users_df)} users")

# ========== Load AI Agents Table ==========
print("\nLoading ai_agents.csv...")
agents_df = pd.read_csv("data/raw/ai_agents.csv")

cursor.execute("""
    CREATE OR REPLACE TABLE ai_agents (
        agent_id INT,
        agent_name VARCHAR(255),
        team VARCHAR(100),
        model VARCHAR(100),
        version VARCHAR(50),
        owner VARCHAR(255),
        status VARCHAR(50)
    )
""")

for idx, row in agents_df.iterrows():
    cursor.execute(
        f"""
        INSERT INTO ai_agents VALUES (
            {row['agent_id']},
            '{row['agent_name']}',
            '{row['team']}',
            '{row['model']}',
            '{row['version']}',
            '{row['owner']}',
            '{row['status']}'
        )
        """
    )

print(f"✓ Loaded {len(agents_df)} agents")

# ========== Load Prompts Table ==========
print("\nLoading prompts.csv...")
prompts_df = pd.read_csv("data/raw/prompts.csv")

cursor.execute("""
    CREATE OR REPLACE TABLE prompts (
        prompt_id INT,
        agent_id INT,
        user_id INT,
        prompt_text VARCHAR(2000),
        timestamp TIMESTAMP
    )
""")

for idx, row in prompts_df.iterrows():
    prompt_text = row['prompt_text'].replace("'", "''")  # Escape quotes
    cursor.execute(
        f"""
        INSERT INTO prompts VALUES (
            {row['prompt_id']},
            {row['agent_id']},
            {row['user_id']},
            '{prompt_text}',
            '{row['timestamp']}'
        )
        """
    )

print(f"✓ Loaded {len(prompts_df)} prompts")

# ========== Load Responses Table ==========
print("\nLoading responses.csv...")
responses_df = pd.read_csv("data/raw/responses.csv")

cursor.execute("""
    CREATE OR REPLACE TABLE responses (
        response_id INT,
        prompt_id INT,
        latency_ms INT,
        tokens_used INT,
        completion_tokens INT,
        prompt_tokens INT,
        cost DECIMAL(10, 6),
        success BOOLEAN,
        error_message VARCHAR(500),
        user_rating FLOAT,
        feedback VARCHAR(500)
    )
""")

for idx, row in responses_df.iterrows():
    error_msg = str(row['error_message']) if pd.notna(row['error_message']) else None
    feedback = str(row['feedback']) if pd.notna(row['feedback']) else None
    
    cursor.execute(
        f"""
        INSERT INTO responses VALUES (
            {row['response_id']},
            {row['prompt_id']},
            {row['latency_ms']},
            {row['tokens_used']},
            {row['completion_tokens']},
            {row['prompt_tokens']},
            {row['cost']},
            {str(row['success']).lower()},
            {f"'{error_msg}'" if error_msg else 'NULL'},
            {row['user_rating'] if pd.notna(row['user_rating']) else 'NULL'},
            {f"'{feedback}'" if feedback else 'NULL'}
        )
        """
    )

print(f"✓ Loaded {len(responses_df)} responses")

# ========== Verify Data ==========
print("\n" + "="*60)
print("DATA VERIFICATION")
print("="*60)

cursor.execute("SELECT COUNT(*) FROM users")
user_count = cursor.fetchone()[0]
print(f"Users in Snowflake: {user_count}")

cursor.execute("SELECT COUNT(*) FROM ai_agents")
agent_count = cursor.fetchone()[0]
print(f"Agents in Snowflake: {agent_count}")

cursor.execute("SELECT COUNT(*) FROM prompts")
prompt_count = cursor.fetchone()[0]
print(f"Prompts in Snowflake: {prompt_count}")

cursor.execute("SELECT COUNT(*) FROM responses")
response_count = cursor.fetchone()[0]
print(f"Responses in Snowflake: {response_count}")

print("\n" + "="*60)
print("✓ ALL DATA LOADED SUCCESSFULLY")
print("="*60)

cursor.close()
conn.close()