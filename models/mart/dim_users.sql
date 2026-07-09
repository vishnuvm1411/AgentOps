{{ config(materialized='table') }}

select
    user_id,
    name,
    department,
    role,
    country,
    created_at,
    current_timestamp() as dbt_loaded_at
from {{ ref('stg_users') }}