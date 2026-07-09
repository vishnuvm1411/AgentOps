{{ config(materialized='view') }}

select
    agent_id,
    agent_name,
    team,
    model,
    version,
    owner,
    status,
    current_timestamp() as dbt_loaded_at
from {{ source('raw', 'ai_agents') }}
where agent_id is not null