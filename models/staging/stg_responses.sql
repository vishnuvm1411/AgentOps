{{ config(materialized='view') }}

select
    response_id,
    prompt_id,
    latency_ms,
    tokens_used,
    completion_tokens,
    prompt_tokens,
    cost,
    success,
    error_message,
    user_rating,
    feedback,
    current_timestamp() as dbt_loaded_at
from {{ source('raw', 'responses') }}
where response_id is not null