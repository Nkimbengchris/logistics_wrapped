with orders as (
    select * from {{ ref('int_orders_enriched') }}
),

users as (
    select * from {{ ref('stg_users') }}
),

user_stats as (
    select
        user_id,
        count(order_id) as total_orders,
        sum(distance_km) as total_distance_km,
        sum(total_weight_kg) as total_weight_kg,
        sum(carbon_offset_g) as total_carbon_saved_g,
        avg(estimated_delivery_days) as avg_delivery_time,
        -- Mode (most frequent) carrier
        mode(carrier) as favorite_carrier
    from orders
    group by user_id
),

final as (
    select
        u.user_id,
        u.name,
        u.email,
        coalesce(s.total_orders, 0) as total_orders,
        coalesce(s.total_distance_km, 0) as total_distance_km,
        coalesce(s.total_weight_kg, 0) as total_weight_kg,
        coalesce(s.total_carbon_saved_g, 0) as total_carbon_saved_g,
        round(coalesce(s.avg_delivery_time, 0), 1) as avg_delivery_time,
        s.favorite_carrier
    from users u
    left join user_stats s on u.user_id = s.user_id
)

select * from final
