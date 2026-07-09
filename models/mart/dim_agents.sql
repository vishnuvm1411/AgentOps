{{ config(materialized='table') }}

select
    agent_id,
    agent_name,
    team,
    model,
    version,
    owner,
    status,
    current_timestamp() as dbt_loaded_at
from {{ ref('stg_agents') }}