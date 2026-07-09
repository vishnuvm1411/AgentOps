{{ config(materialized='view') }}

select
    prompt_id,
    agent_id,
    user_id,
    prompt_text,
    timestamp as prompt_timestamp,
    current_timestamp() as dbt_loaded_at
from {{ source('raw', 'prompts') }}
where prompt_id is not null