{{ config(materialized='view') }}

select
    user_id,
    name,
    department,
    role,
    country,
    created_at,
    current_timestamp() as dbt_loaded_at
from {{ source('raw', 'users') }}
where user_id is not null