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
        sum(cast(total_weight_kg as decimal(12,2))) as total_weight_kg,
        sum(carbon_offset_g) as total_carbon_saved_g,
        avg(cast(estimated_delivery_days as decimal(10,3))) as avg_delivery_time,
        -- Mode (most frequent) carrier
        mode(carrier order by carrier) as favorite_carrier
    from orders
    where status = 'DELIVERED'
    group by user_id
),

final as (
    select
        u.user_id,
        u.name,
        coalesce(s.total_orders, 0) as total_orders,
        coalesce(s.total_distance_km, 0) as total_distance_km,
        coalesce(s.total_weight_kg, 0) as total_weight_kg,
        coalesce(s.total_carbon_saved_g, 0) as total_carbon_saved_g,
        round(s.avg_delivery_time, 1) as avg_delivery_time,
        s.favorite_carrier
    from users u
    left join user_stats s on u.user_id = s.user_id
)

select * from final
