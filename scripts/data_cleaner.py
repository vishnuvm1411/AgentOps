"""
data_cleaner.py
---------------
Reads raw CSVs from S3 (raw/ folder), applies data quality checks with
Pandas, and writes the cleaned result back to S3 (processed/ folder).

Cleaning steps:
  1. Drop exact duplicate rows
  2. Drop rows with nulls in critical fields
  3. Validate numeric fields (latency, tokens, cost must be non-negative)
  4. Remove orphaned records (foreign keys that don't exist in parent tables)
"""

import os
import io
import boto3
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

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
    """Download a CSV from S3 and load it into a DataFrame."""
    obj = s3_client.get_object(Bucket=AWS_BUCKET, Key=key)
    return pd.read_csv(io.BytesIO(obj["Body"].read()))


def write_csv_to_s3(df, key):
    """Write a DataFrame to S3 as CSV."""
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    s3_client.put_object(Bucket=AWS_BUCKET, Key=key, Body=buffer.getvalue())


def clean_users(df):
    before = len(df)
    df = df.drop_duplicates(subset=["user_id"])
    df = df.dropna(subset=["user_id", "name", "department"])
    print(f"  users: {before} -> {len(df)} rows")
    return df


def clean_agents(df):
    before = len(df)
    df = df.drop_duplicates(subset=["agent_id"])
    df = df.dropna(subset=["agent_id", "agent_name", "model"])
    print(f"  agents: {before} -> {len(df)} rows")
    return df


def clean_prompts(df, valid_user_ids, valid_agent_ids):
    before = len(df)
    df = df.drop_duplicates(subset=["prompt_id"])
    df = df.dropna(subset=["prompt_id", "user_id", "agent_id", "prompt_text"])
    # Remove orphaned prompts: user_id or agent_id that doesn't exist upstream
    df = df[df["user_id"].isin(valid_user_ids)]
    df = df[df["agent_id"].isin(valid_agent_ids)]
    print(f"  prompts: {before} -> {len(df)} rows")
    return df


def clean_responses(df, valid_prompt_ids):
    before = len(df)
    df = df.drop_duplicates(subset=["response_id"])
    df = df.dropna(subset=["response_id", "prompt_id", "latency_ms", "tokens_used", "cost"])
    # Remove orphaned responses: prompt_id that doesn't exist upstream
    df = df[df["prompt_id"].isin(valid_prompt_ids)]
    # Validate numeric fields are non-negative
    df = df[(df["latency_ms"] > 0) & (df["tokens_used"] > 0) & (df["cost"] >= 0)]
    print(f"  responses: {before} -> {len(df)} rows")
    return df


def main():
    print("=" * 60)
    print("DATA CLEANING PIPELINE (Pandas)")
    print("=" * 60)

    print("\nReading raw data from S3...")
    users = read_csv_from_s3("raw/users.csv")
    agents = read_csv_from_s3("raw/ai_agents.csv")
    prompts = read_csv_from_s3("raw/prompts.csv")
    responses = read_csv_from_s3("raw/responses.csv")

    print(f"\nRaw row counts:")
    print(f"  users: {len(users)}, agents: {len(agents)}, "
          f"prompts: {len(prompts)}, responses: {len(responses)}")

    print("\nCleaning...")
    users_clean = clean_users(users)
    agents_clean = clean_agents(agents)
    prompts_clean = clean_prompts(
        prompts,
        valid_user_ids=set(users_clean["user_id"]),
        valid_agent_ids=set(agents_clean["agent_id"]),
    )
    responses_clean = clean_responses(
        responses,
        valid_prompt_ids=set(prompts_clean["prompt_id"]),
    )

    print("\nWriting cleaned data back to S3 (processed/)...")
    write_csv_to_s3(users_clean, "processed/users.csv")
    write_csv_to_s3(agents_clean, "processed/ai_agents.csv")
    write_csv_to_s3(prompts_clean, "processed/prompts.csv")
    write_csv_to_s3(responses_clean, "processed/responses.csv")

    print("\n" + "=" * 60)
    print("CLEANING COMPLETE")
    print("=" * 60)
    print(f"Final row counts:")
    print(f"  users:     {len(users_clean)}")
    print(f"  agents:    {len(agents_clean)}")
    print(f"  prompts:   {len(prompts_clean)}")
    print(f"  responses: {len(responses_clean)}")
    print(f"\nLocation: s3://{AWS_BUCKET}/processed/")
    print("=" * 60)


if __name__ == "__main__":
    main()