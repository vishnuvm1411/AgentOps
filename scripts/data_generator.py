import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta
import os

fake = Faker()


# Configuration
NUM_USERS = 500          # Changed from 50
NUM_AGENTS = 50          # Changed from 10
NUM_PROMPTS = 100000     # Changed from 500
OUTPUT_DIR = "data/raw"

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ========== 1. Generate Users ==========
print("Generating users...")
departments = ["Engineering", "Sales", "HR", "Finance", "Marketing", "Support"]
roles = ["Manager", "Engineer", "Analyst", "Specialist", "Lead", "Intern"]

users = []
for i in range(1, NUM_USERS + 1):
    users.append({
        "user_id": i,
        "name": fake.name(),
        "department": random.choice(departments),
        "role": random.choice(roles),
        "country": fake.country_code(),
        "created_at": fake.date_time_between(start_date="-2y", end_date="now")
    })

users_df = pd.DataFrame(users)
users_df.to_csv(f"{OUTPUT_DIR}/users.csv", index=False)
print(f"✓ Generated {len(users_df)} users")

# ========== 2. Generate AI Agents ==========
print("Generating AI agents...")
models = ["gpt-4", "gpt-4-turbo", "claude-3-opus", "claude-3-sonnet", "gemini-pro"]
agent_names = [
    "customer-support-bot",
    "code-gen-agent",
    "hr-assistant",
    "sales-email-generator",
    "finance-analyzer",
    "knowledge-search-bot",
    "bug-fixer-bot",
    "content-creator",
    "qa-assistant",
    "compliance-checker"
]

agents = []
for i, name in enumerate(agent_names[:NUM_AGENTS], start=101):
    agents.append({
        "agent_id": i,
        "agent_name": name,
        "team": random.choice(["Engineering", "Sales", "Support", "Product"]),
        "model": random.choice(models),
        "version": random.choice(["v1.0", "v1.1", "v2.0", "v2.1"]),
        "owner": random.choice(users_df["name"].values),
        "status": random.choice(["active", "inactive", "maintenance"])
    })

agents_df = pd.DataFrame(agents)
agents_df.to_csv(f"{OUTPUT_DIR}/ai_agents.csv", index=False)
print(f"✓ Generated {len(agents_df)} agents")

# ========== 3. Generate Prompts ==========
print("Generating prompts...")
prompt_templates = [
    "How do I {}?",
    "Can you help me with {}?",
    "What is the best way to {}?",
    "Generate a {} for me",
    "Explain {} in simple terms",
    "Fix this {} issue",
    "Write code for {}",
]

prompt_topics = [
    "reset my password",
    "debug this error",
    "generate a sales email",
    "understand this policy",
    "optimize this query",
    "create a marketing campaign",
    "analyze this data",
    "improve this process",
]

prompts = []
base_time = datetime.now() - timedelta(days=30)

for i in range(1, NUM_PROMPTS + 1):
    prompts.append({
        "prompt_id": i,
        "agent_id": random.choice(agents_df["agent_id"].values),
        "user_id": random.choice(users_df["user_id"].values),
        "prompt_text": random.choice(prompt_templates).format(random.choice(prompt_topics)),
        "timestamp": base_time + timedelta(hours=random.randint(0, 720))
    })

prompts_df = pd.DataFrame(prompts)
prompts_df.to_csv(f"{OUTPUT_DIR}/prompts.csv", index=False)
print(f"✓ Generated {len(prompts_df)} prompts")

# ========== 4. Generate Responses ==========
print("Generating responses...")
responses = []

for idx, prompt in prompts_df.iterrows():
    # Realistic latency: most responses 200-500ms, some fast (100ms), some slow (1000ms)
    latency = random.choice(
        [random.randint(100, 150)] * 10 +  # 10x more likely to be fast
        [random.randint(200, 500)] * 50 +  # mostly in this range
        [random.randint(500, 1000)] * 5    # occasionally slow
    )
    
    # Success rate: 95% success, 5% failure
    success = random.random() > 0.05
    
    # Tokens: varies by model
    prompt_tokens = random.randint(50, 150)
    completion_tokens = random.randint(100, 300) if success else 10
    total_tokens = prompt_tokens + completion_tokens
    
    # Cost: $0.03 per 1K input tokens, $0.06 per 1K output tokens
    cost = (prompt_tokens * 0.00003) + (completion_tokens * 0.00006)
    
    error_msg = None
    rating = None
    feedback = None
    
    if not success:
        error_msg = random.choice([
            "Rate limit exceeded",
            "API timeout",
            "Invalid request format",
            "Model overloaded"
        ])
    else:
        rating = random.choice([1, 2, 3, 4, 4, 4, 5, 5, 5, 5])  # More 4s and 5s
        feedback = random.choice([
            "Great response!",
            "Helpful",
            "Could be clearer",
            "Exactly what I needed",
            "Good but incomplete",
            None
        ])
    
    responses.append({
        "response_id": idx + 1,
        "prompt_id": prompt["prompt_id"],
        "latency_ms": latency,
        "tokens_used": total_tokens,
        "completion_tokens": completion_tokens,
        "prompt_tokens": prompt_tokens,
        "cost": round(cost, 6),
        "success": success,
        "error_message": error_msg,
        "user_rating": rating,
        "feedback": feedback
    })

responses_df = pd.DataFrame(responses)
responses_df.to_csv(f"{OUTPUT_DIR}/responses.csv", index=False)
print(f"✓ Generated {len(responses_df)} responses")

# ========== Summary ==========
print("\n" + "="*50)
print("DATA GENERATION COMPLETE")
print("="*50)
print(f"Users:     {len(users_df)} rows")
print(f"Agents:    {len(agents_df)} rows")
print(f"Prompts:   {len(prompts_df)} rows")
print(f"Responses: {len(responses_df)} rows")
print(f"\nFiles saved to: {OUTPUT_DIR}/")
print("="*50)

# Show sample data
print("\nSample Users:")
print(users_df.head(3))
print("\nSample Responses:")
print(responses_df.head(3))