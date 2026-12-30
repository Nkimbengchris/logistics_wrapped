select 'missing or extra order' as problem
where (select count(*) from {{ source('logistics','orders') }}) <>
      (select count(*) from {{ ref('stg_orders') }}) +
      (select count(*) from {{ ref('rejected_orders') }})
