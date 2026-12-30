select user_id, name from {{ source('logistics', 'users') }}
