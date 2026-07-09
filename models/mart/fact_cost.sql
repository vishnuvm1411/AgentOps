{{ config(materialized='table') }}

select
    r.response_id,
    p.agent_id,
    p.user_id,
    r.cost,
    r.tokens_used,
    p.prompt_timestamp,
    current_date() as date_key,
    current_timestamp() as dbt_loaded_at
from {{ ref('stg_responses') }} r
join {{ ref('stg_prompts') }} p on r.prompt_id = p.prompt_id
where r.cost > 0