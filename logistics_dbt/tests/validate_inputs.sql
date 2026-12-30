-- A duplicate shipment can multiply weight even when the order count looks plausible.
with orders as (select * from {{ source('logistics', 'orders') }}),
users as (select * from {{ source('logistics', 'users') }}),
shipments as (select * from {{ source('logistics', 'shipments') }})
select 'order key' as problem from orders group by order_id having count(*) > 1 or order_id is null
union all select 'user key' from users group by user_id having count(*) > 1 or user_id is null
union all select 'shipment key' from shipments group by shipment_id having count(*) > 1 or shipment_id is null
union all select 'multiple parcels' from shipments group by order_id having count(*) > 1
union all select 'unknown user or status' from orders o left join users u using (user_id)
where u.user_id is null or o.status is null or o.status not in ('SHIPPED','DELIVERED','PROCESSING','CANCELLED')
union all select 'missing shipment' from orders o left join shipments s using (order_id)
where o.status in ('DELIVERED','SHIPPED') and s.shipment_id is null
union all select 'invalid shipment' from shipments s left join orders o using (order_id)
where o.order_id is null or o.status not in ('SHIPPED','DELIVERED') or s.distance_km is null
   or s.distance_km < 0 or s.carrier is null or s.carbon_offset_g < 0
