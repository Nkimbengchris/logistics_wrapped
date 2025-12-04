with source as (
    select * from {{ source('logistics', 'shipments') }}
),

renamed as (
    select
        shipment_id,
        order_id,
        carrier,
        distance_km,
        shipping_method,
        carbon_offset_g
    from source
)

select * from renamed
