-- Independent accounting from raw rows, including users with zero deliveries.
with expected as (
    select u.user_id, count(o.order_id) as deliveries,
           coalesce(sum(cast(o.total_weight_kg as decimal(12,2))),0) as kg,
           coalesce(sum(s.distance_km),0) as km
    from {{ source('logistics','users') }} u
    left join {{ source('logistics','orders') }} o
        on o.user_id = u.user_id and o.status = 'DELIVERED' and o.total_weight_kg > 0
    left join {{ source('logistics','shipments') }} s on s.order_id = o.order_id
    group by u.user_id
), actual as (select * from {{ ref('mart_user_wrapped') }})
select coalesce(e.user_id,a.user_id) as bad_key
from expected e full join actual a on a.user_id = e.user_id
where e.deliveries is distinct from a.total_orders or e.kg is distinct from a.total_weight_kg
   or e.km is distinct from a.total_distance_km
union all select user_id from actual group by user_id having count(*) <> 1
