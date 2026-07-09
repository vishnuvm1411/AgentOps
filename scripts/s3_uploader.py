import os
import boto3
from dotenv import load_dotenv

# Load AWS credentials from .env
load_dotenv()

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET = os.getenv("AWS_S3_BUCKET")
AWS_REGION = os.getenv("AWS_REGION")

# Create S3 client
s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

print("="*60)
print("UPLOADING DATA TO AWS S3")
print("="*60)

# Upload all CSV files to S3
raw_data_dir = "data/raw"
files_to_upload = [
    "users.csv",
    "ai_agents.csv",
    "prompts.csv",
    "responses.csv"
]

for filename in files_to_upload:
    file_path = os.path.join(raw_data_dir, filename)
    
    if os.path.exists(file_path):
        print(f"\nUploading {filename}...")
        try:
            s3_client.upload_file(
                file_path,
                AWS_BUCKET,
                f"raw/{filename}"  # Stores as raw/users.csv, raw/prompts.csv, etc.
            )
            print(f"✓ {filename} uploaded successfully")
        except Exception as e:
            print(f"✗ Error uploading {filename}: {e}")
    else:
        print(f"✗ {filename} not found in {raw_data_dir}")

print("\n" + "="*60)
print("✓ ALL FILES UPLOADED TO S3")
print("="*60)
print(f"Bucket: {AWS_BUCKET}")
print(f"Location: s3://{AWS_BUCKET}/raw/")
print("="*60)