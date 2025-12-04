with source as (
    select * from {{ source('logistics', 'orders') }}
),

renamed as (
    select
        order_id,
        user_id,
        order_date,
        total_weight_kg,
        status
    from source
    -- 🎓 Data Quality Rule: Filter out bad data (negative weights)
    where total_weight_kg > 0
)

select * from renamed
