"""
AgentOps Main Pipeline DAG
Orchestrates the entire data engineering pipeline
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# Default arguments
default_args = {
    'owner': 'data-engineering',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2026, 7, 9),
    'email_on_failure': False,
}

# Define DAG
dag = DAG(
    'agentops_pipeline',
    default_args=default_args,
    description='AgentOps: AI Agent Analytics Pipeline',
    schedule_interval='@hourly',
    catchup=False,
)

# Task 1: Generate data
task_generate_data = BashOperator(
    task_id='generate_synthetic_data',
    bash_command='python scripts/data_generator.py',
    dag=dag,
)

# Task 2: Upload to S3
task_upload_s3 = BashOperator(
    task_id='upload_to_s3',
    bash_command='python scripts/s3_uploader.py',
    dag=dag,
)

# Task 3: Clean data
task_clean_data = BashOperator(
    task_id='clean_data_pandas',
    bash_command='python scripts/data_cleaner.py',
    dag=dag,
)

# Task 4: Load to Snowflake
task_load_snowflake = BashOperator(
    task_id='load_snowflake',
    bash_command='python scripts/snowflake_loader.py',
    dag=dag,
)

# Task 5: dbt run
task_dbt_run = BashOperator(
    task_id='dbt_run',
    bash_command='cd agentops_dbt && dbt run',
    dag=dag,
)

# Task 6: dbt test
task_dbt_test = BashOperator(
    task_id='dbt_test',
    bash_command='cd agentops_dbt && dbt test',
    dag=dag,
)

# Dependencies
task_generate_data >> task_upload_s3 >> task_clean_data >> task_load_snowflake >> task_dbt_run >> task_dbt_test