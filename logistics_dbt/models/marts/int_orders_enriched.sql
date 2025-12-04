with orders as (
    select * from {{ ref('stg_orders') }}
),

shipments as (
    select * from {{ ref('stg_shipments') }}
),

joined as (
    select
        o.order_id,
        o.user_id,
        o.order_date,
        o.total_weight_kg,
        o.status,
        s.carrier,
        s.distance_km,
        s.shipping_method,
        s.carbon_offset_g,
        -- Calculate delivery time (mock logic for now, assuming 2 days per 1000km)
        (s.distance_km / 500.0) as estimated_delivery_days
    from orders o
    left join shipments s on o.order_id = s.order_id
)

select * from joined
