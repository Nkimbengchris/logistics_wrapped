select order_id, user_id, total_weight_kg, 'invalid_weight' as reason
from {{ source('logistics', 'orders') }}
where total_weight_kg is null or total_weight_kg <= 0
