{{ config(materialized='table') }}

select
    r.response_id as request_id,
    p.prompt_id,
    p.agent_id,
    p.user_id,
    r.latency_ms,
    r.tokens_used,
    r.completion_tokens,
    r.prompt_tokens,
    r.cost,
    r.success,
    r.error_message,
    r.user_rating,
    p.prompt_timestamp,
    current_timestamp() as dbt_loaded_at
from {{ ref('stg_responses') }} r
join {{ ref('stg_prompts') }} p on r.prompt_id = p.prompt_id